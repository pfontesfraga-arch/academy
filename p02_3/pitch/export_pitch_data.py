"""Exporta os dados do pitch interativo do P02.3 CARAVELA (p02_3/pitch/data.json) a partir dos resultados do projeto.

Nada é escrito à mão: massas, GZ, comparação e facetas vêm de p02_3/docs/resultados/caravela_hidro.md; peças de
caravela_pecas.md; cores e o mapa animal → produto de caravela_params; materiais por peça de render/cmf.json; o
afastamento da vista explodida de cad/caravela.py (EXPLODE); riscos e ensaios do documento de design; o custo do
BOM do P02.1 (o documento de design §12 não o recalcula). Correr depois de p02_3/run_all.sh.
"""
import ast
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P022 = os.path.dirname(HERE)            # pasta do projeto (p02_3); o nome vem do exportador do P02.2
ROOT = os.path.dirname(P022)
sys.path.insert(0, P022)
sys.path.insert(0, os.path.join(ROOT, "p02", "pitch"))

import caravela_params as G  # noqa: E402
from export_pitch_data import glb_to_json, md_table, num  # noqa: E402  (mesmo formato do pitch do P02.1)
import p02_params as P  # noqa: E402  (p02/ já está no caminho, pelo módulo acima)

RES = os.path.join(P022, "docs", "resultados")
DOC = os.path.join(P022, "docs", "P02.3-caravela-design.md")

# Que peças do modelo mostram cada traço da inspiração (liga a tabela BIOMIMETICS ao modelo 3D)
TRACO_PECAS = [
    ["balao_proa", "balao_popa", "carapaca"],
    ["crista", "crista_proa", "crista_popa"],
    ["quilha_segmento_superior", "gaiola_sensores", "quilha_segmento_inferior", "bolbo_vante", "bolbo_re"],
    ["bandeira_laranja", "bandeira_branca", "mastro_CF"],
    ["casco_inferior", "casco_superior"],
]
TRACO_TITULO = ["Balão", "Crista", "Tentáculos", "Vela latina", "Nervuras"]


