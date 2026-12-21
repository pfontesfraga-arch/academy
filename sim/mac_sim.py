#!/usr/bin/env python3
"""Simulação Monte Carlo do acesso ao meio (MAC) da rede ORLA-AP.

Compara, para N garrafas e uma gateway:
  * ALOHA puro: cada nó transmite num instante aleatório dentro do seu período.
  * TDMA com beacon: a GW emite beacon no início do superciclo; cada nó tem slot próprio
    com guarda = atraso de propagação máximo + 2·deriva do relógio desde o último beacon.
Modelo: canal half-duplex, propagação 1500 m/s, colisão = sobreposição temporal no recetor da GW
(sem efeito de captura — pessimista). Perdas por canal independentes (PER) aplicadas por cima.
Os parâmetros de PHY são HIPÓTESES até à prova de conceito (docs/05).
Uso: python3 sim/mac_sim.py [--md]
"""
import argparse
import random

C_SOUND = 1500.0


def airtime_s(payload_bytes: int, bitrate: float = 200.0, preamble_s: float = 0.25) -> float:
    return preamble_s + (payload_bytes + 8) * 8 / bitrate  # +8 = cabeçalho 6 + CRC 2


def aloha(n, period_s, t_air, dist_m, per, cycles, rng):
    delivered = sent = 0
    for _ in range(cycles):
        arrivals = []
        for i in range(n):
            t = rng.uniform(0, period_s) + dist_m[i] / C_SOUND
            arrivals.append((t, t + t_air))
        arrivals.sort()
        for k, (a, b) in enumerate(arrivals):
            sent += 1
            clash = (k > 0 and arrivals[k - 1][1] > a) or (k + 1 < len(arrivals) and arrivals[k + 1][0] < b)
            # verifica também sobreposições não adjacentes (pacotes longos)
            if not clash:
                clash = any(x < b and y > a for j, (x, y) in enumerate(arrivals) if j != k)
            if not clash and rng.random() > per:
                delivered += 1
    return delivered / sent


def tdma_slot(t_air, max_range_m, drift_ppm, period_s):
    guard = max_range_m / C_SOUND + 2 * drift_ppm * 1e-6 * period_s + 0.1
    return t_air + guard


def tdma(n, period_s, t_air, _dist_m, per, cycles, rng, drift_ppm, max_range_m, beacon_air):
    slot = tdma_slot(t_air, max_range_m, drift_ppm, period_s)
    if beacon_air + 2 * max_range_m / C_SOUND + n * slot > period_s:
        return float("nan"), slot  # superciclo não cabe
    # Por construção não há colisões (slots disjuntos com guarda ≥ propagação + deriva). Um nó que perca
    # o beacon usa o horário do RTC; com deriva ≤ guarda continua no slot. Resta apenas a perda de canal.
    delivered = sent = 0
    for _ in range(cycles):
        for _i in range(n):
            sent += 1
            delivered += rng.random() > per
    return delivered / sent, slot


def run(md: bool):
    rng = random.Random(1)
    t_air = airtime_s(28)  # trama DATA típica: 1 registo com 7 campos (20 B) + 8 B
    beacon_air = airtime_s(21)
    per = 0.10            # [H] perda por canal (ruído/multipercurso), independente da MAC
    max_range = 1000.0
    out = [f"Tempo de ar DATA = {t_air:.2f} s, BEACON = {beacon_air:.2f} s (200 bit/s, preâmbulo 0.25 s [H]); "
           f"PER de canal = {per:.0%} [H]; alcance máx. {max_range:.0f} m; deriva RTC 5 ppm [H]", ""]
    hdr = "| Nós | Período (min) | ALOHA entrega | TDMA entrega | Slot TDMA (s) | Ocupação TDMA |"
    out += [hdr, "|---:|---:|---:|---:|---:|---:|"] if md else [hdr]
    for n in (2, 5, 10, 20, 40):
        for period_min in (5, 15, 30, 60):
            period = period_min * 60.0
            dist = [rng.uniform(50, max_range) for _ in range(n)]
            cyc = max(200, 20000 // n)
            a = aloha(n, period, t_air, dist, per, cyc, rng)
            t, slot = tdma(n, period, t_air, dist, per, cyc, rng, 5.0, max_range, beacon_air)
            occ = (beacon_air + n * slot) / period
            ts = "não cabe" if t != t else f"{t:.1%}"
            out.append(f"| {n} | {period_min} | {a:.1%} | {ts} | {slot:.2f} | {occ:.1%} |")
    out += ["", "Leitura: com PER de canal 10%, o teto de entrega numa tentativa é 90%. A TDMA elimina colisões; "
            "o ALOHA degrada com N·tempo_de_ar/período. As perdas residuais recuperam-se por retransmissão "
            "a partir da fila store-and-forward (ACK agregado no beacon)."]
    # recuperação por retransmissão (geométrica): após k ciclos
    out += ["", "Entrega acumulada com retransmissão em ciclos seguintes (PER 10%, TDMA): " +
            ", ".join(f"{k} tentativa(s): {1 - per ** k:.4%}" for k in (1, 2, 3, 4))]
    print("\n".join(out))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", action="store_true")
    run(ap.parse_args().md)
