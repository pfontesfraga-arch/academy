"""ORLA P02.3 CARAVELA — redesenho de produto da P02.2 GYRINUS (plataforma de superfície, sem voo).

Inspiração: a caravela-portuguesa (Physalia physalis), o organismo que flutua com um balão e uma crista acima da água e
estende os "tentáculos" por baixo, e a caravela, o navio de vela latina a que deve o nome. A forma deixa o hexágono
facetado do GYRINUS (pedido: "o corpo está muito quadrado") e passa a curva: casco em ovo com o bojo de um
flutuador, tampa almofadada com uma crista laranja que sobe até ao mastro e uma bandeira em vela latina.

Fonte única dos parâmetros de FORMA. Tudo o que é FUNÇÃO (posição e imersão dos propulsores, asas, quilha,
equipamento, energia) é herdado sem alteração de p02/p02_params.py, como no P02.2.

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

# ------------------------------------------------------------------ casco em ovo (câmara estanque)
HULL = dict(
    b=80.0,            # meia-largura: 160 mm = Ø160 do P02.1 → asas, propulsores e vedação Ø152 no mesmo sítio
    bow=100.0,         # semieixo de proa: meia-elipse 100 × 80 → proa alongada, legível de cima
    stern=80.0,        # semieixo de popa: meio círculo (o topo contém sempre o círculo Ø152 da vedação)
    s_bot=0.80,        # perfil de flutuador: o casco estreita para baixo (80 % no fundo) ...
    s_wl=1.08,         # ... é mais cheio à linha de água (108 %: área de flutuação → GM) ...
    z_full=240.0,      # ... à cota z_full, e volta a 100 % no topo (vedação Ø152)
    wall=4.0,          # parede maciça (8 perímetros de 0,5 mm), como o ADR-P02-08
    H=300.0,           # altura do casco (= P02.1)
    floor=12.0,        # fundo integrado no segmento inferior (como P02.2)
    split=150.0,       # 2 segmentos impressos de pé ...
    lap=15.0,          # ... junta de meia-espessura colada a epóxi (como P02.1)
    glue=0.1,
    land=20.0,         # zona de vedação redonda Ø152 no topo (os O-rings da tampa vedam num furo redondo)
    pen_r=35.0,        # 4 passa-cascos M10 no fundo, a 45°/135°/225°/315° (= tampa inferior do P02.1)
    ins_r=46.0,        # 3 insertos M5 por baixo para a placa do esterno (90°/210°/330°), dentro do fundo estreito
)


def hull_scale(z):
    """Escala da secção do casco com a altura (perfil de flutuador): s_bot no fundo → s_wl em z_full → 1 no topo.
    Sobe sempre devagar (< 5° com a vertical): imprime de pé sem suportes."""
    h = HULL
    z = min(max(z, 0.0), h["H"])
    if z <= h["z_full"]:
        return h["s_bot"] + (h["s_wl"] - h["s_bot"]) * math.sin(math.pi / 2 * z / h["z_full"])
    u = (z - h["z_full"]) / (h["H"] - h["z_full"])
    return 1.0 + (h["s_wl"] - 1.0) * 0.5 * (1 + math.cos(math.pi * u))

# ------------------------------------------------------------------ tampa (o "balão"): almofadada, 2 laminados solares
CARAPACE = dict(
    lip=8.0,           # aba de 8 mm para fora do casco: a tampa lê-se como o balão, o casco como o corpo
    t=26.0,            # espessura acima do casco
    shoulder=36.0,     # raio do ombro: a borda superior curva de vertical até 45° (imprime de cabeça para baixo
                       # sem suportes, porque nenhuma face fica a menos de 45° da horizontal)
    recess=8.0, recess_d=2.2,   # rebaixo dos 2 laminados solares (um de cada lado da crista → 2 strings)
    plug=18.0,         # bujão com 2 O-rings que entra na zona redonda do casco (interface P02.1)
    cavity_top=10.0,   # cavidade interior sobe 10 mm acima do casco
    eye_d=6.0, eye_z=9.0,   # "olho" de proa: furo para LED estanque comprado (luz de sinalização), selado a epóxi
)

# ------------------------------------------------------------------ crista (a "vela" do balão), leva o mastro
CREST = dict(
    w=6.0,             # espessura (impressa de pé)
    x_front=90.0,      # começa à proa ...
    h_front=2.0,       # ... rasa, e sobe em curva até ao mastro
    h_aft=36.0,        # altura junto ao mastro (acima da tampa)
    wave=1.6,          # ondulação suave da aresta (a crista do balão não é uma linha reta)
    seat=2.0,          # encaixe na ranhura da tampa
    boss_r=9.0,        # cubo redondo que segura o mastro
    boss_h=48.0,
)

# ------------------------------------------------------------------ sapata da asa integrada + reforço a 61° (P02.2)
PAD = dict(gusset_y0=60.0, gusset_y_foot=88.0, gusset_y_top=102.0)   # a raiz nasce no casco estreito do fundo

# ------------------------------------------------------------------ conduta redonda
DUCT = dict(R=29.0, lip=2.5)   # Ø interior 50 (P02.1); exterior Ø58, entrada e saída chanfradas

# ------------------------------------------------------------------ placa do esterno (sob o fundo, raiz da quilha)
STERNUM = dict(t=10.0, tab_y=92.0)

# ------------------------------------------------------------------ gaiola de sensores em favo (os "tentáculos")
CAGE = dict(plate=5.0, cell=13.0, post_apo=3.2)

# ------------------------------------------------------------------ bolbo de lastro impresso: torpedo de revolução
BULB = dict(
    R=32.0, wall=2.4,         # casca ASA maciça; Ø64 (≈ a área da secção hexagonal de 60 mm do P02.2)
    nose=50.0, tail=65.0, tip_R=5.0,   # proa e cauda em ogiva (imprimem de pé, a curva só sobe)
    rho_fill=4900.0,          # [H] granalha de aço (empacotamento ≈ 0,6 × 7850) + epóxi nos vazios
    sleeve=20.0,              # profundidade dos tubos da espinha dentro do bolbo
    x_off=18.0,               # avanço do bolbo (mm): compensa o caimento da proa mais comprida (CB para vante)
)

# ------------------------------------------------------------------ materiais de impressão
MAT = dict(rho_ASA=1070.0, fill=0.60, solid=1.00, rho_CF=1550.0)

# ------------------------------------------------------------------ cor, material, acabamento (CMF)
CMF = {
    # nome: (RGB 0–1 sRGB, rugosidade PBR, metalicidade, descrição)
    "branco": ((0.94, 0.94, 0.92), 0.55, 0.0, "ASA branco (casco superior, tampa, asas, metade da bandeira)"),
    "sinal": ((1.0, 0.36, 0.0), 0.50, 0.0, "ASA laranja de sinal (crista, casco inferior, condutas, metade da bandeira)"),
    "grafite": ((0.17, 0.18, 0.19), 0.70, 0.0, "ASA cinzento-escuro (esterno, quilha, gaiola, bolbo)"),
    "preto": ((0.055, 0.058, 0.062), 0.70, 0.0, "ASA preto mate (libré Sinal)"),
    "amarelo": ((1.0, 0.76, 0.0), 0.60, 0.0, "ASA amarelo de sinalização (libré Sinal)"),
    "solar": ((0.03, 0.05, 0.10), 0.18, 0.2, "laminado solar (comprado)"),
    "carbono": ((0.06, 0.06, 0.06), 0.35, 0.1, "tubo de carbono (comprado)"),
    "motor": ((0.12, 0.12, 0.13), 0.45, 0.6, "propulsor comprado"),
    "helice": ((0.09, 0.09, 0.10), 0.40, 0.1, "hélice comprada"),
    "sensor": ((0.45, 0.48, 0.52), 0.40, 0.5, "envelope de sensor (comprado)"),
    "farol": ((0.95, 0.95, 0.95), 0.35, 0.1, "corpo do farol LED (comprado)"),
}

# ------------------------------------------------------------------ librés: as mesmas peças, cores diferentes
# "caravela" (referência): branco e laranja predominantes — branco à tona, laranja na crista, na bandeira e por baixo
# de água (vê-se se a plataforma for virada ou recolhida). As outras ficam como alternativas.
_SUB = ("esterno", "quilha_segmento_superior", "quilha_segmento_inferior", "gaiola_sensores", "bolbo_vante", "bolbo_re")
LIBRES = {
    "caravela": {},
    "sinal": {"casco_superior": "amarelo", "carapaca": "amarelo", "crista": "preto", "casco_inferior": "preto",
              "asa_BB": "preto", "asa_EB": "preto", "conduta_BB": "preto", "conduta_EB": "preto",
              **{n: "preto" for n in _SUB}},
    "grafite": {"casco_superior": "grafite", "carapaca": "grafite", "casco_inferior": "grafite",
                "asa_BB": "preto", "asa_EB": "preto", "conduta_BB": "preto", "conduta_EB": "preto",
                **{n: "preto" for n in _SUB}},
}
LIBRE = "caravela"

# ------------------------------------------------------------------ mastro, bandeira (vela latina) e farol
MAST = dict(
    x=-48.0,            # à popa da tampa, no fim da crista (fora dos laminados)
    socket=16.0,        # o tubo entra 16 mm na tampa + o cubo da crista
    D=6.0, d=4.0,       # tubo de carbono Ø6/4 comprado
    h=420.0,            # altura do mastro acima da tampa → farol ≈ 0,55 m acima da água
    bore=6.6,           # folga: a bandeira roda livre no mastro (cata-vento)
    sleeve_apo=5.5,
    flag_w=140.0, flag_h=100.0, flag_t=1.6,   # vela latina: triângulo, orla no mastro, ponta à ré
    flag_tip_z=0.2,     # altura da ponta (fração da orla): a "verga" desce do topo do mastro para a ponta
    beacon_D=28.0, beacon_h=22.0, lens_D=24.0, lens_h=16.0,   # envelope do farol LED estanque comprado [H]
)

# ------------------------------------------------------------------ inspiração → produto (para o documento e o pitch)
BIOMIMETICS = [
    ("Caravela-portuguesa: balão cheio de gás que flutua à superfície",
     "Casco em ovo que estreita para baixo e enche à linha de água, com tampa almofadada: um volume estanque liso"),
    ("A crista do balão, que apanha o vento como uma vela",
     "Crista laranja ao longo da tampa, que sobe da proa até ao mastro e separa os 2 laminados solares"),
    ("Tentáculos e pólipos pendurados por baixo, onde a vida acontece",
     "Quilha, gaiola de sensores em favo e bolbo: tudo o que mede e equilibra fica submerso"),
    ("Caravela (navio): vela latina triangular numa verga inclinada",
     "Bandeira em vela latina, laranja e branca, que roda livre no mastro e se alinha com o vento"),
    ("Caravela (navio): casco redondo e proa marcada, feito para sair e voltar",
     "Proa em meia-elipse (100 mm) e popa em meio círculo (80 mm): a direção lê-se de cima"),
]
