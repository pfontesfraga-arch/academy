#!/usr/bin/env python3
"""ORLA P02.1 — desenho técnico cotado (A3, 3 vistas) gerado dos MESMOS parâmetros que o CAD e os cálculos navais.

Vistas (1.º diedro europeu não aplicado: vistas identificadas por legenda): frente (de vante, plano y-z), lado
(de bombordo, plano x-z) e planta (de cima, plano x-y). Linha de água de projeto, CG e CB vêm de p02_naval.design().
Saída: p02/out/desenho_cotado_p02_1.pdf / .svg / .png
Uso: python p02/cad/drawing_p02_1.py
SPDX-License-Identifier: CERN-OHL-W-2.0
"""
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Polygon  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import p02_naval as NV  # noqa: E402
import p02_params as P  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), "out")
mm = 1000.0
B, R, T, W, K = P.BODY, P.RING, P.THR, P.WING, P.KEEL
RB, RR, H = B["D"] / 2 * mm, B["D"] / 2 * mm + R["t"] * mm, B["H"] * mm
CAPR, CAPT = B["cap_top_D"] / 2 * mm, B["cap_top_t"] * mm
ZW, YT = W["z"] * mm, P.thruster_y() * mm
DRO, DRI, DL = T["duct_OD"] / 2 * mm, T["duct_ID"] / 2 * mm, T["duct_L"] * mm
YPAD = RR + W["pad"] * mm
YTIP = YT - DRO
KC, KT = K["c"] * mm, K["t"] * mm
ZB, BR = -K["H"] * mm, K["bulb_D"] / 2 * mm
CZ0, CZ1 = K["cage_z"][0] * mm, K["cage_z"][1] * mm
ST = R["spider_t"] * mm

NAVY, ORANGE, GREY, BLUE = "#13204a", "#ff6b0d", "#9aa3ad", "#2f7fb0"
LW = 0.7


def design_point():
    d = NV.design()
    pts, w = NV.disp_cloud(d["parts"])
    z_wl, cb = NV.equilibrium(pts, w, d["m"] / NV.RHO, "T", 0.0)
    d["cb"] = cb
    return d


def naca_outline(c, tc, x0=0.0, n=60):
    """Perfil com bordo de ataque a vante (+x), centrado na meia-corda; devolve (x, t) fechado."""
    xs = [0.5 * (1 - math.cos(math.pi * i / n)) for i in range(n + 1)]
    up = [(x0 + c / 2 - xi * c, P.naca_half_thickness(xi, tc) * c) for xi in xs]
    lo = [(x, -t) for x, t in reversed(up)]
    return up + lo


