#!/usr/bin/env python3
"""ORLA P02.3 CARAVELA — prancha de design (renders + biomimética + CMF + números-chave), em matplotlib.

Lê os renders de p02_3/out e os números de p02_3/docs/resultados/caravela_hidro.md (nenhum valor escrito à mão).
Saída: p02_3/out/prancha_design_caravela.png
SPDX-License-Identifier: CERN-OHL-W-2.0
"""
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.image as mpimg  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import caravela_params as G  # noqa: E402

OUT = os.path.join(HERE, "out")
HYD = os.path.join(HERE, "docs", "resultados", "caravela_hidro.md")
BG, FG, MUTED, ACC = "#101215", "#e9ecef", "#8b939c", "#ff5c00"


def numbers():
    t = open(HYD, encoding="utf-8").read()

    def f(pat):
        m = re.search(pat, t)
        return m.group(1) if m else "—"
    return dict(disp=f(r"Deslocamento ([\d.]+) kg"), gm=f(r"\*\*GM ≈ (\d+) mm\*\*"),
                fill=f(r"\*\*([\d.]+) kg\*\* de granalha"), parts=f(r"\| Peças impressas \(ASA\) \|[^|]*\| (\d+) peças"),
                wl=f(r"z = \*\*(\d+) mm\*\*"), gzmax=f(r"\| GZ máximo \|[^|]*\| (\d+ mm a \d+°)"))


def crop(img, fx=(0.0, 1.0), fy=(0.0, 1.0)):
    h, w = img.shape[:2]
    return img[int(fy[0] * h):int(fy[1] * h), int(fx[0] * w):int(fx[1] * w)]


def main():
    n = numbers()
    fig = plt.figure(figsize=(16, 9), dpi=150, facecolor=BG)
    # renders
    hero = mpimg.imread(os.path.join(OUT, "render_caravela_heroi.png"))
    ax = fig.add_axes([0.0, 0.0, 0.50, 0.92])
    ax.imshow(crop(hero, (0.22, 0.78), (0.08, 0.96)))
    ax.axis("off")
    top = mpimg.imread(os.path.join(OUT, "render_caravela_topo.png"))
    ax = fig.add_axes([0.47, 0.47, 0.25, 0.45])
    ax.imshow(crop(top, (0.25, 0.80), (0.20, 0.78)))
    ax.axis("off")
    wl = mpimg.imread(os.path.join(OUT, "render_caravela_linha_agua.png"))
    ax = fig.add_axes([0.73, 0.47, 0.25, 0.45])
    ax.imshow(crop(wl, (0.22, 0.78), (0.15, 0.80)))
    ax.axis("off")
    t = fig.add_axes([0, 0, 1, 1], facecolor="none")
    t.set_xlim(0, 1)
    t.set_ylim(0, 1)
    t.axis("off")
    t.text(0.02, 0.955, "ORLA P02.3", color=FG, fontsize=26, weight="bold", va="center")
    t.text(0.165, 0.955, "CARAVELA", color=ACC, fontsize=26, weight="bold", va="center")
    t.text(0.30, 0.955, "plataforma de superfície · balão da caravela-portuguesa · vela de caravela · branco e laranja · "
           "tudo impresso, propulsores e hélices comprados", color=MUTED, fontsize=11, va="center")
    t.text(0.48, 0.475, "balão com a tampa embutida; crista de ponta a ponta", color=MUTED, fontsize=9)
    t.text(0.74, 0.475, f"linha de água {n['wl']} mm: à vista o balão, a crista e a vela", color=MUTED, fontsize=9)
    # biomimética
    y = 0.425
    t.text(0.50, y, "Caravela-portuguesa (Physalia) + caravela + Rhizostoma  →  produto", color=FG, fontsize=13, weight="bold")
    for a, b in G.BIOMIMETICS:
        y -= 0.047
        t.text(0.50, y, "▸ " + a, color=MUTED, fontsize=8.6)
        t.text(0.515, y - 0.022, b, color=FG, fontsize=8.6)
    # CMF
    x = 0.50
    t.text(x, 0.118, "CMF", color=FG, fontsize=11, weight="bold")
    for k in ("branco", "sinal", "grafite", "carbono", "solar"):
        rgb = G.CMF[k][0]
        t.add_patch(Rectangle((x + 0.035, 0.103), 0.028, 0.035, color=rgb, ec="#3a3f45", lw=0.8))
        t.text(x + 0.068, 0.126, k, color=FG, fontsize=8.5)
        t.text(x + 0.068, 0.107, f"rug. {G.CMF[k][1]:.2f}", color=MUTED, fontsize=7.5)
        x += 0.092
    # números
    kv = [("deslocamento", f"{n['disp']} kg"), ("GM", f"{n['gm']} mm"), ("GZ máx.", n["gzmax"]),
          ("lastro impresso", f"{n['fill']} kg granalha"), ("peças impressas", n["parts"])]
    x = 0.50
    for k, v in kv:
        t.text(x, 0.058, k, color=MUTED, fontsize=8)
        t.text(x, 0.030, v, color=FG, fontsize=10, weight="bold")
        x += 0.10
    t.text(0.02, 0.02, "build123d · OpenCascade · three.js PBR · glTF · STEP · 3MF — código aberto; "
           "hidrostática calculada do próprio CAD", color=MUTED, fontsize=8.5)
    t.text(0.02, 0.045, "Estudo de conceito: nada construído nem ensaiado.", color=MUTED, fontsize=8.5)
    p = os.path.join(OUT, "prancha_design_caravela.png")
    fig.savefig(p, facecolor=BG)
    print(p)


if __name__ == "__main__":
    main()
