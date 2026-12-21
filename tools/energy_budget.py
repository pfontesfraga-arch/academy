#!/usr/bin/env python3
"""Orçamento energético ORLA Bottom/Column (nó acústico) — V0.1.

Cada parâmetro tem etiqueta: [D] valor típico de datasheet a CONFIRMAR na revisão em uso,
[H] hipótese de projeto a medir no protótipo, [E] estimativa derivada.
Nenhum valor aqui é resultado de ensaio. Ver docs/06-orcamento-energetico.md.
Uso: python3 tools/energy_budget.py [--md]
"""
import argparse
import math

V_SYS = 3.3
ETA_DCDC = 0.85      # [H] eficiência média do conversor (carga leve pior, pesada melhor)

# ----- correntes / potências (por estado) -----
SLEEP_UA = {          # corrente de repouso no barramento de 3.3 V
    "MCU STM32L4 em Stop2 + RTC interno (LSE)": 2.0,    # [D] ordem de grandeza 1–3 µA
    "RTC externo de baixo consumo (TCXO/compensado)": 0.5,  # [D] candidatos RV-3028-C7 / DS3231M, confirmar
    "Acelerómetro em wake-up de baixo consumo": 2.0,   # [D] classe LIS2DW12/LIS3DH, confirmar
    "Detetor de fuga (comparador µpower + divisor)": 1.0,  # [E]
    "Flash NOR em deep power-down": 1.0,               # [D] classe W25Q128JV, confirmar
    "Sensores (pressão, T, HR) em standby": 0.5,       # [D]
    "Reguladores (Iq) + supervisão bateria": 3.0,      # [D] classe TPS62840 / TPS7A02, confirmar
    "Fugas PCB / margem": 10.0,                        # [H] margem deliberada
}
ACQ = {   # (corrente mA a 3.3 V, duração s) por amostragem
    "MCU ativo (wake, leitura, cálculo, log)": (8.0, 0.40),       # [H]
    "Pressão + temperatura (MS5837-30BA, OSR alto)": (1.5, 0.05),  # [D/H]
    "Temperatura de precisão (TSYS01)": (12.5, 0.01),             # [D/H] confirmar
    "HR/T interna": (0.5, 0.02),                                   # [D/H]
    "Escrita flash NOR": (15.0, 0.01),                             # [D/H]
}
ACQ_EC = {"Condutividade (módulo opcional)": (40.0, 1.5)}          # [H] classe EZO-EC; medir

P_TX_W = 2.0          # [H] potência elétrica do andar de emissão, retirada da bateria
P_RX_W = 0.10         # [H] receção ativa do modem (escuta do beacon / ACK)
P_MODEM_BOOT_W, T_MODEM_BOOT = 0.10, 0.30   # [H] arranque do modem por ciclo
BITRATE = 200.0       # [H] bit/s úteis
PREAMBLE_S = 0.25     # [H]
FRAME_OVH = 8         # B (cabeçalho 6 + CRC 2) — ORLA-AP v0.1
REC_BYTES = 20        # B por registo típico (t, máscara, 7 campos)
MAX_PAYLOAD = 64
BEACON_BYTES = 21
BEACON_GUARD_S = 1.0  # [H] janela extra de escuta (propagação até 1 km 0.67 s + deriva)
RETX_FACTOR = 1.15    # [H] 10–15% de retransmissões

BATTERIES = {
    # nome: (Wh nominal, fator de utilização total, autodescarga %/ano)
    "2× Li-SOCl2 D (classe LS33600, 3.6 V 17 Ah cada) [D: confirmar]": (2 * 3.6 * 17.0, 0.72, 1.0),
    "4× Li-SOCl2 D (idem, cabem 2×2 em Ø92 mm) [D: confirmar]": (4 * 3.6 * 17.0, 0.72, 1.0),
    "Li-ion 1S6P 18650 (3.6 V, 3.5 Ah/célula) recarregável [D: confirmar]": (6 * 3.6 * 3.5, 0.75, 24.0),
}
# fator de utilização = temperatura (~0.90 a 10 °C) × perfil pulsado/passivação (0.90) × reserva fim de vida (0.90) [H]


def airtime(nbytes: int) -> float:
    return PREAMBLE_S + (nbytes + FRAME_OVH) * 8 / BITRATE