class Sheet:
    def __init__(self):
        self.fig = plt.figure(figsize=(16.54, 11.69))  # A3 paisagem (polegadas)
        self.ax = self.fig.add_axes([0.01, 0.01, 0.98, 0.98])
        self.ax.set_aspect("equal")
        self.ax.axis("off")

    def poly(self, pts, ox, oy, fc="none", ec=NAVY, lw=LW, **kw):
        self.ax.add_patch(Polygon([(ox + a, oy + b) for a, b in pts], closed=True, fc=fc, ec=ec, lw=lw, **kw))

    def rect(self, x0, x1, y0, y1, ox, oy, **kw):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], ox, oy, **kw)

    def circle(self, x, y, r, ox, oy, fc="none", ec=NAVY, lw=LW, **kw):
        self.ax.add_patch(Circle((ox + x, oy + y), r, fc=fc, ec=ec, lw=lw, **kw))

    def line(self, x0, y0, x1, y1, ox, oy, **kw):
        kw.setdefault("color", NAVY)
        kw.setdefault("lw", LW)
        self.ax.plot([ox + x0, ox + x1], [oy + y0, oy + y1], **kw)

    def text(self, x, y, s, ox, oy, **kw):
        kw.setdefault("fontsize", 7)
        kw.setdefault("color", "#222")
        self.ax.text(ox + x, oy + y, s, **kw)

    def dim_h(self, x0, x1, y, ox, oy, label=None, ext_from=None, col="#333"):
        lab = label or f"{abs(x1 - x0):.0f}"
        self.ax.annotate("", (ox + x0, oy + y), (ox + x1, oy + y),
                         arrowprops=dict(arrowstyle="<|-|>", lw=0.5, color=col, shrinkA=0, shrinkB=0, mutation_scale=6))
        if ext_from is not None:
            for x, yf in zip((x0, x1), ext_from):
                self.line(x, yf, x, y + (2 if y > yf else -2), ox, oy, lw=0.3, color="#666")
        self.text((x0 + x1) / 2, y + 2.5, lab, ox, oy, ha="center", va="bottom", fontsize=6.5, color=col)

    def dim_v(self, y0, y1, x, ox, oy, label=None, ext_from=None, side="left", col="#333"):
        lab = label or f"{abs(y1 - y0):.0f}"
        self.ax.annotate("", (ox + x, oy + y0), (ox + x, oy + y1),
                         arrowprops=dict(arrowstyle="<|-|>", lw=0.5, color=col, shrinkA=0, shrinkB=0, mutation_scale=6))
        if ext_from is not None:
            for yy, xf in zip((y0, y1), ext_from):
                self.line(xf, yy, x + (2 if x > xf else -2), yy, ox, oy, lw=0.3, color="#666")
        dx = -2.5 if side == "left" else 2.5
        self.text(x + dx, (y0 + y1) / 2, lab, ox, oy, ha="right" if side == "left" else "left", va="center",
                  rotation=90, fontsize=6.5, color=col)

    def marker(self, x, y, ox, oy, label, color):
        self.circle(x, y, 5, ox, oy, fc="white", ec=color, lw=0.8)
        self.ax.add_patch(Polygon([(ox + x, oy + y), (ox + x + 5, oy + y), (ox + x + 5 * math.cos(math.pi / 2), oy + y + 5)],
                                  closed=False, fc=color, ec=color, lw=0))
        self.ax.add_patch(Polygon([(ox + x, oy + y), (ox + x - 5, oy + y), (ox + x, oy + y - 5)], fc=color, ec=color, lw=0))
        self.text(x + 7, y, label, ox, oy, va="center", fontsize=7, color=color, fontweight="bold")


