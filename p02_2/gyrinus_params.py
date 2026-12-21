"""ORLA P02.2 GYRINUS — redesenho de produto da P02.1 (plataforma de superfície, sem voo).

Fonte única dos parâmetros de FORMA. Tudo o que é FUNÇÃO (posição e imersão dos propulsores, asas, quilha,
equipamento, energia) é herdado sem alteração de p02/p02_params.py: o redesenho muda a forma, as peças e o fabrico,
não o ponto de funcionamento validado no P02.1.

Unidades: mm nos parâmetros de forma (CAD), SI quando vem do P02.1. Eixos como no P02.1: z = 0 na base do corpo,
x para vante, y para bombordo. Etiquetas: [C] cálculo, [D] valor típico por confirmar, [H] hipótese, [E] estimativa.
SPDX-License-Identifier: CERN-OHL-W-2.0
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "p02"))
import p02_params  # noqa: E402

P = p02_params    # reexportado para o CAD e para a hidrostática

COS30 = math.cos(math.radians(30))

# ------------------------------------------------------------------ casco hexagonal (câmara estanque)
HULL = dict(
    apo=80.0,          # apótema exterior: largura entre faces 160 mm = Ø160 do P02.1 → asas e propulsores no mesmo y
    wall=4.0,          # parede maciça (8 perímetros de 0,5 mm), como o ADR-P02-08
    H=300.0,           # altura do casco (= P02.1)
    corner=3.0,        # chanfro das 6 arestas verticais (em planta)
    floor=12.0,        # fundo integrado no segmento inferior (substitui a tampa inferior e os seus 2 O-rings)
    split=150.0,       # 2 segmentos impressos de pé ...
    lap=15.0,          # ... junta de meia-espessura colada a epóxi (como P02.1)
    glue=0.1,
    land=20.0,         # zona de vedação redonda Ø152 no topo (os O-rings da carapaça vedam num furo redondo)
    pen_r=35.0,        # 4 passa-cascos M10 no fundo, a 45°/135°/225°/315° (= tampa inferior do P02.1)
    ins_r=60.0,        # 3 insertos M5 por baixo para a placa do esterno (90°/210°/330°)
)

# ------------------------------------------------------------------ carapaça (élitros): tampa solar facetada
CARAPACE = dict(
    bow=115.0,         # vértice de proa (x): hexágono alongado a vante — direção legível de cima, como o besouro
    stern=101.6,       # vértice de popa (x)
    flank_x=50.8, half_w=88.0,   # vértices laterais (aba de 8 mm sobre as faces do casco)
    corner=3.0,
    t=24.0,            # espessura acima do casco
    top_chamfer=6.0,   # faceta a 45° em todo o perímetro superior
    suture_w=4.0, suture_d=2.0,  # sutura dos élitros: ranhura longitudinal com o friso laranja de sinal
    recess=10.0, recess_d=2.2,   # rebaixo dos 2 laminados solares (um por élitro → 2 strings independentes)
    plug=18.0,         # bujão com 2 O-rings que entra na zona redonda do casco (interface P02.1)
    cavity_top=10.0,   # cavidade interior sobe 10 mm acima do casco (aligeiramento + espaço para eletrónica)
    eye_d=6.0, eye_z=9.0,   # "olho" de proa: furo para LED estanque comprado (luz de sinalização), selado a epóxi
)

# ------------------------------------------------------------------ sapata da asa integrada (coxa) + reforço a 61°
PAD = dict(gusset_y0=78.0, gusset_y_foot=88.0, gusset_y_top=102.0)   # triângulo y–z sob a sapata (sem suportes)

# ------------------------------------------------------------------ conduta hexagonal
DUCT = dict(apo=29.0, corner=1.5, lip=2.5)   # Ø interior 50 (P02.1); exterior hexagonal, entrada chanfrada

# ------------------------------------------------------------------ placa do esterno (sob o fundo, raiz da quilha)
STERNUM = dict(t=10.0, tab_y=92.0)   # abas sob os reforços das asas, onde descem os cabos dos propulsores

# ------------------------------------------------------------------ gaiola de sensores hexagonal (olho inferior)
CAGE = dict(plate=5.0, cell=13.0, post_apo=3.2)

# ------------------------------------------------------------------ bolbo de lastro impresso cheio de granalha
BULB = dict(
    apo=30.0, wall=2.4,       # casca ASA maciça; secção hexagonal 60 mm entre faces
    nose=45.0, tail=60.0, tip_apo=6.0,
    rho_fill=4900.0,          # [H] granalha de aço (empacotamento ≈ 0,6 × 7850) + epóxi nos vazios
    sleeve=20.0,              # profundidade dos tubos da espinha dentro do bolbo
)

# ------------------------------------------------------------------ materiais de impressão
MAT = dict(rho_ASA=1070.0, fill=0.60, solid=1.00, rho_CF=1550.0)

# ------------------------------------------------------------------ cor, material, acabamento (CMF)
CMF = {
    # nome: (RGB 0–1, rugosidade PBR, metalicidade, descrição)
    "grafite": ((0.17, 0.18, 0.19), 0.78, 0.0, "ASA cinzento-escuro mate (casco, carapaça, bolbo)"),
    "preto": ((0.055, 0.058, 0.062), 0.70, 0.0, "ASA preto mate (asas, condutas, quilha, gaiola, esterno)"),
    "sinal": ((1.0, 0.36, 0.0), 0.55, 0.0, "ASA laranja de sinal (friso da sutura, olho de proa) — único acento"),
    "solar": ((0.03, 0.05, 0.10), 0.18, 0.2, "laminado solar (comprado)"),
    "carbono": ((0.06, 0.06, 0.06), 0.35, 0.1, "tubo de carbono (comprado)"),
    "motor": ((0.12, 0.12, 0.13), 0.45, 0.6, "propulsor comprado"),
    "helice": ((0.09, 0.09, 0.10), 0.40, 0.1, "hélice comprada"),
    "sensor": ((0.45, 0.48, 0.52), 0.40, 0.5, "envelope de sensor (comprado)"),
    "amarelo": ((1.0, 0.76, 0.0), 0.60, 0.0, "ASA amarelo de sinalização (casco superior e carapaça, libré Sinal)"),
    "branco": ((0.93, 0.94, 0.93), 0.60, 0.0, "ASA branco (metade inferior da bandeira)"),
    "farol": ((0.95, 0.95, 0.95), 0.35, 0.1, "corpo do farol LED (comprado)"),
    "nevoeiro": ((0.62, 0.64, 0.66), 0.78, 0.0, "ASA cinzento-claro mate (variante Nevoeiro do grafite)"),
}

# ------------------------------------------------------------------ librés (ADR-P02-12): as mesmas peças, cores diferentes
# Cada libré troca a cor de base de algumas peças. "sinal" é a de referência: amarelo e preto de sinalização acima da
# água, para não parecer equipamento militar em águas públicas; as outras ficam como alternativas.
_GRAFITE = ("casco_inferior", "casco_superior", "carapaca", "bolbo_vante", "bolbo_re")
LIBRES = {
    "sinal": {"casco_superior": "amarelo", "carapaca": "amarelo", "friso_sutura": "preto",
              "casco_inferior": "preto", "bolbo_vante": "preto", "bolbo_re": "preto"},
    "grafite": {},
    "nevoeiro": {n: "nevoeiro" for n in _GRAFITE},
}
LIBRE = "sinal"

# ------------------------------------------------------------------ mastro, bandeira e farol (ADR-P02-12)
MAST = dict(
    x=-80.0,            # na popa da carapaça, entre a faceta de 45° e os rebaixos solares (fora dos painéis)
    collar_apo=8.0, collar_h=20.0,   # base hexagonal impressa, colada na carapaça
    socket=16.0,        # o tubo entra 16 mm na carapaça + 20 mm na base
    D=6.0, d=4.0,       # tubo de carbono Ø6/4 comprado
    h=420.0,            # altura do mastro acima da carapaça → farol ≈ 0,5 m acima da água
    bore=6.6,           # folga: a bandeira roda livre no mastro (cata-vento)
    sleeve_apo=5.5,
    flag_w=120.0, flag_h=80.0, flag_t=1.6,   # bandeira rígida impressa: metade de cima laranja, de baixo branca
    beacon_D=28.0, beacon_h=22.0, lens_D=24.0, lens_h=16.0,   # envelope do farol LED estanque comprado [H]
)

# ------------------------------------------------------------------ mapeamento animal → produto (para o documento)
BIOMIMETICS = [
    ("Corpo oval, rígido, liso e escuro, que flutua na película de água",
     "Casco hexagonal rígido + carapaça facetada que fica toda acima da linha de água"),
    ("Élitros: dois escudos simétricos unidos por uma sutura",
     "Carapaça com 2 laminados solares (2 strings independentes) separados por uma sutura com friso de contraste"),
    ("Olhos compostos divididos: metade vê o ar, metade vê a água",
     "Olho de proa (luz de sinalização acima da água) e gaiola hexagonal de sensores (olho inferior, submerso)"),
    ("Patas médias e posteriores curtas e achatadas em remo",
     "Asas curtas com propulsores nas pontas; direção por impulso diferencial"),
    ("Cabeça e proa distinguíveis de cima",
     "Vértice de proa alongado (115 mm vs 102 mm à popa): a orientação lê-se de um drone ou de um barco"),
]
