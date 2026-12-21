"""Exporta os dados do pitch interativo (p02/pitch/data.json) a partir dos cálculos e resultados do projeto.

Nada é escrito à mão: curvas de energia vêm de p02_naval, tabelas de GZ e da simulação de 24 h dos
relatórios em p02/docs/resultados, custos do BOM (p02/hardware/bom_p02_1.csv). Correr depois de run_all.sh.
"""
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P02 = os.path.dirname(HERE)
sys.path.insert(0, P02)

import p02_naval as N  # noqa: E402
import p02_params as P  # noqa: E402


def md_table(path, header_start):
    """Linhas de dados da tabela Markdown cujo cabeçalho começa por header_start."""
    rows, on = [], False
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.startswith("| " + header_start):
                on = True
                continue
            if on:
                if not line.startswith("|"):
                    break
                if set(line) <= set("|-: "):
                    continue
                rows.append([c.strip() for c in line.strip("|").split("|")])
    return rows


def num(s):
    return float(re.sub(r"[^0-9.+-]", "", s.replace("−", "-")))


def main():
    d = N.design()
    z_wl = d["z_wl"]
    en = P.ENERGY
    res = os.path.join(P02, "docs", "resultados")

    v = [round(0.10 + 0.01 * i, 2) for i in range(71)]
    data = {
        "fonte": "gerado por p02/pitch/export_pitch_data.py a partir de p02_naval, p02_params, resultados e BOM",
        "massa_kg": round(d["m"], 2),
        "lastro_kg": round(d["mb"], 2),
        "energia": {
            "v_ms": v,
            "p_transito_W": [round(N.p_transit(x, z_wl), 3) for x in v],
            "hotel_W": en["hotel_W"],
            "bateria_util_Wh": round(en["batt_Wh"] * en["batt_usable"], 1),
            "solar_eff_area": en["solar_eff_area"],
            "solar_derate": en["solar_derate"],
            "ghi_kWh_m2_dia": en["ghi"],
            "tampa_D_mm": round(P.BODY["cap_top_D"] * 1e3),
        },
        "gz": [{"ang": num(r[0]), "gz_t_mm": num(r[1]), "gz_l_mm": num(r[2])}
               for r in md_table(os.path.join(res, "p02_1_naval.md"), "Ângulo (°)")],
        "simulacao_24h": [{"cenario": r[0], "motores": num(r[1]) / 100, "propulsao_Wh": num(r[2]),
                           "total_Wh": num(r[3]), "afast_m": num(r[4]),
                           "janelas": r[5]} for r in md_table(os.path.join(res, "p02_1_station_keeping.md"), "Cenário")],
    }
    with open(os.path.join(P02, "hardware", "bom_p02_1.csv"), encoding="utf-8") as f:
        bom = [dict(id=r["id"], grupo=r["grupo"], item=r["item"], qtd=int(r["qtd"]),
                    min=float(r["custo_unit_min_EUR"]) * int(r["qtd"]),
                    max=float(r["custo_unit_max_EUR"]) * int(r["qtd"]), notas=r["notas"])
               for r in csv.DictReader(f, delimiter=";")]
    imp = md_table(os.path.join(res, "p02_1_bom.md"), "Peça")
    tot = [r for r in imp if "Total" in r[0]][0][3].strip("*").replace("–", "-").split("-")
    bom.append(dict(id="IMP", grupo="Impressos", item="Peças impressas em ASA (16, incluindo o corpo estanque e as tampas)", qtd=1,
                    min=float(tot[0]), max=float(tot[1]), notas="massa a partir do CAD"))
    data["bom"] = bom
    out = os.path.join(HERE, "data.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"escrito {out}: {len(bom)} linhas BOM, {len(data['gz'])} pontos GZ, {len(data['simulacao_24h'])} cenários")
    glb_to_json(os.path.join(P02, "out", "ORLA_P02_1_conjunto.glb"), os.path.join(HERE, "modelo_p02_1.json"))


def glb_to_json(src, dst):
    """GLB → JSON {gltf, bin(base64)}: o servidor de artefactos não serve .glb; a página volta a montar o GLB."""
    import base64
    import struct
    with open(src, "rb") as f:
        b = f.read()
    assert b[:4] == b"glTF"
    jl, = struct.unpack_from("<I", b, 12)
    gltf = json.loads(b[20:20 + jl])
    bl, = struct.unpack_from("<I", b, 20 + jl)
    binary = b[28 + jl:28 + jl + bl]
    with open(dst, "w") as f:
        json.dump({"gltf": gltf, "bin": base64.b64encode(binary).decode()}, f, separators=(",", ":"))
    print(f"escrito {dst}: {os.path.getsize(dst) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
