"""Empacota as peças impressas do P02.1 num zip: STL (orientação de impressão), STEP (editáveis) e LEIA-ME.

Correr depois de orla_p02_1.py e bom_p02_1.py (run_all.sh). Saída: p02/out/ORLA_P02_1_impressao_3D.zip
"""
import os
import re
import struct
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "out")
BOM_MD = os.path.join(os.path.dirname(HERE), "docs", "resultados", "p02_1_bom.md")

# nome: (descrição, material, cor, orientação/nota)
PARTS = {
    "tampa_solar": ("Tampa solar com bujão e 2 ranhuras de O-ring", "ASA", "laranja",
                    "invertida (face das células na mesa)"),
    "bracadeira_BB": ("Meia-braçadeira bombordo com sapata da asa", "ASA", "azul-marinho", "de pé, como no conjunto"),
    "bracadeira_EB": ("Meia-braçadeira estibordo com sapata da asa", "ASA", "azul-marinho", "de pé, como no conjunto"),
    "aranha_inferior": ("Aranha inferior / raiz da quilha", "ASA", "azul-marinho", "deitada"),
    "asa_BB": ("Asa NACA 0015 bombordo (lingueta + furo da longarina)", "ASA", "azul-marinho",
               "deitada: camadas no plano corda-envergadura"),
    "asa_EB": ("Asa NACA 0015 estibordo (lingueta + furo da longarina)", "ASA", "azul-marinho",
               "deitada: camadas no plano corda-envergadura"),
    "conduta_BB": ("Conduta do propulsor bombordo com estator de 3 braços", "ASA", "azul-marinho", "eixo na vertical"),
    "conduta_EB": ("Conduta do propulsor estibordo com estator de 3 braços", "ASA", "azul-marinho", "eixo na vertical"),
    "quilha_segmento_superior": ("Carenagem superior da quilha", "ASA ou PETG (sempre submersa)", "azul-marinho",
                                 "deitada: camadas no plano de flexão"),
    "quilha_segmento_inferior": ("Carenagem inferior da quilha", "ASA ou PETG (sempre submersa)", "azul-marinho",
                                 "deitada: camadas no plano de flexão"),
    "gaiola_sensores": ("Gaiola de sensores aberta", "ASA ou PETG (sempre submersa)", "azul-marinho",
                        "como no conjunto; a placa superior precisa de suportes"),
    "cone_lastro_vante": ("Cone de vante do bolbo de lastro", "ASA ou PETG (sempre submersa)", "laranja",
                          "base na mesa"),
    "cone_lastro_re": ("Cone de ré do bolbo de lastro", "ASA ou PETG (sempre submersa)", "azul-marinho",
                       "base na mesa"),
    "helice_BB": ("Hélice Ø46, 3 pás (só para ensaio; a de operação é comprada)", "PETG ou ASA, 100 %",
                  "laranja", "eixo na vertical; as pás precisam de suportes"),
    "helice_EB": ("Hélice Ø46, 3 pás (só para ensaio; a de operação é comprada)", "PETG ou ASA, 100 %",
                  "laranja", "eixo na vertical; as pás precisam de suportes"),
}


def stl_info(path):
    b = open(path, "rb").read()
    n, = struct.unpack_from("<I", b, 80)
    a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))
    v = a["v"].reshape(-1, 3)
    vv = a["v"].astype(float)
    vol = np.einsum("ij,ij->i", vv[:, 0], np.cross(vv[:, 1], vv[:, 2])).sum() / 6 / 1000
    return np.ptp(v, 0), vol


def bom_mass():
    m = {}
    for line in open(BOM_MD, encoding="utf-8"):
        r = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(r) == 4 and r[0] in PARTS and re.match(r"^\d+$", r[2]):
            m[r[0]] = int(r[2])
    return m


def main():
    mass = bom_mass()
    rows, tot_m = [], 0
    for n, (desc, mat, cor, ori) in PARTS.items():
        size, vol = stl_info(os.path.join(OUT, f"{n}.stl"))
        g = mass.get(n)
        tot_m += g or 0
        rows.append(f"{n + '.stl':30s} {desc}\n{'':30s} material: {mat} · cor: {cor} · orientação: {ori}\n"
                    f"{'':30s} {size[0]:.0f} × {size[1]:.0f} × {size[2]:.0f} mm · volume {vol:.0f} cm³"
                    + (f" · ≈ {g} g" if g else "") + "\n")
    txt = """ORLA P02.1 — Twin Wing Propulsion · peças impressas em 3D
=========================================================

Gerado por p02/cad/pack_print_p02_1.py a partir do modelo paramétrico (p02/cad/orla_p02_1.py).
Protótipo NÃO ensaiado: as peças, a orientação e os parâmetros são de projeto e devem ser validados
(ensaio de carga E-P02-07 e estanquidade E-P02-03).

Conteúdo
  stl/   15 ficheiros, em mm, já na orientação de impressão (base em z = 0, centrados)
  step/  as mesmas peças em STEP, na posição de montagem, para editar ou reexportar

Mesa necessária: ≥ 200 × 200 mm (a maior peça é a braçadeira, 200 × 104 × 50 mm).
Todas as STL foram verificadas: sólidos fechados (cada aresta partilhada por 2 triângulos).

Parâmetros de impressão [hipótese, ajustar no ensaio E-P02-07]
  - ASA para o que apanha sol ou é estrutural (exige impressora fechada, por empeno).
    PETG é aceitável no protótipo para as peças sempre submersas.
  - ≥ 4 perímetros · 40 % de enchimento giroide · camada 0,2 mm.
  - Hélices de ensaio: 100 % de enchimento.
  - Furos da longarina mandrilados a Ø8,3 depois de impressos.
  - Insertos roscados aplicados a quente.
  - Suportes: precisam a placa superior da gaiola e as pás das hélices; nas outras peças confirmar no slicer.

Peças (1 de cada ficheiro; BB = bombordo, EB = estibordo)
---------------------------------------------------------
""" + "\n".join(rows) + f"""
Massa total das 13 peças estruturais ≈ {tot_m} g de ASA (estimativa do BOM, com 40 % de enchimento).

Também precisa (não impresso)
  - Tubo PVC-U Ø160×4, 300 mm (corpo) e tampa inferior em POM maquinada
  - Tubo de carbono Ø8/6, 1 m: 2 longarinas de 65 mm + 2 tubos da espinha de 293 mm
  - Lastro: varão de aço S235 Ø50 × 151 mm com 2 furos cegos Ø8
  - Fixações A4: braçadeiras ↔ aranha 4× M4; aranha ↔ tampa inferior 3× M5 em insertos;
    aperto das braçadeiras 4× M5 passantes; asa ↔ sapata 2× M5 verticais por asa (insertos);
    cones do bolbo 1× M6 axial cada; tubos de carbono colados com epóxi na aranha e no lastro
  - Lista completa e custos estimados: p02/hardware/bom_p02_1.csv
"""
    zp = os.path.join(OUT, "ORLA_P02_1_impressao_3D.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("ORLA_P02_1_impressao_3D/LEIA-ME.txt", txt)
        for n in PARTS:
            z.write(os.path.join(OUT, f"{n}.stl"), f"ORLA_P02_1_impressao_3D/stl/{n}.stl")
            z.write(os.path.join(OUT, f"{n}.step"), f"ORLA_P02_1_impressao_3D/step/{n}.step")
    print(txt)
    print(f"escrito {zp}: {os.path.getsize(zp) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
