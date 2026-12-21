#!/usr/bin/env python3
"""Balanço de ligação acústica (passivo-sonar simplificado) para ORLA-AP.

Modelos (literatura, fórmulas empíricas — ver docs/04 §2):
  * Absorção em água salgada: Thorp (dB/km, f em kHz).
  * Absorção em água doce: termo de água pura de Francois-Garrison (A3·P3·f²), T=15 °C, P3≈1.
  * Ruído ambiente: modelo empírico de Coates (turbulência, navegação, vento, térmico),
    na forma usada em Stojanovic (2007), dB re 1 µPa²/Hz, f em kHz.
  * Perda de transmissão: TL = k·10·log10(r) + α·r  (k=1.5 "espalhamento prático").
Todos os parâmetros de equipamento são HIPÓTESES (marcadas [H]) até medição.
Uso: python3 tools/acoustic_link.py [--md]
"""
import argparse
import math


def thorp_db_per_km(f_khz: float) -> float:
    f2 = f_khz ** 2
    return 0.11 * f2 / (1 + f2) + 44 * f2 / (4100 + f2) + 2.75e-4 * f2 + 0.003


def fresh_db_per_km(f_khz: float, t_c: float = 15.0) -> float:
    a3 = 4.937e-4 - 2.59e-5 * t_c + 9.11e-7 * t_c ** 2 - 1.50e-8 * t_c ** 3
    return a3 * f_khz ** 2


def noise_psd_db(f_khz: float, shipping: float = 0.5, wind_ms: float = 5.0) -> float:
    lg = math.log10
    nt = 17 - 30 * lg(f_khz)
    ns = 40 + 20 * (shipping - 0.5) + 26 * lg(f_khz) - 60 * lg(f_khz + 0.03)
    nw = 50 + 7.5 * wind_ms ** 0.5 + 20 * lg(f_khz) - 40 * lg(f_khz + 0.4)
    nth = -15 + 20 * lg(f_khz)
    return 10 * lg(sum(10 ** (x / 10) for x in (nt, ns, nw, nth)))


def band_noise_db(f_lo_khz: float, f_hi_khz: float, **kw) -> float:
    n, total = 200, 0.0
    df = (f_hi_khz - f_lo_khz) / n
    for i in range(n):
        f = f_lo_khz + (i + 0.5) * df
        total += 10 ** (noise_psd_db(f, **kw) / 10) * df * 1000  # integra em Hz
    return 10 * math.log10(total)


def source_level(p_elec_w: float, eff: float, di_db: float = 0.0) -> float:
    """SL [dB re 1 µPa @ 1 m] = 170.8 + 10·log10(P_acústica[W]) + DI."""
    return 170.8 + 10 * math.log10(p_elec_w * eff) + di_db


def snr_required_db(ebn0_db: float, bitrate: float, bw_hz: float, margin_db: float) -> float:
    return ebn0_db + 10 * math.log10(bitrate / bw_hz) + margin_db


SCENARIOS = {
    # nome: (f_lo, f_hi kHz)
    "Banda A 50–75 kHz (referência ahoi [H, por verificar])": (50.0, 75.0),
    "Banda B 18–34 kHz (alternativa, transdutor maior)": (18.0, 34.0),
}

# [H] parâmetros de equipamento/sistema — substituir por medições
P_ELEC_W = 2.0        # potência elétrica entregue ao transdutor
EFF = 0.25            # eficiência eletroacústica (transdutor piezo + adaptação)
BITRATE = 200.0       # bit/s úteis
EBN0_REQ = 12.3       # dB, BFSK não coerente, BER 1e-4 sem FEC (0.5·exp(-Eb/2N0))
FADING_MARGIN = 15.0  # dB, multipercurso/desvanecimento em águas pouco profundas
RANGES_M = [50, 100, 250, 500, 1000, 2000, 3000]


def table(md: bool) -> str:
    sl = source_level(P_ELEC_W, EFF)
    lines = [f"SL = {sl:.1f} dB re 1 µPa @ 1 m  (P_elec={P_ELEC_W} W [H], η={EFF} [H], omnidirecional)",
             f"SNR exigida = Eb/N0 {EBN0_REQ} dB + 10log(R/B) + margem {FADING_MARGIN} dB, R={BITRATE:.0f} bit/s [H]", ""]
    for name, (lo, hi) in SCENARIOS.items():
        fc = (lo + hi) / 2
        bw = (hi - lo) * 1000
        nl = band_noise_db(lo, hi)
        req = snr_required_db(EBN0_REQ, BITRATE, bw, FADING_MARGIN)
        lines.append(f"### {name}" if md else f"== {name}")
        lines.append(f"α salgada (fc={fc:.1f} kHz) = {thorp_db_per_km(fc):.1f} dB/km ; α doce = {fresh_db_per_km(fc):.2f} dB/km ; "
                     f"NL banda (vento 5 m/s, navegação 0.5) = {nl:.1f} dB ; SNR exigida = {req:.1f} dB")
        lines.append("")
        hdr = "| Alcance (m) | TL salgada (dB) | SNR salgada (dB) | Margem salgada (dB) | TL doce (dB) | Margem doce (dB) |"
        lines += [hdr, "|---:|---:|---:|---:|---:|---:|"] if md else [hdr]
        for r in RANGES_M:
            sp = 15 * math.log10(r)
            tl_s = sp + thorp_db_per_km(fc) * r / 1000
            tl_f = sp + fresh_db_per_km(fc) * r / 1000
            snr_s = sl - tl_s - nl
            snr_f = sl - tl_f - nl
            lines.append(f"| {r} | {tl_s:.1f} | {snr_s:.1f} | {snr_s - req:+.1f} | {tl_f:.1f} | {snr_f - req:+.1f} |")
        lines.append("")
    lines.append("Nota: margem positiva ≠ ligação garantida. Em águas pouco profundas o limite prático é muitas vezes o "
                 "multipercurso (ISI) e o Doppler, não a SNR. Validar em tanque e no mar (docs/05).")
    return "\n".join(lines)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", action="store_true")
    print(table(ap.parse_args().md))