def front_view(s, d, ox, oy):
    """Vista de frente (observador a vante, a olhar para ré): horizontal = y (bombordo à direita), vertical = z."""
    z_wl = d["z_wl"] * mm
    # corpo, tampa, anel, aranha
    s.rect(-RB, RB, 0, H, ox, oy, fc="#f3f3f1")
    s.rect(-CAPR, CAPR, H, H + CAPT, ox, oy, fc=ORANGE, ec="#a04000")
    s.rect(-RR, RR, 0, R["h"] * mm, ox, oy, fc=NAVY, ec=NAVY)
    s.rect(-R["spider_D"] / 2 * mm, R["spider_D"] / 2 * mm, -ST, 0, ox, oy, fc=NAVY, ec=NAVY)
    # asas (espessura afilada) e condutas
    t_root = W["tc"] * W["c_root"] * mm
    t_tip = W["tc"] * P.chord(YTIP / mm) * mm
    for sg in (1, -1):
        s.poly([(sg * RR, ZW - t_root / 2), (sg * YTIP, ZW - t_tip / 2), (sg * YTIP, ZW + t_tip / 2), (sg * RR, ZW + t_root / 2)],
               ox, oy, fc=NAVY, ec=NAVY)
        s.circle(sg * YT, ZW, DRO, ox, oy, fc=NAVY, ec=NAVY)
        s.circle(sg * YT, ZW, DRI, ox, oy, fc="white", ec=NAVY)
        s.circle(sg * YT, ZW, T["prop_D"] / 2 * mm, ox, oy, fc="none", ec=ORANGE, lw=0.6, ls="--")
        s.circle(sg * YT, ZW, T["motor_D"] / 2 * mm, ox, oy, fc="#333", ec="#333")
        s.line(sg * YT - DRO - 6, ZW, sg * YT + DRO + 6, ZW, ox, oy, lw=0.3, ls="-.", color="#555")
    # quilha
    keel_top = -ST - 6
    s.rect(-KT / 2, KT / 2, CZ1, keel_top, ox, oy, fc=NAVY, ec=NAVY)
    s.rect(-KT / 2, KT / 2, ZB + BR - 2, CZ0, ox, oy, fc=NAVY, ec=NAVY)
    cw = K["cage_W"] / 2 * mm
    s.rect(-cw, cw, CZ0, CZ0 + 5, ox, oy, fc=NAVY, ec=NAVY)
    s.rect(-cw, cw, CZ1 - 5, CZ1, ox, oy, fc=NAVY, ec=NAVY)
    for yy in (cw - 6, -(cw - 6)):
        s.rect(yy - 3, yy + 3, CZ0, CZ1, ox, oy, fc="none", ec=NAVY, lw=0.5)
    s.rect(-4, 4, ZB + BR - 20, -2, ox, oy, fc="none", ec="#111", lw=0.4, ls=":")
    s.circle(0, ZB, BR, ox, oy, fc="#8c9096", ec="#555")
    s.text(0, (CZ0 + CZ1) / 2, "gaiola\naberta", ox, oy, ha="center", va="center", fontsize=6, color=NAVY)
    # linha de água
    s.line(-260, z_wl, 260, z_wl, ox, oy, color=BLUE, lw=0.9)
    s.text(-258, z_wl + 3, f"LA de projeto (água salgada)  z = {z_wl:.0f}", ox, oy, color=BLUE, fontsize=6.5)
    s.line(200, z_wl + 8, 260, z_wl + 8, ox, oy, color=BLUE, lw=0.5, ls="--")
    s.text(200, z_wl + 11, "LA água doce +8", ox, oy, color=BLUE, fontsize=6)
    # CG e CB
    s.marker(0, d["cg"][2] * mm, ox, oy, f"CG z={d['cg'][2] * mm:.0f}", "#c0392b")
    s.marker(0, d["cb"][2] * mm, ox, oy, f"CB z={d['cb'][2] * mm:.0f}", BLUE)
    # cotas
    s.dim_h(-YT - DRO, YT + DRO, H + CAPT + 40, ox, oy, f"envergadura total {2 * (YT + DRO):.0f}", ext_from=(ZW + DRO, ZW + DRO))
    s.dim_h(-YT, YT, ZW + DRO + 75, ox, oy, f"entre eixos {2 * YT:.0f}", ext_from=(ZW, ZW))
    s.dim_h(-RB, RB, H - 20, ox, oy, f"Ø{2 * RB:.0f}")
    s.dim_h(-CAPR, CAPR, H + CAPT + 12, ox, oy, f"Ø{2 * CAPR:.0f} tampa solar", ext_from=(H + CAPT, H + CAPT))
    s.dim_h(RR, YTIP, ZW - 24, ox, oy, f"{YTIP - RR:.0f}", ext_from=(ZW - 6, ZW - 6))
    s.text((RR + YTIP) / 2, ZW - 34, "vão livre asa", ox, oy, ha="center", fontsize=6)
    s.dim_v(ZW, z_wl, YT + DRO + 20, ox, oy, f"imersão eixo {z_wl - ZW:.0f}", ext_from=(YT, YT), side="right")
    s.dim_v(z_wl, H, 110, ox, oy, f"bordo livre {H - z_wl:.0f}", side="right")
    s.dim_v(ZB - BR, H + CAPT, -YT - DRO - 30, ox, oy, f"altura total {H + CAPT - ZB + BR:.0f}", ext_from=(-BR, -CAPR))
    s.dim_v(ZB - BR, z_wl, -YT - DRO - 8, ox, oy, f"calado {z_wl - ZB + BR:.0f}", ext_from=(-BR, -RB))
    s.dim_v(ZB, 0, 60, ox, oy, f"quilha {-ZB:.0f}", ext_from=(0, RB), side="right")
    s.text(KT / 2 + 4, -55, f"t = {KT:.0f} (NACA 00{round(KT / KC * 100)})", ox, oy, fontsize=6)
    s.text(0, ZB - BR - 30, "VISTA DE FRENTE (de vante)", ox, oy, ha="center", fontsize=9, fontweight="bold", color=NAVY)


