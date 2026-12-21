#!/usr/bin/env python3
"""Lista de materiais ORLA P02.1 com custos ESTIMADOS (ordens de grandeza [E], não cotações).

Junta bom_p02_1.csv (peças compradas/maquinadas) com as peças impressas, cuja massa vem dos volumes do CAD
(p02/docs/resultados/p02_1_cad_pecas.md, gerado por p02/cad/orla_p02_1.py) × fração de enchimento × densidade do ASA.
Uso: python p02/hardware/bom_p02_1.py > p02/docs/resultados/p02_1_bom.md
SPDX-License-Identifier: CERN-OHL-W-2.0
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import p02_params as P  # noqa: E402

ASA_EUR_KG = (25.0, 40.0)      # [E] filamento ASA de marca; ±
PRINT_WASTE = 1.15             # [H] suportes, purga, falhas
ENERGY_EUR = (0.3, 0.8)        # [E] eletricidade + desgaste da impressora por peça grande


def printed_parts():
    path = os.path.join(os.path.dirname(HERE), "docs", "resultados", "p02_1_cad_pecas.md")
    rows = []
    for line in open(path, encoding="utf-8"):
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) == 4 and "impresso" in c[1]:
            try:
                rows.append((c[0], float(c[2])))
            except ValueError:
                pass
    return rows


def main():
    fill, rho = P.PRINT["fill"], P.PRINT["rho_ASA"]
    tot = [0.0, 0.0]
    groups = {}
    print("# ORLA P02.1 — lista de materiais e custos estimados (protótipo, 1 unidade)\n")
    print("> **Todos os valores em € são estimativas de ordem de grandeza [E]** para compras de retalho/maker em 2026, "
          "sem IVA nem portes. **Nenhuma cotação foi obtida**; a regra do projeto (docs/00) proíbe apresentá-los como preços. "
          "Servem para decidir onde está o custo e o que cotar primeiro.\n")
    print("## Peças impressas (massa a partir do CAD)\n")
    print("| Peça | Volume CAD (cm³) | Massa ASA (g) | Custo material (€) |")
    print("|---|---:|---:|---:|")
    pm = 0.0
    pmin = pmax = 0.0
    for n, v in printed_parts():
        if n.startswith("helice"):
            continue  # hélices contadas em P02
        f = 1.0 if n.startswith(P.PRINT["solid"]) else fill   # corpo e tampa inferior estanques: maciços
        g = v * f * rho / 1000 * PRINT_WASTE
        cmin = g / 1000 * ASA_EUR_KG[0] + ENERGY_EUR[0]
        cmax = g / 1000 * ASA_EUR_KG[1] + ENERGY_EUR[1]
        pm += g
        pmin += cmin
        pmax += cmax
        print(f"| {n} | {v:.0f} | {g:.0f} | {cmin:.1f}–{cmax:.1f} |")
    print(f"| **Total impressos** | | **{pm:.0f}** | **{pmin:.0f}–{pmax:.0f}** |\n")
    groups["Impressos (ASA)"] = [pmin, pmax]
    tot[0] += pmin
    tot[1] += pmax
    print("## Componentes comprados e maquinados\n")
    print("| Id | Grupo | Item | Especificação | Qtd | Origem | € unit. [E] | € total [E] | Notas |")
    print("|---|---|---|---|---:|---|---:|---:|---|")
    with open(os.path.join(HERE, "bom_p02_1.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter=";"):
            q = float(r["qtd"])
            a, b = float(r["custo_unit_min_EUR"]), float(r["custo_unit_max_EUR"])
            g = groups.setdefault(r["grupo"], [0.0, 0.0])
            g[0] += a * q
            g[1] += b * q
            tot[0] += a * q
            tot[1] += b * q
            print(f"| {r['id']} | {r['grupo']} | {r['item']} | {r['especificacao']} | {q:.0f} | {r['origem']} | "
                  f"{a:g}–{b:g} | {a * q:.0f}–{b * q:.0f} | {r['notas']} |")
    print("\n## Resumo por grupo\n")
    print("| Grupo | € [E] | % do ponto médio |")
    print("|---|---:|---:|")
    mid = (tot[0] + tot[1]) / 2
    for k, (a, b) in sorted(groups.items(), key=lambda kv: -(kv[1][0] + kv[1][1])):
        print(f"| {k} | {a:.0f}–{b:.0f} | {(a + b) / 2 / mid:.0%} |")
    print(f"| **Total protótipo** | **{tot[0]:.0f}–{tot[1]:.0f}** | 100% |\n")
    print("Leitura: o intervalo é largo sobretudo por três itens — **transdutor acústico**, **sensor de condutividade** e "
          "**propulsores**. Sem o transdutor/modem acústico (P02 a operar só como plataforma de superfície) e com sensores "
          "de gama baixa, o protótipo fica na metade inferior do intervalo. Mão de obra, ensaios e ferramentas não "
          "estão incluídos. Próximo passo: 3 cotações para P01, P03, A01, N03 e S02 (ver docs P02.1 §12).")


if __name__ == "__main__":
    main()
