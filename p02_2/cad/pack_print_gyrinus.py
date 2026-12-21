#!/usr/bin/env python3
"""ORLA P02.2 GYRINUS — pacote de impressão: zip com STL (orientação de impressão), placas 3MF, STEP e LEIA-ME.

Lê as peças já exportadas por gyrinus.py (p02_2/out/impressao) e os resultados da hidrostática
(p02_2/docs/resultados/gyrinus_hidro.md). Saída: p02_2/out/ORLA_P02_2_GYRINUS_impressao_3D.zip
SPDX-License-Identifier: CERN-OHL-W-2.0
"""
import os
import re
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import gyrinus_params as G  # noqa: E402

SRC = os.path.join(ROOT, "out", "impressao")
ZIP = os.path.join(ROOT, "out", "ORLA_P02_2_GYRINUS_impressao_3D.zip")
HYD = os.path.join(ROOT, "docs", "resultados", "gyrinus_hidro.md")
PARTS = os.path.join(ROOT, "docs", "resultados", "gyrinus_pecas.md")

PRINT = {  # peça: (cor CMF, perfil, notas)
    "casco_inferior": ("grafite", "MACIÇO", "de pé, fundo na mesa; sapatas apoiadas nos reforços a 61° (sem suportes)"),
    "casco_superior": ("grafite", "MACIÇO", "de pé, zona de vedação redonda para cima; marcação gravada sai limpa"),
    "carapaca": ("grafite", "estrutural", "de cabeça para baixo (topo na mesa): faceta de 45° e rebaixos solares limpos"),
    "friso_sutura": ("sinal", "MACIÇO", "deitado; colar na ranhura da sutura"),
    "esterno": ("preto", "estrutural", "face de encosto ao fundo na mesa, raiz da quilha para cima"),
    "asa_BB": ("preto", "estrutural", "deitada; geometria do P02.1 (intermutável)"),
    "asa_EB": ("preto", "estrutural", "deitada; geometria do P02.1 (intermutável)"),
    "conduta_BB": ("preto", "estrutural", "eixo vertical; braços do estator verticais"),
    "conduta_EB": ("preto", "estrutural", "eixo vertical; braços do estator verticais"),
    "quilha_segmento_superior": ("preto", "estrutural", "deitado"),
    "quilha_segmento_inferior": ("preto", "estrutural", "deitado"),
    "gaiola_sensores": ("preto", "estrutural", "de pé; montantes hexagonais verticais"),
    "bolbo_vante": ("grafite", "MACIÇO", "de pé sobre a face de corte, ponta para cima (≤ 28° da vertical)"),
    "bolbo_re": ("grafite", "MACIÇO", "de pé sobre a face de corte, ponta para cima"),
    "base_mastro": ("preto", "MACIÇO", "de pé; colar sobre a sutura, na popa da carapaça"),
    "bandeira_laranja": ("sinal", "MACIÇO", "deitada sobre a face plana (manga e placa à face)"),
    "bandeira_branca": ("branco", "MACIÇO", "deitada sobre a face plana; colar à laranja topo a topo"),
}