def section_table(path, heading):
    """Linhas da primeira tabela Markdown a seguir ao título que começa por heading."""
    rows, on, head = [], False, None
    with open(path, encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if s.startswith(heading):
                on = True
                continue
            if not on:
                continue
            if s.startswith("|"):
                cells = [c.strip() for c in s.strip("|").split("|")]
                if head is None:
                    head = cells
                elif not set(s) <= set("|-: "):
                    rows.append(cells)
            elif head is not None:
                break
    return head, rows


def explode_offsets():
    """Lê o dicionário EXPLODE de cad/caravela.py sem importar o build123d."""
    src = open(os.path.join(P022, "cad", "caravela.py"), encoding="utf-8").read()
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "EXPLODE":
            return ast.literal_eval(node.value)
    raise KeyError("EXPLODE")


def clean(s):
    return s.replace("**", "").strip()


def main():
    hidro = os.path.join(RES, "caravela_hidro.md")
    massas = [dict(peca=clean(r[0]), kg=num(r[1]), z_mm=num(r[2]), origem=r[3])
              for r in md_table(hidro, "Peça | Massa")]
    total = [m for m in massas if m["peca"] == "Total"][0]
    massas = [m for m in massas if m["peca"] != "Total"]
    txt = open(hidro, encoding="utf-8").read()
    gm = float(re.search(r"GM ≈ (\d+) mm", txt).group(1))
    lastro = float(re.search(r"\*\*([\d.]+) kg\*\* de granalha", txt).group(1))
    zwl = float(re.search(r"z = \*\*(\d+) mm\*\*", txt).group(1))
    cb = float(re.search(r"CB z = (-?\d+) mm", txt).group(1))

    pecas_md = os.path.join(RES, "caravela_pecas.md")
    kg = {m["peca"]: m["kg"] for m in massas}
    # a hidrostática conta a casca do bolbo inteira; as 2 metades impressas repartem-na pelo volume do CAD
    vol = {r[0]: num(r[2]) for r in md_table(pecas_md, "Peça | Fabrico")}
    vb = vol["bolbo_vante"] + vol["bolbo_re"]
    for h in ("bolbo_vante", "bolbo_re"):
        kg[h] = round(kg["bolbo_lastro"] * vol[h] / vb, 3)
    pecas = [dict(peca=r[0], fabrico=r[1], vol_cm3=num(r[2]), caixa=r[3].replace(" ", ""),
                  kg=kg.get(r[0])) for r in md_table(pecas_md, "Peça | Fabrico")]
    bbox = re.search(r"Caixa envolvente do conjunto: ([\d ×]+) mm", open(pecas_md, encoding="utf-8").read()).group(1)

    _, riscos = section_table(DOC, "## 10.")
    _, ensaios = section_table(DOC, "## 11.")
    _, comp = section_table(hidro, "## 4.")
    _, parede = section_table(hidro, "## 5.")

    with open(os.path.join(ROOT, "p02", "hardware", "bom_p02_1.csv"), encoding="utf-8") as f:
        bom = list(csv.DictReader(f, delimiter=";"))
    p021_bom = os.path.join(ROOT, "p02", "docs", "resultados", "p02_1_bom.md")
    imp = [r for r in md_table(p021_bom, "Peça") if "Total" in r[0]][0][3].strip("*").replace("–", "-").split("-")
    cmin = sum(float(r["custo_unit_min_EUR"]) * int(r["qtd"]) for r in bom) + float(imp[0])
    cmax = sum(float(r["custo_unit_max_EUR"]) * int(r["qtd"]) for r in bom) + float(imp[1])

    cmf = json.load(open(os.path.join(P022, "render", "cmf.json"), encoding="utf-8"))["parts"]
    data = {
        "fonte": "gerado por p02_3/pitch/export_pitch_data.py a partir de resultados/caravela_*.md, caravela_params, "
                 "render/cmf.json, cad/caravela.py (EXPLODE), documento de design e BOM do P02.1",
        "ponto": dict(z_wl_mm=zwl, massa_kg=total["kg"], cg_mm=total["z_mm"], cb_mm=cb, gm_mm=gm,
                      lastro_kg=lastro, caixa_mm=bbox),
        "massas": massas,
        "gz": [dict(ang=num(r[0]), t22=num(r[1]), t21=num(r[2]), l22=num(r[3]), l21=num(r[4]))
               for r in md_table(hidro, "Ângulo (°)")],
        "comparacao": [dict(grandeza=r[0], p021=r[1], p022=r[2], dif=r[3]) for r in comp],
        "parede": [dict(caso=r[0], kPa=num(r[1]), MPa=num(r[2]), SF=num(r[3])) for r in parede],
        "pecas": pecas,
        "cmf": {k: dict(rgb=v[0], rough=v[1], metal=v[2], desc=v[3]) for k, v in G.CMF.items()},
        "libre": G.LIBRE, "libres": G.LIBRES,
        "material_peca": cmf,
        "mastro_mm": dict(acima_agua=round(G.HULL["H"] + G.CARAPACE["t"] + G.MAST["h"] + G.MAST["beacon_h"]
                                           + G.MAST["lens_h"] - zwl), bandeira=[G.MAST["flag_w"], G.MAST["flag_h"]]),
        "biomimetica": [dict(titulo=t, animal=a, produto=p, pecas=pc)
                        for t, (a, p), pc in zip(TRACO_TITULO, G.BIOMIMETICS, TRACO_PECAS)],
        "explodida_mm": {k: list(v) for k, v in explode_offsets().items()},
        "riscos": [dict(id=r[0], risco=r[1], mitigacao=r[2]) for r in riscos],
        "ensaios": [dict(id=r[0], ensaio=r[1], criterio=r[2]) for r in ensaios],
        "casco_mm": dict(comprimento=G.HULL["bow"] + G.HULL["stern"], largura=2 * G.HULL["b"], altura=G.HULL["H"],
                         largura_agua=round(2 * G.HULL["b"] * G.hull_scale(zwl)),
                         largura_fundo=round(2 * G.HULL["b"] * G.HULL["s_bot"])),
        "balao_mm": dict(comprimento=round(G.FLOAT["x_bow"] - G.FLOAT["x_stern"]), largura=round(2 * G.FLOAT["hw"]),
                         submerso=round(zwl - G.FLOAT["z_base"]), acima_agua=round(G.FLOAT["deck"] - zwl)),
        "laminado_cm2": float(re.search(r"Laminados solares: (\d+) cm²", open(pecas_md, encoding="utf-8").read()).group(1)),
        "energia": dict(bateria_util_Wh=round(P.ENERGY["batt_Wh"] * P.ENERGY["batt_usable"], 1),
                        hotel_W=P.ENERGY["hotel_W"], nota="P02.1 (mesma eletrónica e bateria)"),
        "propulsor": dict(helice_mm=round(P.THR["prop_D"] * 1e3), T_max_N=P.THR["T_max"],
                          P_max_W=P.THR["P_max"], nota="classe do P02.1 [H]; modelo por escolher"),
        "custo_EUR": dict(min=round(cmin), max=round(cmax), nota="BOM do P02.1 [E]; o P02.3 não recalculou a BOM"),
    }
    out = os.path.join(HERE, "data.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"escrito {out}: {len(massas)} massas, {len(data['gz'])} pontos GZ, {len(pecas)} peças, "
          f"{len(riscos)} riscos, {len(ensaios)} ensaios, custo {cmin:.0f}–{cmax:.0f} €")
    glb_to_json(os.path.join(P022, "out", "CARAVELA_conjunto.glb"), os.path.join(HERE, "modelo_caravela.json"))


if __name__ == "__main__":
    main()
