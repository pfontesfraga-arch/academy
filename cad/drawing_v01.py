#!/usr/bin/env python3
"""Desenho técnico 2D cotado (corte longitudinal A-A) gerado a partir de orla_params.py.
Saída: cad/out/desenho_cotado_v01.svg e .pdf. Uso: python cad/drawing_v01.py (requer matplotlib)
SPDX-License-Identifier: CERN-OHL-W-2.0
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

from orla_params import P  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
R, t, L = P["od"] / 2, P["tube_t"], P["tube_len"]
RI, fh, ph = R - t, P["cap_flange_h"], P["cap_plug_h"]
HATCH = dict(facecolor="#d9dde3", edgecolor="k", lw=0.8, hatch="////")
PRINT = dict(facecolor="#cfe3f5", edgecolor="k", lw=0.8)


def dim(ax, p1, p2, off, text, vertical):
    (x1, y1), (x2, y2) = p1, p2
    if vertical:
        x = off
        ax.plot([x1, x], [y1, y1], "k", lw=0.4); ax.plot([x2, x], [y2, y2], "k", lw=0.4)
        ax.annotate("", (x, y1), (x, y2), arrowprops=dict(arrowstyle="<->", lw=0.6))
        ax.text(x + 2, (y1 + y2) / 2, text, rotation=90, va="center", fontsize=7)
    else:
        y = off
        ax.plot([x1, x1], [y1, y], "k", lw=0.4); ax.plot([x2, x2], [y2, y], "k", lw=0.4)
        ax.annotate("", (x1, y), (x2, y), arrowprops=dict(arrowstyle="<->", lw=0.6))
        ax.text((x1 + x2) / 2, y + 2, text, ha="center", fontsize=7)


def main():
    fig, ax = plt.subplots(figsize=(8.27, 11.69))  # A4
    ax.set_aspect("equal"); ax.axis("off")
    for s in (-1, 1):
        # tubo (corte)
        ax.add_patch(Rectangle((s * RI if s > 0 else -R, 0), t, L, **HATCH))
        # tampas: flange + bujão com ranhuras
        for top in (False, True):
            zf = L if top else -fh
            ax.add_patch(Rectangle((0 if s > 0 else -R, zf), R, fh, **HATCH))
            zp = L - ph if top else 0
            # parede anelar do bujão (8 mm), com as ranhuras de O-ring
            ax.add_patch(Rectangle(((RI - 8) if s > 0 else -(RI - 0.1), zp), 8 - 0.1, ph, **HATCH))
            for gz in P["groove_z"]:
                zc = (L - gz) if top else gz
                ax.add_patch(Rectangle((s * (RI - 0.1 - P["oring_groove_depth"]) if s > 0 else -(RI - 0.1),
                                        zc - P["oring_groove_w"] / 2), P["oring_groove_depth"], P["oring_groove_w"],
                                       facecolor="white", edgecolor="k", lw=0.6))
                cx = s * (RI - 0.1 - P["oring_groove_depth"] / 2 - 0.3)
                ax.add_patch(plt.Circle((cx, zc), P["oring_cs"] / 2, color="k"))
            # fundo do bujão (zona central)
            ax.add_patch(Rectangle((0 if s > 0 else -(RI - 8), (L - ph) if top else ph - 6), RI - 8, 6, **HATCH))
        # gargalo (cone impresso)
        ax.add_patch(Polygon([(s * R, L + fh), (s * P["neck_od_top"] / 2, L + fh + P["neck_h"]),
                              (s * (P["neck_od_top"] / 2 - 3), L + fh + P["neck_h"]), (s * (R - 3), L + fh)], **PRINT))
        # cabeça de sensores
        ax.add_patch(Rectangle((s * (R - 3) if s > 0 else -R, -fh - P["head_h"]), 3, P["head_h"], **PRINT))
    # transdutor, sensores, baterias, PCB
    ax.add_patch(Rectangle((-P["transducer_d"] / 2, L + fh + 4), P["transducer_d"], P["transducer_h"],
                           facecolor="#f2c94c", edgecolor="k", lw=0.8))
    ax.text(0, L + fh + 4 + P["transducer_h"] / 2, "transdutor\n[H]", ha="center", va="center", fontsize=6)
    for x in (-25, 25):
        ax.add_patch(Rectangle((x - 6, -fh - 25), 12, 25, facecolor="#9bd3ae", edgecolor="k", lw=0.6))
    ax.text(0, -fh - 14, "sensores", ha="center", fontsize=6)
    z0 = ph + 2 + 3
    for x in (-(P["batt_d"] / 2 + 1), P["batt_d"] / 2 + 1):
        ax.add_patch(Rectangle((x - P["batt_d"] / 2, z0), P["batt_d"], P["batt_h"], facecolor="#f4a261", edgecolor="k", lw=0.8))
    ax.text(0, z0 + P["batt_h"] + 3, "2× célula D", ha="center", fontsize=6)
    zp = ph + 2 + P["batt_h"] + 20
    ax.add_patch(Rectangle((-P["pcb_d"] / 2, zp), P["pcb_d"], P["pcb_t"] * 2, facecolor="#2a9d8f", edgecolor="k", lw=0.6))
    ax.text(0, zp + 6, "PCB principal Ø84", ha="center", fontsize=6)
    ax.add_patch(Rectangle((-30, zp + 15), 60, 30, facecolor="none", edgecolor="k", lw=0.6, ls="--"))
    ax.text(0, zp + 30, "módulo modem\n(envelope)", ha="center", va="center", fontsize=6)
    ax.plot([0, 0], [-fh - P["head_h"] - 10, L + fh + P["neck_h"] + 10], "k-.", lw=0.5)
    # cotas
    zb, zt = -fh - P["head_h"], L + fh + P["neck_h"]
    dim(ax, (R, zb), (R, zt), R + 40, f"{zt - zb:.0f} (total)", True)
    dim(ax, (R, 0), (R, L), R + 22, f"{L:.0f} tubo", True)
    dim(ax, (R, L + fh), (R, zt), R + 10, f"{P['neck_h']:.0f}", True)
    dim(ax, (R, zb), (R, -fh), R + 10, f"{P['head_h']:.0f}", True)
    dim(ax, (-R, L), (-R, L + fh), -R - 12, f"{fh:.0f}", True)
    dim(ax, (-R, L - ph), (-R, L), -R - 24, f"{ph:.0f}", True)
    dim(ax, (-R, zb), (R, zb), zb - 15, f"Ø{P['od']:.0f}", False)
    dim(ax, (-RI, 215), (RI, 215), 205, f"Ø{2 * RI:.0f} int.", False)
    dim(ax, (-P["neck_od_top"] / 2, zt), (P["neck_od_top"] / 2, zt), zt + 8, f"Ø{P['neck_od_top']:.0f}", False)
    ax.text(-R - 5, 60, f"parede {t:.0f} mm\nAl 6061-T6", ha="right", fontsize=6)
    ax.text(0, zb - 40, "ORLA V0.1 — Corte longitudinal A-A (sem escala — usar as cotas)\n"
            "Tracejado = casco/tampas maquinados (Al 6061-T6 anodizado); azul = peças impressas (ASA/PETG).\n"
            "O-rings: 2 radiais por tampa, secção 3.53 mm (série a confirmar). Cotas em mm. "
            "[H] = envelope reservado, componente por selecionar.", ha="center", fontsize=6.5)
    ax.set_xlim(-R - 70, R + 70); ax.set_ylim(zb - 55, zt + 25)
    for ext in ("svg", "pdf"):
        fig.savefig(os.path.join(OUT, f"desenho_cotado_v01.{ext}"), bbox_inches="tight")
    if len(sys.argv) > 1:   # pré-visualização PNG opcional: python drawing_v01.py caminho.png
        fig.savefig(sys.argv[1], dpi=110, bbox_inches="tight")


if __name__ == "__main__":
    main()