def readme():
    hyd = open(HYD, encoding="utf-8").read() if os.path.exists(HYD) else ""
    m = re.search(r"\*\*([\d.]+) kg\*\* de granalha", hyd)
    fill = m.group(1) if m else "ver gyrinus_hidro.md"
    m = re.search(r"Deslocamento ([\d.]+) kg", hyd)
    disp = m.group(1) if m else "—"
    sizes = {}
    if os.path.exists(PARTS):
        for line in open(PARTS, encoding="utf-8"):
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            if len(c) == 4 and c[0] in PRINT:
                sizes[c[0]] = (c[2], c[3])
    rows = "\n".join(f"| {n} | {G.CMF[col][3].split(' (')[0]} | {prof} | {sizes.get(n, ('', ''))[0]} | "
                     f"{sizes.get(n, ('', ''))[1]} | {note} |" for n, (col, prof, note) in PRINT.items())
    return f"""# ORLA P02.2 GYRINUS — pacote de impressão 3D

Estudo de conceito: nada foi impresso nem ensaiado ainda. Todas as peças estruturais são impressas; **propulsores e
hélices são comprados** (pedido do projeto), tal como os itens da lista "Não impresso" abaixo.

## Ficheiros
* `stl/` — uma STL por peça, já na orientação de impressão (verificadas como sólidos fechados).
* `3mf/` — 7 placas (mesa ≥ 220 × 220 mm, Z ≥ 170 mm) com as peças dispostas e com cor, para OrcaSlicer/PrusaSlicer
  (slicers de código aberto).
* `step/` — sólidos editáveis (FreeCAD, ou o código build123d em `p02_2/cad/gyrinus.py`).

## Material e perfis [H, a validar com provetes]
* **ASA** (UV e água), bico 0,4 mm, camada 0,2 mm, câmara fechada.
* **MACIÇO** (peças estanques ou de lastro): 8 perímetros, 100 % de enchimento, fluxo +3 %; interior do casco
  revestido a epóxi. São as peças contadas como maciças na hidrostática.
* **estrutural**: 4 perímetros + 40 % giroide (≈ 60 % de material, como no cálculo); o enchimento alaga.
* Cores: grafite (casco, carapaça, bolbo), preto (asas, condutas, quilha, gaiola, esterno), laranja de sinal (friso).

| Peça | Cor | Perfil | Volume (cm³) | Caixa na mesa (mm) | Orientação |
|---|---|---|---:|---|---|
{rows}

## Montagem (ordem)
1. **Casco inferior**: insertos M5 por baixo (3 no fundo, 2 em cada sapata); 4 passa-cascos M10 no fundo.
2. Colar o **casco superior** ao inferior (junta de meia-espessura de 15 mm, epóxi); revestir o interior a epóxi;
   lixar a zona de vedação redonda do topo. **Ensaio de estanquidade (vácuo + 24 h submerso) antes da eletrónica.**
3. **Bolbo**: colar as 2 metades topo a topo; enfiar os 2 tubos CF da espinha nas mangas; encher pela boca com
   granalha de aço + epóxi até **{fill} kg de enchimento** (pesar; acertar com granalha); deixar curar na vertical.
4. **Quilha**: enfiar nos tubos o segmento inferior, a gaiola (com os sensores e o transdutor), o segmento superior;
   encaixar os tubos na raiz do **esterno**; aparafusar o esterno ao fundo (3 × M5).
5. **Asas**: tubo CF na asa; propulsor comprado na conduta; colar a conduta à ponta da asa; lingueta na sapata
   (2 × M5). Cabo do motor pela longarina → canal da sapata → ranhura do esterno → passa-casco.
6. **Carapaça**: 2 laminados solares nos rebaixos (um por élitro), friso laranja colado na sutura, LED estanque no
   olho de proa (selar a epóxi), 2 O-rings no bujão; fechar.
7. Pesar o conjunto (≈ {disp} kg calculados) e verificar a linha de água a 234 mm em água doce/salgada (E-P02-01).

## Não impresso (comprado), e porquê
* **Propulsores e hélices** (2): motor BLDC selado classe Ø28 + hélice 3 pás Ø46 (classe do P02.1; referência
  por escolher) — pedido do projeto.
* **Tubos de carbono Ø8/6** (2 longarinas + 2 da espinha): a ligação da asa chega a centenas de MPa; o ASA na água
  admite ≈ 8 MPa (P02.1 §7).
* **Granalha de aço + epóxi** (enchimento do bolbo): a densidade necessária (≈ 4,9 t/m³) não se imprime.
* **Tubo de carbono Ø6/4 do mastro** e **farol LED estanque** (rev. B, ADR-P02-12).
* Laminados solares (2), eletrónica, bateria, ESC, LED estanque, O-rings, passa-cascos, insertos e parafusos inox A4.
"""


def main():
    if not os.path.isdir(SRC):
        sys.exit("falta p02_2/out/impressao — correr primeiro p02_2/cad/gyrinus.py")
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("LEIA-ME.md", readme())
        for f in sorted(os.listdir(SRC)):
            sub = {".stl": "stl", ".3mf": "3mf", ".step": "step"}.get(os.path.splitext(f)[1])
            if sub:
                z.write(os.path.join(SRC, f), f"{sub}/{f}")
    print(ZIP)


if __name__ == "__main__":
    main()