def cycle_energy(tx_min: float, sample_min: float, with_ec: bool):
    """Energia média diária (J/dia) por componente para um par (período de TX, período de amostragem)."""
    day = 86400.0
    n_tx = day / (tx_min * 60)
    n_samp = day / (sample_min * 60)
    recs = max(1, round(tx_min / sample_min))
    per_frame = max(1, MAX_PAYLOAD // REC_BYTES)
    frames = math.ceil(recs / per_frame)
    tx_bytes = recs * REC_BYTES
    t_tx = (frames * airtime(0) + tx_bytes * 8 / BITRATE) * RETX_FACTOR
    t_rx = airtime(BEACON_BYTES) + BEACON_GUARD_S
    e = {}
    e["Repouso"] = sum(SLEEP_UA.values()) * 1e-6 * V_SYS * day / ETA_DCDC
    acq = dict(ACQ, **(ACQ_EC if with_ec else {}))
    e["Aquisição"] = n_samp * sum(i * 1e-3 * V_SYS * t for i, t in acq.values()) / ETA_DCDC
    e["Emissão acústica"] = n_tx * P_TX_W * t_tx
    e["Receção (beacon/ACK)"] = n_tx * P_RX_W * t_rx / ETA_DCDC
    e["Arranque modem"] = n_tx * P_MODEM_BOOT_W * T_MODEM_BOOT / ETA_DCDC
    return e, t_tx


def autonomy_days(e_day_j: float, wh: float, util: float, selfdis_pct_y: float) -> float:
    usable_j = wh * 3600 * util
    # autodescarga aproximada como consumo contínuo equivalente
    sd_j_day = wh * 3600 * selfdis_pct_y / 100 / 365
    return usable_j / (e_day_j + sd_j_day)


def report(md: bool):  # noqa: C901
    global P_TX_W, BITRATE
    out = []
    p = lambda s="": out.append(s)  # noqa: E731
    p(f"Repouso total: {sum(SLEEP_UA.values()):.1f} µA @ {V_SYS} V (inclui {SLEEP_UA['Fugas PCB / margem']:.0f} µA de margem)")
    p(f"Emissão: {P_TX_W} W [H]; receção {P_RX_W} W [H]; débito {BITRATE:.0f} bit/s [H]; retransmissões ×{RETX_FACTOR}")
    p()
    for scen, fixed_sample in (("A — amostragem = período de transmissão", None),
                               ("B — amostragem fixa a cada 5 min, transmissão agregada", 5)):
        for with_ec in (False, True):
            p(f"### Cenário {scen}; {'COM' if with_ec else 'SEM'} condutividade")
            p()
            cols = ["Período TX (min)", "E/dia (J)", "Repouso %", "Aquis. %", "TX %", "RX %"] + \
                   [f"Aut. {k.split(' (')[0].split(' [')[0]} (dias)" for k in BATTERIES]
            p("| " + " | ".join(cols) + " |")
            p("|" + "---:|" * len(cols))
            for tx_min in (5, 15, 30, 60):
                e, _ = cycle_energy(tx_min, fixed_sample or tx_min, with_ec)
                tot = sum(e.values())
                pct = lambda k: 100 * e[k] / tot  # noqa: E731
                auts = [autonomy_days(tot, *BATTERIES[b]) for b in BATTERIES]
                p(f"| {tx_min} | {tot:.0f} | {pct('Repouso'):.0f} | {pct('Aquisição'):.0f} | "
                  f"{pct('Emissão acústica'):.0f} | {pct('Receção (beacon/ACK)') + pct('Arranque modem'):.0f} | " +
                  " | ".join(f"{a:.0f}{' ✔' if a >= 182 else ' ✘'}" for a in auts) + " |")
            p()
    p("✔ = cumpre 6 meses (182 dias) no modelo; ✘ = não cumpre. Sensibilidade abaixo.")
    p()
    p("### Sensibilidade (cenário A, sem condutividade, 2× Li-SOCl2 D): autonomia em dias")
    p()
    p("| Período TX (min) | P_TX 1 W | P_TX 2 W (base) | P_TX 4 W | débito 100 bit/s | repouso +50 µA |")
    p("|---:|---:|---:|---:|---:|---:|")
    b = BATTERIES[list(BATTERIES)[0]]
    for tx_min in (5, 15, 30, 60):
        row = []
        for ptx, br, extra in ((1.0, 200.0, 0), (2.0, 200.0, 0), (4.0, 200.0, 0), (2.0, 100.0, 0), (2.0, 200.0, 50)):
            P_TX_W, BITRATE = ptx, br
            SLEEP_UA["extra"] = extra
            e, _ = cycle_energy(tx_min, tx_min, False)
            row.append(f"{autonomy_days(sum(e.values()), *b):.0f}")
        p(f"| {tx_min} | " + " | ".join(row) + " |")
    SLEEP_UA.pop("extra")
    P_TX_W, BITRATE = 2.0, 200.0
    print("\n".join(out))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", action="store_true")
    report(ap.parse_args().md)
