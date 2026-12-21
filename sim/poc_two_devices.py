#!/usr/bin/env python3
"""Prova de conceito software-in-the-loop: N garrafas ORLA (firmware C real, compilado para PC)
<-> gateway ORLA (Python, gateway/orla_proto.py) através de um canal acústico emulado.

O canal emula: perda de tramas independente (PER) nos dois sentidos e um apagão total de
comunicação (ex.: gateway fora de serviço). Não emula atrasos de propagação abaixo de 1 s,
colisões (a TDMA evita-as por construção — ver sim/mac_sim.py) nem erros de bit (o CRC rejeita a trama).

Uso: make -C firmware node && python3 sim/poc_two_devices.py [--nodes 1] [--hours 48] [--per 0.1]
"""
import argparse
import os
import random
import subprocess
import sys
from collections import defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "gateway"))
import orla_proto as op  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXE = os.path.join(ROOT, "firmware", "build", "orla_node_host")
T0 = 1798243200  # 2026-12-26 00:00:00 UTC


class Node:
    def __init__(self, nid, period):
        self.id = nid
        self.p = subprocess.Popen([EXE, str(nid), str(period), str(T0)], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, text=True, bufsize=1)

    def cmd(self, line):
        self.p.stdin.write(line + "\n")
        self.p.stdin.flush()
        out = []
        while True:
            ln = self.p.stdout.readline().strip()
            if ln == "D":
                return out
            out.append(ln)

    def close(self):
        self.p.stdin.close()
        self.p.wait()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nodes", type=int, default=1, help="nº de garrafas (1 = PoC de dois dispositivos)")
    ap.add_argument("--hours", type=float, default=48)
    ap.add_argument("--sample", type=int, default=300, help="período de amostragem (s)")
    ap.add_argument("--cycle", type=int, default=900, help="superciclo TDMA (s)")
    ap.add_argument("--slot", type=int, default=80, help="slot em décimos de s")
    ap.add_argument("--per", type=float, default=0.10, help="probabilidade de perda de trama")
    ap.add_argument("--outage", type=float, nargs=2, default=(12, 18), metavar=("INI_H", "FIM_H"))
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    if not os.path.exists(EXE):
        sys.exit("compilar primeiro: make -C firmware node")
    rng = random.Random(a.seed)
    nodes = [Node(i + 1, a.sample) for i in range(a.nodes)]
    tracker = op.AckTracker()
    recv = defaultdict(dict)                     # node -> seq -> registo
    latency = defaultdict(list)
    dup = defaultdict(int)
    crc_fail = beacons_sent = 0
    out_ini, out_fim = T0 + a.outage[0] * 3600, T0 + a.outage[1] * 3600

    def channel_ok(t):
        return not (out_ini <= t < out_fim) and rng.random() > a.per

    t_end = int(T0 + a.hours * 3600)
    for t in range(T0, t_end):
        if (t - T0) % a.cycle == 0:                       # gateway emite beacon com ACKs do ciclo anterior
            acks = [(n.id, *tracker.ack(n.id)) for n in nodes if tracker.ack(n.id)]
            b = op.Beacon(t, a.cycle, a.slot, len(nodes), 0, acks[:8])
            raw = op.Frame(op.T_BEACON, op.ADDR_GATEWAY, op.ADDR_BROADCAST, beacons_sent, b.encode()).encode()
            beacons_sent += 1
            for n in nodes:
                if channel_ok(t):
                    n.cmd(f"R {t} {raw.hex()}")
        for n in nodes:
            for ln in n.cmd(f"T {t}"):
                if not ln.startswith("X "):
                    continue
                if not channel_ok(t):
                    continue
                try:
                    f = op.Frame.decode(bytes.fromhex(ln[2:]))
                except op.OrlaError:
                    crc_fail += 1
                    continue
                for i, rec in enumerate(op.decode_meas_multi(f.payload)):
                    seq = (f.seq + i) & 0xFFFF
                    if tracker.on_data(f.src, seq):
                        recv[f.src][seq] = rec
                        latency[f.src].append(t - rec["t_unix"])
                    else:
                        dup[f.src] += 1
    print(f"PoC software-in-the-loop: {a.nodes} garrafa(s) + 1 gateway, {a.hours:.0f} h simuladas, amostragem "
          f"{a.sample} s, superciclo {a.cycle} s, PER {a.per:.0%}, apagão {a.outage[0]:.0f}–{a.outage[1]:.0f} h\n")
    print("| Nó | Registos gerados | Entregues (únicos) | Duplicados | Fila final | Tramas TX | Tempo de ar TX (s) | "
          "Latência mediana (min) | Latência máx. (h) | Abandonados |")
    print("|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    total_gen = total_ok = 0
    for n in nodes:
        st = dict(kv.split("=") for kv in n.cmd("S")[0].split()[1:])
        lat = sorted(latency[n.id])
        gen = int(st["samples"])
        total_gen += gen
        total_ok += len(recv[n.id])
        med = lat[len(lat) // 2] / 60 if lat else float("nan")
        print(f"| {n.id} | {gen} | {len(recv[n.id])} | {dup[n.id]} | {st['queue']} | {st['frames']} | "
              f"{int(st['airtime_ms']) / 1000:.0f} | {med:.0f} | {max(lat) / 3600 if lat else 0:.1f} | {st['abandoned']} |")
        n.close()
    # registos ainda em trânsito no fim (gerados no último superciclo) não contam como perdidos
    gaps = {k: len(v) for k, v in tracker.gaps.items()}
    print(f"\nLacunas dadas como abandonadas pela GW: {gaps or 'nenhuma'}")
    print(f"Taxa de entrega global: {total_ok / total_gen:.2%} (os registos do último ciclo ainda não tiveram "
          f"oportunidade de envio). Beacons emitidos: {beacons_sent}.")
    # verificação de integridade: série temporal sem buracos fora da janela final
    for n_id, recs in recv.items():
        ts = sorted(r["t_unix"] for r in recs.values())
        gaps = [(b - a_) for a_, b in zip(ts, ts[1:]) if b - a_ > a.sample]
        print(f"Nó {n_id}: {len(gaps)} lacuna(s) na série recebida; "
              f"1.º registo {ts[0] - T0} s, último {(ts[-1] - T0) / 3600:.2f} h após o início.")


if __name__ == "__main__":
    main()
