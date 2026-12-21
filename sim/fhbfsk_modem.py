#!/usr/bin/env python3
"""Prova de conceito em SIMULAÇÃO de uma camada física FH-BFSK para ORLA-AP.

Cadeia completa: trama ORLA (gateway/orla_proto.py) -> bits -> Hamming(7,4) -> entrelaçamento ->
FH-BFSK em banda-base complexa (banda 50–75 kHz mapeada para ±12.5 kHz) com preâmbulo chirp ->
canal com multipercurso + ruído branco -> deteção do preâmbulo por correlação -> desmodulação
não coerente por energia -> desentrelaçamento -> Hamming -> verificação de CRC.

Isto NÃO é um resultado de ensaio: serve para dimensionar parâmetros (Ts, nº de saltos, FEC)
antes dos ensaios em tanque (docs/05). Limitações: sem Doppler, canal estático por trama,
ruído branco gaussiano (o ruído real é colorido/impulsivo, p.ex. camarão-pistola).
Uso: python3 sim/fhbfsk_modem.py [--frames 150] [--md]
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "gateway"))
import orla_proto as op  # noqa: E402

FS = 32_000.0          # Hz, banda-base complexa
TS = 2.5e-3            # s por símbolo (400 baud codificado)
DF = 1 / TS            # espaçamento ortogonal entre tons
BAND = 25_000.0
PRE_T = 0.02           # s, chirp LFM
GAP_T = 0.005          # s, silêncio após o preâmbulo

G = np.array([[1, 0, 0, 0, 1, 1, 0], [0, 1, 0, 0, 1, 0, 1], [0, 0, 1, 0, 0, 1, 1], [0, 0, 0, 1, 1, 1, 1]])
H = np.array([[1, 1, 0, 1, 1, 0, 0], [1, 0, 1, 1, 0, 1, 0], [0, 1, 1, 1, 0, 0, 1]])
SYND = {tuple(H[:, i]): i for i in range(7)}


def hamming_enc(bits):
    return (bits.reshape(-1, 4) @ G % 2).ravel()


def hamming_dec(cw):
    cw = cw.reshape(-1, 7).copy()
    s = cw @ H.T % 2
    for k, sv in enumerate(map(tuple, s)):
        if any(sv):
            cw[k, SYND[sv]] ^= 1
    return cw[:, :4].ravel()


def tone_pairs(n_hops):
    usable = int(BAND // DF) // 2 * 2
    tones = (np.arange(usable) - usable / 2 + 0.5) * DF
    pairs = tones.reshape(-1, 2)
    step = max(1, len(pairs) // n_hops)
    return pairs[::step][:n_hops]


def chirp():
    t = np.arange(int(PRE_T * FS)) / FS
    k = BAND * 0.9 / PRE_T
    return np.exp(1j * np.pi * k * (t - PRE_T / 2) ** 2)


def modulate(bits, pairs, tg=0.0):
    n = int(TS * FS)
    t = np.arange(n) / FS
    gap = np.zeros(int(tg * FS), complex)
    out = [chirp(), np.zeros(int(GAP_T * FS))]
    for k, b in enumerate(bits):
        f = pairs[k % len(pairs)][b]
        out += [np.exp(2j * np.pi * f * t), gap]
    return np.concatenate(out)


def channel(x, rng, multipath, ebn0_db, eb):
    taps = [(0.0, 1.0)]
    if multipath:   # [H] águas pouco profundas: superfície (inversão), fundo, 2.ª ordem
        taps += [(1.2e-3, 0.7), (2.9e-3, 0.5), (4.6e-3, 0.3)]
    gains = np.array([a for _, a in taps]) * np.exp(2j * np.pi * rng.random(len(taps)))
    gains /= np.sqrt(np.sum(np.abs(gains) ** 2))
    lead = int(rng.integers(200, 800))
    y = np.zeros(len(x) + lead + int(6e-3 * FS) + 200, complex)
    for (d, _), g in zip(taps, gains):
        s = lead + int(round(d * FS))
        y[s:s + len(x)] += g * x
    n0 = eb / 10 ** (ebn0_db / 10)
    y += np.sqrt(n0 * FS / 2) * (rng.standard_normal(len(y)) + 1j * rng.standard_normal(len(y)))
    return y


def demodulate(y, nbits, pairs, tg=0.0):
    c = chirp()
    search = y[:2000 + len(c)]
    corr = np.abs(np.correlate(search, c, mode="valid"))
    first = int(np.argmax(corr > 0.5 * corr.max()))       # primeira chegada (não o pico mais forte)
    start = first + len(c) + int(GAP_T * FS)
    n = int(TS * FS)
    step = n + int(tg * FS)
    t = np.arange(n) / FS
    bits = np.zeros(nbits, int)
    for k in range(nbits):
        seg = y[start + k * step: start + k * step + n]
        if len(seg) < n:
            break
        f0, f1 = pairs[k % len(pairs)]
        e0 = abs(np.vdot(np.exp(2j * np.pi * f0 * t), seg))
        e1 = abs(np.vdot(np.exp(2j * np.pi * f1 * t), seg))
        bits[k] = int(e1 > e0)
    return bits


def simulate(frames, n_hops, multipath, ebn0_db, rng, tg=0.0):
    pairs = tone_pairs(n_hops)
    ok = 0
    for i in range(frames):
        payload = op.encode_meas(1798243200 + i, {"temp_water": 14.2, "pressure": 1532, "conductivity": 41000,
                                                  "vbat": 3.55, "status": 0, "temp_int": 18.0, "rh_int": 31.0})
        raw = op.Frame(op.T_DATA, 3, 0, i, payload).encode()
        bits = np.unpackbits(np.frombuffer(raw, np.uint8)).astype(int)
        coded = hamming_enc(bits)
        perm = np.random.default_rng(7).permutation(len(coded))
        tx = np.empty_like(coded)
        tx[perm] = coded               # entrelaçamento
        x = modulate(tx, pairs, tg)
        eb = TS * 7 / 4                # energia por bit de informação (potência unitária)
        y = channel(x, rng, multipath, ebn0_db, eb)
        rx = demodulate(y, len(tx), pairs, tg)
        dec = hamming_dec(rx[perm])
        try:
            op.Frame.decode(np.packbits(dec).tobytes())
            ok += 1
        except op.OrlaError:
            pass
    return 1 - ok / frames, len(raw), len(x) / FS


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", type=int, default=150)
    ap.add_argument("--md", action="store_true")
    a = ap.parse_args()
    rng = np.random.default_rng(2026)
    ebn0s = [6, 8, 10, 12, 14, 16, 20]
    cases = [("AWGN, sem saltos", 1, False, 0.0), ("Multipercurso, sem saltos (H=1)", 1, True, 0.0),
             ("Multipercurso, FH H=4", 4, True, 0.0), ("Multipercurso, FH H=16", 16, True, 0.0),
             ("Multipercurso, FH H=16 + guarda 5 ms (~76 bit/s)", 16, True, 5e-3)]
    print(f"Débito útil ≈ {4 / 7 / TS:.0f} bit/s (400 baud, Hamming 7/4); {a.frames} tramas por ponto; "
          "PER = fração de tramas rejeitadas pelo CRC.\n")
    print("| Caso | " + " | ".join(f"Eb/N0 {e} dB" for e in ebn0s) + " |")
    print("|---|" + "---:|" * len(ebn0s))
    for name, hops, mp, tg in cases:
        row = []
        for e in ebn0s:
            per, nbytes, dur = simulate(a.frames, hops, mp, e, rng, tg)
            row.append(f"{per:.1%}")
        print(f"| {name} | " + " | ".join(row) + " |")
    print(f"\nTrama de teste: {nbytes} B; duração no ar sem guarda ≈ {(PRE_T + GAP_T + nbytes * 8 * 7 / 4 * TS):.2f} s, "
          f"com guarda 5 ms ≈ {(PRE_T + GAP_T + nbytes * 8 * 7 / 4 * (TS + 5e-3)):.2f} s.")


if __name__ == "__main__":
    main()
