#!/usr/bin/env python3
"""Cálculos mecânicos ORLA V0.1: pressão, encurvadura do casco, tampas, flutuabilidade, estabilidade.
Fórmulas clássicas (Roark / teoria de cascas finas); resultados são de PRÉ-DIMENSIONAMENTO e exigem
validação por ensaio hidrostático (docs/10). Uso: python3 tools/mechanics.py [--md]
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "cad"))
from orla_params import MAT, P, RHO_FRESH, RHO_SEA, G  # noqa: E402

DEPTH = 50.0
SF_TARGET = 2.0   # coeficiente de segurança mínimo à profundidade de serviço (casco)


def p_gauge_mpa(depth_m: float, rho: float = RHO_SEA) -> float:
    return rho * G * depth_m / 1e6


def buckling_long_tube(e, nu, t, d_mean):
    """Pressão crítica de colapso elástico de tubo longo (Bresse): 2E/(1-ν²)·(t/D)³."""
    return 2 * e / (1 - nu ** 2) * (t / d_mean) ** 3


def buckling_von_mises_short(e, nu, t, r, length):
    """Aproximação de Windenburg-Trilling para cilindro curto entre anteparas (n lóbulos implícito)."""
    return 2.42 * e / (1 - nu ** 2) ** 0.75 * (t / (2 * r)) ** 2.5 / (length / (2 * r) - 0.45 * (t / (2 * r)) ** 0.5)


def plate_thickness(p, a, s_allow, clamped=False):
    """Espessura de placa circular sob pressão uniforme (Roark): apoiada 3(3+ν)pa²/8t², encastrada 3pa²/4t²."""
    nu = 0.33
    k = 3 / 4 if clamped else 3 * (3 + nu) / 8
    return math.sqrt(k * p * a ** 2 / s_allow)


def report(md):
    out = []
    p = out.append
    pg = p_gauge_mpa(DEPTH)
    p(f"Pressão manométrica a {DEPTH:.0f} m: {pg:.3f} MPa ({pg * 10:.2f} bar) em água salgada; "
      f"{p_gauge_mpa(DEPTH, RHO_FRESH):.3f} MPa em água doce.")
    p(f"Pressão de ensaio recomendada (1.5× serviço): {1.5 * pg:.3f} MPa ≈ {1.5 * DEPTH:.0f} m.")
    p("")
    p("### Casco cilíndrico — encurvadura e tensão circunferencial")
    p("")
    p("| Material | t (mm) | OD (mm) | P_cr tubo longo (MPa) | P_cr Windenburg (MPa) | SF encurvadura | σ_θ (MPa) | SF cedência | Veredicto |")
    p("|---|---:|---:|---:|---:|---:|---:|---:|---|")
    cases = [("Al 6061-T6", 3.0, 100), ("Al 6061-T6", 4.0, 100),
             ("PMMA (acrílico extrudido/fundido)", 5.0, 100), ("PMMA (acrílico extrudido/fundido)", 6.0, 100),
             ("PVC-U", 4.2, 110), ("PVC-U", 6.6, 110), ("POM-C (acetal)", 6.0, 100)]
    for name, t, od in cases:
        rho, e, nu, sy = MAT[name]
        dm = od - t
        pcr = buckling_long_tube(e, nu, t, dm)
        pcw = buckling_von_mises_short(e, nu, t, dm / 2, P["tube_len"])
        sig = pg * (od / 2) / t
        sfb, sfy = pcr / pg, sy / sig
        polymer = name.split()[0] in ("PMMA", "PVC-U", "POM-C")
        if sfb >= SF_TARGET and sfy >= 3 and not polymer:
            v = "OK"
        elif sfb >= SF_TARGET * 2 and sfy >= 4:
            v = "OK c/ fluência a validar"
        elif sfb >= SF_TARGET:
            v = "Marginal (fluência)"
        else:
            v = "Insuficiente"
        p(f"| {name} | {t} | {od} | {pcr:.2f} | {pcw:.2f} | {sfb:.1f} | {sig:.1f} | {sfy:.1f} | {v} |")
    p("")
    p("Notas: P_cr de tubo longo é conservadora (ignora o reforço das tampas). Para polímeros, o módulo "
      "a longo prazo (fluência, 6 meses, água) pode ser 1/2–1/3 do valor instantâneo — aplicar o SF a esse módulo. "
      "Tubos PVC-U Ø110 (EN 1452) são um formato normalizado; Ø100 não é. Ovalização do tubo reduz P_cr — exigir tolerância.")
    p("")
    p("### Tampas planas (Al 6061-T6, tensão admissível = cedência/3)")
    sa = MAT["Al 6061-T6"][3] / 3
    a = (P["od"] - 2 * P["tube_t"]) / 2
    ts = plate_thickness(pg, a, sa)
    tc = plate_thickness(pg, a, sa, clamped=True)
    p("")
    p(f"Raio livre a = {a:.0f} mm; espessura mínima apoiada {ts:.1f} mm, encastrada {tc:.1f} mm. "
      f"Adotado: flange {P['cap_flange_h']:.0f} mm + bujão {P['cap_plug_h']:.0f} mm (dominado pelas ranhuras de O-ring "
      f"e roscas dos passa-cascos, não pela pressão).")
    p("")
    # ---- massas e volumes ----
    p("### Massa, volume e flutuabilidade (configuração base, casco Al 4 mm, tampas Al)")
    p("")
    rho_al = MAT["Al 6061-T6"][0]
    ro, ri = P["od"] / 2, P["od"] / 2 - P["tube_t"]
    v_tube = math.pi * (ro ** 2 - ri ** 2) * P["tube_len"] * 1e-9
    v_cap = (math.pi * ro ** 2 * P["cap_flange_h"] + math.pi * ri ** 2 * P["cap_plug_h"]) * 1e-9 * 0.80  # 20% maquinado
    items = [  # nome, massa kg, z do CG desde a base do casco (mm), etiqueta
        ("Tubo Al 6061 Ø100×4×240", v_tube * rho_al, P["tube_len"] / 2, "E"),
        ("Tampa inferior Al", v_cap * rho_al, 10, "E"),
        ("Tampa superior Al", v_cap * rho_al, P["tube_len"] - 10, "E"),
        (f"{P['batt_n']}× célula D Li-SOCl2", P["batt_n"] * 0.100, 20 + P["batt_h"] / 2, "D: confirmar ~100 g"),
        ("PCB principal + modem + suportes impressos", 0.25, 140, "H"),
        ("Transdutor encapsulado (gargalo)", 0.15, P["tube_len"] + P["cap_flange_h"] + 25, "H"),
        ("Gaiola do gargalo (ASA impresso)", 0.06, P["tube_len"] + P["cap_flange_h"] + 25, "H"),
        ("Sensores + guarda da cabeça", 0.15, -P["cap_flange_h"] - 15, "H"),
        ("O-rings, parafusos, dessecante, passa-cascos", 0.10, 120, "H"),
    ]
    m_tot = sum(m for _, m, _, _ in items)
    zg = sum(m * z for _, m, z, _ in items) / m_tot
    v_hull = math.pi * ro ** 2 * (P["tube_len"] + 2 * P["cap_flange_h"]) * 1e-9
    v_ext = v_hull + 0.05e-3 + 0.04e-3  # + transdutor + sensores (volumes sólidos [H])
    p("| Componente | Massa (kg) | z CG (mm) | Origem |")
    p("|---|---:|---:|---|")
    for n, m, z, s in items:
        p(f"| {n} | {m:.3f} | {z:.0f} | {s} |")
    p(f"| **Total** | **{m_tot:.3f}** | **{zg:.0f}** | |")
    p("")
    for lab, rho in (("salgada", RHO_SEA), ("doce", RHO_FRESH)):
        b = v_ext * rho
        p(f"- Água {lab}: impulsão {b:.3f} kg-f, peso aparente {m_tot - b:+.3f} kg "
          f"({'afunda' if m_tot > b else 'flutua'}).")
    p(f"- Volume exterior deslocado: {v_ext * 1e3:.2f} L; volume interior livre "
      f"≈ {math.pi * ri ** 2 * (P['tube_len'] - 2 * P['cap_plug_h']) * 1e-6:.2f} L.")
    p("")
    p("### Requisitos de lastro / flutuação por modo")
    p("")
    w_sea = m_tot - v_ext * RHO_SEA
    p(f"- **Bottom**: peso aparente alvo ≥ 5 kg (corrente 0.5 m/s, coef. atrito 0.5, área frontal "
      f"{P['od'] * P['total_h'] * 1e-6:.3f} m² → arrasto ≈ {0.5 * RHO_SEA * 1.0 * P['od'] * P['total_h'] * 1e-6 * 0.25:.1f} N; "
      f"força de atrito necessária ≈ {0.5 * RHO_SEA * 1.0 * P['od'] * P['total_h'] * 1e-6 * 0.25 / (0.5 * G):.1f} kg). "
      f"Lastro em aço (ρ 7850): {(5 - w_sea) / (1 - RHO_SEA / 7850):.1f} kg de massa seca; em betão (ρ 2400): "
      f"{(5 - w_sea) / (1 - RHO_SEA / 2400):.1f} kg.")
    # Drift: colar de espuma, garrafa vertical, antena acima da água
    rho_foam = 200.0  # [H] espuma PVC reticulada/sintática baixa profundidade
    reserve = 0.5     # kg de flutuabilidade de reserva
    v_foam = (w_sea + reserve) / (RHO_SEA - rho_foam)
    p(f"- **Drift**: colar com {v_foam * 1e3:.1f} L de espuma (ρ {rho_foam:.0f} kg/m³ [H]) para {reserve} kg de reserva; "
      f"um anel Ø{P['collar_od']:.0f}/Ø{P['od']:.0f} mm teria altura ≈ "
      f"{v_foam / (math.pi / 4 * (P['collar_od'] ** 2 - P['od'] ** 2) * 1e-6) * 1e3:.0f} mm.")
    # estabilidade vertical da garrafa no modo Drift (colar à superfície)
    # aproximação: plano de água no colar; BM = I/V ; KB ~ centro do volume submerso
    r_wp = P["collar_od"] / 2 / 1000
    i_wp = math.pi * r_wp ** 4 / 4
    v_disp = (m_tot + v_foam * rho_foam) / RHO_SEA
    bm = i_wp / v_disp
    z_collar = P["tube_len"] - P["collar_h"] / 2           # colar no topo do casco
    z_head = -P["cap_flange_h"] - P["head_h"]
    kb = ((v_ext * (P["tube_len"] / 2 - 0)) + v_foam * 0.5 * z_collar) / (v_ext + v_foam * 0.5) / 1000 - z_head / 1000
    kg = (m_tot * zg + v_foam * rho_foam * z_collar) / (m_tot + v_foam * rho_foam) / 1000 - z_head / 1000
    gm = kb + bm - kg
    p(f"- **Drift — estabilidade (aprox.)**: KB ≈ {kb * 1000:.0f} mm, BM ≈ {bm * 1000:.0f} mm, KG ≈ {kg * 1000:.0f} mm "
      f"→ GM ≈ {gm * 1000:+.0f} mm ({'estável' if gm > 0 else 'INSTÁVEL: baixar CG/lastro na base'}). "
      "Baterias na base e lastro inferior aumentam GM.")
    p(f"- **Column**: garrafa ligeiramente negativa ({w_sea:+.2f} kg) presa à linha de amarração por abraçadeiras; "
      "flutuabilidade da linha assegurada por boia subsuperficial dimensionada para o conjunto.")
    print("\n".join(out))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", action="store_true")
    report(ap.parse_args().md)
