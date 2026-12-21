"""Empacota as peças impressas do P02.1 num zip: STL (orientação de impressão), STEP (editáveis) e LEIA-ME.

Correr depois de orla_p02_1.py e bom_p02_1.py (run_all.sh). Saída: p02/out/ORLA_P02_1_impressao_3D.zip
"""
import math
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
    "corpo_segmento_inferior": ("Corpo estanque, segmento inferior (macho da junta por dentro)", "ASA MACIÇO",
                                "branco", "de pé, junta para cima"),
    "corpo_segmento_superior": ("Corpo estanque, segmento superior (fêmea da junta por fora), com a marcação em relevo",
                                "ASA MACIÇO", "branco (pintar o relevo da marcação)", "de pé, junta para baixo"),
    "tampa_inferior": ("Tampa inferior: bujão com 2 ranhuras de O-ring, 4 furos de passa-cascos M10, 3 insertos M5",
                       "ASA MACIÇO", "branco ou azul-marinho", "face exterior na mesa (assento liso dos conectores)"),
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
# alternativa ao par de segmentos, para impressoras com Z ≥ 300 mm (não conta para a massa total)
ALT = {"corpo_tubo_inteiro": ("ALTERNATIVA aos 2 segmentos: tubo do corpo numa só peça, com a marcação",
                              "ASA MACIÇO", "branco", "de pé; precisa de Z ≥ 300 mm")}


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


def ballast_len():
    txt = open(os.path.join(os.path.dirname(HERE), "docs", "resultados", "p02_1_naval.md"), encoding="utf-8").read()
    return float(re.search(r"varão Ø50 × (\d+) mm", txt).group(1))


def main():
    mass = bom_mass()
    lb = ballast_len()
    rows, tot_m = [], 0
    for n, (desc, mat, cor, ori) in {**PARTS, **ALT}.items():
        size, vol = stl_info(os.path.join(OUT, f"{n}.stl"))
        g = mass.get(n)
        tot_m += (g or 0) if n in PARTS else 0
        rows.append(f"{n + '.stl':30s} {desc}\n{'':30s} material: {mat} · cor: {cor} · orientação: {ori}\n"
                    f"{'':30s} {size[0]:.0f} × {size[1]:.0f} × {size[2]:.0f} mm · volume {vol:.0f} cm³"
                    + (f" · ≈ {g} g" if g else "") + "\n")
    txt = """ORLA P02.1 — Twin Wing Propulsion · peças impressas em 3D
=========================================================

Gerado por p02/cad/pack_print_p02_1.py a partir do modelo paramétrico (p02/cad/orla_p02_1.py).
Protótipo NÃO ensaiado: as peças, a orientação e os parâmetros são de projeto e devem ser validados
(ensaio de carga E-P02-07 e estanquidade E-P02-03).

Conteúdo
  stl/   19 ficheiros, em mm, já na orientação de impressão (base em z = 0, centrados):
         18 peças + o tubo inteiro como alternativa aos 2 segmentos
  step/  as mesmas peças em STEP, na posição de montagem, para editar ou reexportar

Impressora: mesa ≥ 200 × 200 mm (braçadeira 200 × 104 mm) e altura ≥ 165 mm (segmento inferior do corpo).
Tudo o que é estrutura é impresso, incluindo o corpo estanque e as duas tampas (ver "Não impresso" no fim).
Todas as STL foram verificadas: sólidos fechados (cada aresta partilhada por 2 triângulos).

Parâmetros de impressão [hipótese, ajustar no ensaio E-P02-07]
  - ASA para o que apanha sol ou é estrutural (exige impressora fechada, por empeno).
    PETG é aceitável no protótipo para as peças sempre submersas.
  - Peças normais: ≥ 4 perímetros · 40 % de enchimento giroide · camada 0,2 mm.
  - Peças estanques (ASA MACIÇO: 2 segmentos do corpo e tampa inferior): parede toda em perímetros
    (8 × 0,5 mm = 4 mm, sem enchimento), 100 % nas faces, camada 0,2 mm, fluxo +3 a +5 %, sem ventilador
    ou mínimo, impressora fechada. A estanquidade é o que decide estas peças, não a resistência.
  - Hélices de ensaio: 100 % de enchimento.
  - Furos da longarina mandrilados a Ø8,3 depois de impressos.
  - Insertos roscados aplicados a quente.
  - Suportes: precisam a placa superior da gaiola e as pás das hélices; nas outras peças confirmar no slicer.

Montagem do corpo estanque
  1. Lixar levemente o macho e a fêmea da junta (15 mm, folga 0,1 mm por face); colar com epóxi de laminação
     e deixar curar com o tubo na vertical.
  2. Revestir o interior do tubo e da tampa inferior com uma demão fina de epóxi (fecha a porosidade da impressão).
  3. Lixar as duas zonas de O-ring no interior do tubo (topo, 18 mm; base, 15 mm) e as ranhuras das tampas.
  4. Furar os 4 passa-cascos a Ø10 na tampa inferior (impressos ligeiramente abaixo) e verificar o assento liso.
  5. Ensaio E-P02-03: vácuo no interior + 24 h submerso, sem entrada de água, ANTES de pôr a eletrónica.
  O corpo impresso só serve para a plataforma de superfície P02 (base a ≈ 0,23 m de profundidade);
  nunca para uma garrafa a 50 m.

Peças (1 de cada ficheiro; BB = bombordo, EB = estibordo)
---------------------------------------------------------
""" + "\n".join(rows) + f"""
Massa total das 16 peças estruturais ≈ {tot_m} g de ASA (estimativa do BOM: maciças a 100 %, as outras a 40 %
de enchimento; inclui 15 % de desperdício). Reserve ≈ {math.ceil(tot_m / 500) / 2:.1f} kg de filamento ASA.

Não impresso (e porquê)
  - Lastro: varão de aço S235 Ø50 × {lb:.0f} mm com 2 furos cegos Ø8 — tem de ser denso (aço 7,85 g/cm³; ASA 1,07):
    impresso precisaria de um volume 7× maior
  - Tubo de carbono Ø8/6, 1 m: 2 longarinas de 65 mm + 2 tubos da espinha de 293 mm — levam 209 MPa na ligação
    da asa; o limite de projeto do ASA impresso na água é 8 MPa
  - O-rings, parafusos e insertos A4, conectores IP68, motores, ESC, eletrónica, bateria, células solares, sensores
  - Fixações A4: braçadeiras ↔ aranha 4× M4; aranha ↔ tampa inferior 3× M5 em insertos;
    aperto das braçadeiras 4× M5 passantes; asa ↔ sapata 2× M5 verticais por asa (insertos);
    cones do bolbo 1× M6 axial cada; tubos de carbono colados com epóxi na aranha e no lastro
  - Lista completa e custos estimados: p02/hardware/bom_p02_1.csv
"""
    zp = os.path.join(OUT, "ORLA_P02_1_impressao_3D.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("ORLA_P02_1_impressao_3D/LEIA-ME.txt", txt)
        for n in {**PARTS, **ALT}:
            z.write(os.path.join(OUT, f"{n}.stl"), f"ORLA_P02_1_impressao_3D/stl/{n}.stl")
            z.write(os.path.join(OUT, f"{n}.step"), f"ORLA_P02_1_impressao_3D/step/{n}.step")
    print(txt)
    print(f"escrito {zp}: {os.path.getsize(zp) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