def side_view(s, d, ox, oy, mb):
    """Vista lateral de bombordo: horizontal = x (vante à direita), vertical = z."""
    z_wl = d["z_wl"] * mm
    s.rect(-RB, RB, 0, H, ox, oy, fc="#f3f3f1")
    s.rect(-CAPR, CAPR, H, H + CAPT, ox, oy, fc=ORANGE, ec="#a04000")
    s.rect(-RR - 12, RR + 12, 8, R["h"] * mm - 8, ox, oy, fc=NAVY, ec=NAVY)   # orelhas de aperto
    s.rect(-RR, RR, 0, R["h"] * mm, ox, oy, fc=NAVY, ec=NAVY)
    s.rect(-R["spider_D"] / 2 * mm, R["spider_D"] / 2 * mm, -ST, 0, ox, oy, fc=NAVY, ec=NAVY)
    # conduta e motor/hélice (à frente do corpo no desenho, linha de eixo)
    s.rect(-DL / 2, DL / 2, ZW - DRO, ZW + DRO, ox, oy, fc="none", ec=NAVY, lw=0.9)
    s.rect(-14, -14 + T["motor_L"] * mm, ZW - T["motor_D"] / 2 * mm, ZW + T["motor_D"] / 2 * mm, ox, oy, fc="#333", ec="#333")
    s.rect(-26, -14, ZW - T["prop_D"] / 2 * mm, ZW + T["prop_D"] / 2 * mm, ox, oy, fc=ORANGE, ec=ORANGE, alpha=0.8)
    s.line(-DL / 2 - 25, ZW, DL / 2 + 25, ZW, ox, oy, lw=0.3, ls="-.", color="#bbb")
    # quilha (perfil em planta lateral: corda)
    keel_top = -ST - 6
    s.rect(-KC / 2 + 4, KC / 2, CZ1, keel_top, ox, oy, fc=NAVY, ec=NAVY)
    s.rect(-KC / 2 + 4, KC / 2, ZB + BR - 2, CZ0, ox, oy, fc=NAVY, ec=NAVY)
    s.rect(-KC / 2, KC / 2, CZ0, CZ0 + 5, ox, oy, fc=NAVY, ec=NAVY)
    s.rect(-KC / 2, KC / 2, CZ1 - 5, CZ1, ox, oy, fc=NAVY, ec=NAVY)
    for xx in (KC / 2 - 14, -(KC / 2 - 14)):
        s.rect(xx - 3, xx + 3, CZ0, CZ1, ox, oy, fc="none", ec=NAVY, lw=0.5)
    for xr in K["rod_x"]:
        s.rect(xr * mm - 4, xr * mm + 4, ZB + BR - 20, -2, ox, oy, fc="#222", ec="#222", alpha=0.85)
    xd = -36.0
    zx = P.EQUIP[5][2] * mm
    s.rect(xd - 18, xd + 18, zx - 17.5, zx + 17.5, ox, oy, fc="#a9b4bf", ec="#555")
    s.text(xd, zx, "TX/RX\nacúst.", ox, oy, ha="center", va="center", fontsize=5.5)
    zs = P.EQUIP[6][2] * mm
    s.rect(30, 46, zs - 22, zs + 22, ox, oy, fc="#a9b4bf", ec="#555")
    s.text(48, zs, "C/T/P", ox, oy, va="center", fontsize=5.5)
    # lastro + cones
    L = mb / (K["rho_ballast"] * math.pi * (K["bulb_D"] / 2) ** 2) * mm
    s.rect(-L / 2, L / 2, ZB - BR, ZB + BR, ox, oy, fc="#8c9096", ec="#555")
    s.poly([(L / 2, ZB - BR), (L / 2 + 34, ZB - 5), (L / 2 + 34, ZB + 5), (L / 2, ZB + BR)], ox, oy, fc=ORANGE, ec="#a04000")
    s.poly([(-L / 2, ZB - BR), (-L / 2 - 46, ZB - 5), (-L / 2 - 46, ZB + 5), (-L / 2, ZB + BR)], ox, oy, fc=NAVY, ec=NAVY)
    s.line(-150, z_wl, 150, z_wl, ox, oy, color=BLUE, lw=0.9)
    s.ax.annotate("", (ox + 140, oy + H + 55), (ox + 90, oy + H + 55),
                  arrowprops=dict(arrowstyle="-|>", lw=0.8, color=NAVY, mutation_scale=8))
    s.text(92, H + 59, "vante (+x)", ox, oy, fontsize=6.5, color=NAVY)
    # cotas
    s.dim_h(-KC / 2 + 4, KC / 2, CZ1 + 12, ox, oy, f"quilha c={KC:.0f}", col="white")
    s.dim_h(-L / 2, L / 2, ZB - BR - 12, ox, oy, f"lastro aço Ø{2 * BR:.0f}×{L:.0f} ({mb:.2f} kg)", ext_from=(ZB - BR, ZB - BR))
    s.dim_h(-L / 2 - 46, L / 2 + 34, ZB - BR - 30, ox, oy, f"bolbo {L + 80:.0f}", ext_from=(ZB - 5, ZB - 5))
    s.dim_v(CZ0, CZ1, KC / 2 + 30, ox, oy, f"gaiola {CZ1 - CZ0:.0f}", ext_from=(KC / 2, KC / 2), side="right")
    s.dim_v(CZ1, 0, KC / 2 + 12, ox, oy, f"{-CZ1:.0f}", ext_from=(KC / 2, RB), side="right")
    s.dim_h(-DL / 2, DL / 2, ZW + DRO + 8, ox, oy, f"conduta {DL:.0f}")
    s.dim_v(0, R["h"] * mm, -RR - 22, ox, oy, f"anel {R['h'] * mm:.0f}", ext_from=(-RR - 12, -RR))
    s.text(0, ZB - BR - 60, "VISTA LATERAL (de bombordo)", ox, oy, ha="center", fontsize=9, fontweight="bold", color=NAVY)


