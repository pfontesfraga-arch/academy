#!/usr/bin/env python3
"""ORLA P02.1 — folha da vista explodida com balões numerados e lista de peças.

Entrada: imagem renderizada da montagem explodida (ORLA_P02_1_explodida.glb, render three.js) e o JSON com a posição
no ecrã de cada peça (gerado pelo mesmo render). Saída: p02/out/vista_explodida_p02_1.png/.pdf
Uso: python p02/cad/exploded_sheet_p02_1.py <render.png> <render.png.json>
SPDX-License-Identifier: CERN-OHL-W-2.0
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.image as mpimg  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
NAVY = "#13204a"

# (n.º, nós da montagem, designação, qtd., material / origem)
ITEMS = [
    (1, ["tampa_solar"], "Tampa solar com bujão e 2 O-rings", 1, "ASA laranja, impressa"),
    (2, ["laminado_solar", "celulas_solares"], "Laminado solar (células cortadas 15,6 mm)", 1, "comprado / laminado em epóxi"),
    (3, ["corpo_segmento_superior"], "Corpo, segmento superior Ø160×4 L150 (fêmea)", 1, "ASA branco maciço, impresso"),
    (4, ["corpo_segmento_inferior"], "Corpo, segmento inferior Ø160×4 L165 (macho)", 1, "ASA branco maciço, impresso; colado a epóxi"),
    (5, ["tampa_inferior"], "Tampa inferior, 2 O-rings, 4 passa-cascos M10", 1, "ASA maciço, impressa"),
    (6, ["bracadeira_BB", "bracadeira_EB"], "Meia-braçadeira com sapata da asa (BB/EB)", 2, "ASA navy, impressa"),
    (7, ["asa_BB", "asa_EB"], "Asa NACA 0015 amovível com lingueta", 2, "ASA navy, impressa deitada"),
    (8, ["longarina_CF_BB", "longarina_CF_EB"], "Longarina/conduta de cabo Ø8/6", 2, "tubo de carbono"),
    (9, ["conduta_BB", "conduta_EB"], "Conduta com estator de 3 braços", 2, "ASA navy, impressa"),
    (10, ["motor_BB", "motor_EB"], "Motor BLDC selado (envelope)", 2, "comprado"),
    (11, ["helice_BB", "helice_EB"], "Hélice 3 pás Ø46", 2, "laranja, comprada ou impressa"),
    (12, ["aranha_inferior"], "Aranha inferior / raiz da quilha", 1, "ASA navy, impressa"),
    (13, ["quilha_segmento_superior"], "Carenagem superior da quilha", 1, "ASA navy, impressa deitada"),
    (14, ["espinha_tubos_CF"], "Espinha da quilha, 2 tubos Ø8/6 L293", 2, "tubo de carbono"),
    (15, ["gaiola_sensores"], "Gaiola de sensores aberta", 1, "ASA navy, impressa"),
    (16, ["transdutor_envelope"], "Transdutor acústico ORLA-AP (envelope)", 1, "a selecionar"),
    (17, ["sensores_envelope"], "Sensores C/T/P (envelopes)", 1, "comprados"),
    (18, ["quilha_segmento_inferior"], "Carenagem inferior da quilha", 1, "ASA navy, impressa deitada"),
    (19, ["lastro_aco"], "Lastro, varão Ø50 cortado à medida", 1, "aço S235 pintado"),
    (20, ["cone_lastro_vante", "cone_lastro_re"], "Cones do bolbo (vante laranja, ré navy)", 2, "ASA, impressos"),
]


def main(img_path, pos_path):
    img = mpimg.imread(img_path)
    pos = json.load(open(pos_path))
    h, w = img.shape[:2]
    fig = plt.figure(figsize=(16.54, 11.69))
    ax = fig.add_axes([0.0, 0.03, 0.66, 0.92])
    ax.imshow(img)
    ax.set_xlim(-260, w + 120)
    ax.set_ylim(h, 0)
    ax.axis("off")
    cx = w / 2
    left, right = [], []
    for n, nodes, *_ in ITEMS:
        pts = [p for k in nodes for p in pos.get(k, [])]
        if not pts:
            continue
        x, y = min(pts, key=lambda p: abs(p[0] - cx)) if len(nodes) > 1 else pts[0]
        (left if x < cx else right).append((n, x, y))
    for side, lst in (("L", left), ("R", right)):
        lst.sort(key=lambda t: t[2])
        bx = -180 if side == "L" else w + 40
        ys = []
        for n, x, y in lst:
            yy = max(y, (ys[-1] + 52) if ys else 40)
            ys.append(yy)
            ax.annotate("", (x, y), (bx + (22 if side == "L" else -22), yy),
                        arrowprops=dict(arrowstyle="-", lw=0.6, color="#555", shrinkA=0, shrinkB=0))
            ax.plot([x], [y], "o", ms=2.5, color="#333")
            ax.add_patch(plt.Circle((bx, yy), 21, fc="white", ec=NAVY, lw=1.0))
            ax.text(bx, yy, str(n), ha="center", va="center", fontsize=9, fontweight="bold", color=NAVY)
    fig.text(0.02, 0.97, "ORLA P02.1 — Twin Wing Propulsion · vista explodida", fontsize=14, fontweight="bold", color=NAVY)
    tx = fig.add_axes([0.66, 0.05, 0.33, 0.88])
    tx.axis("off")
    y = 1.0
    tx.text(0.0, y, "N.º   Designação                                         Qtd.", fontsize=8.5, fontweight="bold",
            family="monospace", va="top")
    y -= 0.03
    for n, _, name, q, mat in ITEMS:
        tx.text(0.0, y, f"{n:>2}", fontsize=8.5, fontweight="bold", va="top", color=NAVY)
        tx.text(0.07, y, name, fontsize=8.3, va="top")
        tx.text(0.97, y, str(q), fontsize=8.3, va="top", ha="right")
        tx.text(0.07, y - 0.018, mat, fontsize=7.2, va="top", color="#666")
        y -= 0.042
    y -= 0.01
    notes = ("Fixações (A4): braçadeiras ↔ aranha 4× M4; aranha ↔ tampa inferior 3× M5 em insertos;\n"
             "aperto das braçadeiras 4× M5 passantes; asa ↔ sapata 2× M5 verticais por asa (insertos);\n"
             "tubos CF colados (epóxi) na aranha e no lastro; cones do bolbo 1× M6 axial cada.\n"
             "Ligações elétricas: cabo do motor dentro da longarina → canal da braçadeira → conector IP68\n"
             "na tampa inferior. Nenhuma peça estrutural atravessa a câmara estanque.")
    tx.text(0.0, y, notes, fontsize=7.4, va="top", color="#333")
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(OUT, f"vista_explodida_p02_1.{ext}"), dpi=170 if ext == "png" else None)
    print("vista_explodida_p02_1.{png,pdf} gerada")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