def top_view(s, d, ox, oy):
    """Planta (de cima, sem tampa solar recortada): horizontal = y (bombordo à esquerda), vertical = x (vante para cima)."""
    s.circle(0, 0, CAPR, ox, oy, fc=ORANGE, ec="#a04000")
    s.circle(0, 0, CAPR - 11.5, ox, oy, fc="#1a2a5c", ec="#888", lw=0.4)
    for sg in (1, -1):
        c0, c1 = W["c_root"] * mm, P.chord(YTIP / mm) * mm
        y0, y1 = -sg * CAPR, -sg * YTIP
        s.poly([(y0, c0 / 2), (y1, c1 / 2), (y1, -c1 / 2), (y0, -c0 / 2)], ox, oy, fc=NAVY, ec=NAVY)
        s.rect(-sg * (YT - DRO), -sg * (YT + DRO), -DL / 2, DL / 2, ox, oy, fc=NAVY, ec=NAVY)
        s.line(-sg * YT, -DL / 2 - 30, -sg * YT, DL / 2 + 12, ox, oy, lw=0.3, ls="-.", color="#555")
        s.ax.annotate("", (ox - sg * YT, oy - DL / 2 - 26), (ox - sg * YT, oy - DL / 2 - 4),
                      arrowprops=dict(arrowstyle="-|>", lw=0.6, color=ORANGE, mutation_scale=7))
        xs = W["spar_x"] * mm
        s.line(-sg * (RR + 8), xs, -sg * YTIP, xs, ox, oy, color="#bbb", lw=0.4, ls="--")
    s.text(-YT, -DL / 2 - 36, "jato", ox, oy, ha="center", fontsize=6, color=ORANGE)
    s.dim_v(-W["c_root"] * mm / 2, W["c_root"] * mm / 2, -CAPR - 8, ox, oy, f"c {W['c_root'] * mm:.0f}", col="white")
    c1 = P.chord(YTIP / mm) * mm
    s.dim_v(-c1 / 2, c1 / 2, -YTIP + 6, ox, oy, f"c {c1:.0f}", side="right", col="white")
    s.dim_h(-YT - DRO, YT + DRO, CAPR + 20, ox, oy, f"{2 * (YT + DRO):.0f}", ext_from=(DL / 2, DL / 2))
    s.text(0, -CAPR - 10, f"perfil NACA 00{int(W['tc'] * 100)} · longarina CF Ø{W['spar_OD'] * mm:.0f} (tracejado)",
           ox, oy, ha="center", va="top", fontsize=6)
    s.text(-YT - DRO, -DL / 2 - 20, "BB", ox, oy, fontsize=8, fontweight="bold")
    s.text(YT + DRO - 12, -DL / 2 - 20, "EB", ox, oy, fontsize=8, fontweight="bold")
    s.text(0, -CAPR - 32, "PLANTA (de cima; vante para cima)", ox, oy, ha="center", fontsize=9, fontweight="bold", color=NAVY)


def title_block(s, d, mb, ox, oy):
    m = d["m"]
    bm = math.pi * RB ** 4 / 4 / (m / NV.RHO * 1e9)
    gm = d["cb"][2] * mm + bm - d["cg"][2] * mm
    rows = [
        ("Projeto", "ORLA P02.1 — Twin Wing Propulsion"),
        ("Desenho", "Arranjo geral cotado, 3 vistas"),
        ("Unidades / eixos", "mm, kg; x vante, y bombordo, z cima; z = 0 base do corpo"),
        ("Fonte", "p02/p02_params.py (cálculos e CAD da mesma fonte)"),
        ("Massa total", f"{m:.2f} kg (lastro aço {mb:.2f} kg)"),
        ("CG / CB", f"z = {d['cg'][2] * mm:.0f} / {d['cb'][2] * mm:.0f} mm"),
        ("GM (transv. = longit.)", f"≈ {gm:.0f} mm; autorrecuperação 0–175°" if gm else "-"),
        ("Linha de água", f"z = {d['z_wl'] * mm:.0f} mm (água salgada); +8 mm em água doce"),
        ("Materiais", "impresso ASA (corpo e tampas maciços, 2 segm. colados);"),
        ("", "tubos CF Ø8/6 (longarinas, espinha); lastro aço S235 pintado"),
        ("Estado", "PRÉ-DIMENSIONAMENTO — validar em tanque (E-P02-01…08)"),
        ("Licença", "CERN-OHL-W-2.0"),
    ]
    y = 0
    s.rect(0, 350, -len(rows) * 11 - 4, 6, ox, oy, fc="white", ec=NAVY, lw=0.8)
    for k, v in rows:
        s.text(4, y - 2, k, ox, oy, fontsize=6.5, fontweight="bold", va="center")
        s.text(96, y - 2, v, ox, oy, fontsize=6.5, va="center")
        y -= 11


def main():
    d = design_point()
    mb = d["mb"]
    s = Sheet()
    front_view(s, d, 0, 0)
    side_view(s, d, 560, 0, mb)
    top_view(s, d, 960, 170)
    title_block(s, d, mb, 820, -225)
    s.ax.set_xlim(-330, 1180)
    s.ax.set_ylim(-420, 420)
    s.ax.text(-325, 410, "ORLA P02.1 — Twin Wing Propulsion · desenho cotado (gerado por p02/cad/drawing_p02_1.py)",
              fontsize=11, fontweight="bold", color=NAVY, va="top")
    for ext in ("pdf", "svg", "png"):
        s.fig.savefig(os.path.join(OUT, f"desenho_cotado_p02_1.{ext}"), dpi=200 if ext == "png" else None)
    print("desenho_cotado_p02_1.{pdf,svg,png} gerado")


if __name__ == "__main__":
    main()
