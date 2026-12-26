"""ORLA P02.3 CARAVELA — redesenho de produto da P02.2 GYRINUS (plataforma de superfície, sem voo).

Inspiração: a caravela-portuguesa (Physalia physalis), o organismo que flutua com um balão e uma crista acima da água e
estende os "tentáculos" por baixo, e a caravela, o navio de vela latina a que deve o nome. A forma deixa o hexágono
facetado do GYRINUS (pedido: "o corpo está muito quadrado") e passa a curva: casco em ovo com o bojo de um
flutuador, tampa almofadada com uma crista laranja que sobe até ao mastro e uma bandeira em vela latina.

Rev. B (pedido: "o corpo deveria ter uma forma mais caravela", com uma fotografia da Physalia): à volta do topo do
casco passa a haver um BALÃO comprido e baixo, assente na água como o flutuador da caravela-portuguesa, com as pontas
levantadas, e uma crista contínua de ponta a ponta. Da segunda referência enviada (gravura de uma Rhizostoma, a
medusa-barril) vêm as nervuras verticais do casco submerso e a orla ondulada da crista.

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

# ------------------------------------------------------------------ casco exterior (rev. C): o "balão" em linhas tensas
# Rev. C (pedido: "mais tecnológico, linhas tensas e limpas, a Physalia só como referência subtil"). O flutuador à volta
# do casco estanque passa a ser o casco exterior visível: planta em gota tensa (proa afiada com roda a 45°, popa
# truncada num painel plano), um VINCO vivo a 14 mm acima da água, flancos que recolhem por baixo do vinco até à água
# (sombra que faz o corpo parecer leve) e convés abaulado. Da Physalia fica a assimetria proa afiada / popa cheia e a
# barbatana dorsal (a crista, abstraída). Continua em 2 metades leves cortadas em x = 0, coladas à volta do casco.
FLOAT = dict(
    x_bow=228.0, x_stern=-176.0,   # ponta teórica da planta (a proa real é o corte da roda, abaixo) e painel de popa
    stem=((174.0, 212.0), (210.0, 300.0)),   # roda em cinzel: plano lançado da base (x 174) ao convés (x 210), 22° da
                                   # vertical; face plana limpa, imprime sem suportes; metades de ≤ 210 e 176 mm
    x_max=-10.0,                   # boca máxima ligeiramente a ré do meio (gota)
    hw=106.0,                      # meia-boca no vinco: 212 mm
    n_bow=1.5,                     # planta de proa: flancos quase retos a convergir na roda
    tw=56.0,                       # meia-largura do painel de popa
    z_base=212.0,                  # base 22 mm abaixo da linha de água (flutuação junto à água: GM)
    z_chine=248.0,                 # vinco 14 mm acima da linha de água, horizontal de ponta a ponta
    tuck=13.0,                     # os flancos recolhem 13 mm por baixo do vinco (até à base)
    tumble=6.0,                    # e 6 mm por cima do vinco, até à borda do convés
    z_edge=304.0, deck=316.0,      # borda do convés e cume (convés abaulado 12 mm)
    x_wedge=100.0, deck_bow=284.0, edge_bow=276.0,   # à proa o convés desce em cunha até à roda
    tip=12.0,                      # meia-largura da roda: a proa acaba numa face plana estreita (como o painel de popa)
    glue=0.2, well=0.5,            # folga de colagem ao casco; folga do poço da tampa
    skin=1.6, infill=0.10,         # [H] pele 4 × 0,4 mm + giroide 10 %: massa = ρ (A·pele + 10 % do resto)
)


def float_hw(x):
    """Meia-largura no vinco (planta) na estação x (mm)."""
    f = FLOAT
    if x >= f["x_max"]:
        u = min(1.0, (x - f["x_max"]) / (f["x_bow"] - f["x_max"]))
        return f["tip"] + (f["hw"] - f["tip"]) * (1.0 - u ** f["n_bow"])
    u = min(1.0, (f["x_max"] - x) / (f["x_max"] - f["x_stern"]))
    return f["tw"] + (f["hw"] - f["tw"]) * max(0.0, 1.0 - u ** 2.4) ** 0.5


def float_zu(x):
    """Cota da base (plana; a roda corta-a à proa)."""
    return FLOAT["z_base"]


def stem_x(z):
    """x da roda (plano de corte da proa) à cota z."""
    (x0, z0), (x1, z1) = FLOAT["stem"]
    return x0 + (z - z0) * (x1 - x0) / (z1 - z0)


def float_zc(x):
    return FLOAT["z_chine"]


def _wedge(x, z_mid, z_bow):
    f = FLOAT
    if x <= f["x_wedge"]:
        return z_mid
    u = (x - f["x_wedge"]) / (f["x_bow"] - f["x_wedge"])
    return z_mid + (z_bow - z_mid) * u * u * (1.6 - 0.6 * u)      # entra tangente ao convés, acaba reta na roda


def float_ze(x):
    """Cota da borda do convés (acima do vinco)."""
    return _wedge(x, FLOAT["z_edge"], FLOAT["edge_bow"])


def float_zt(x):
    """Cota do cume do convés (linha central)."""
    return _wedge(x, FLOAT["deck"], FLOAT["deck_bow"])


# ------------------------------------------------------------------ nervuras do casco submerso (da Rhizostoma, rev. B)
RIBS = dict(n=0, a0=22.5, w=8.0, h=3.0, z=((8.0, 40.0), (172.0, 204.0)))   # 8 nervuras de 8 × 3 mm, a afinar nas
# pontas (sobem a partir do fundo e morrem antes da base do balão); fora das asas (90°/270°), da proa e da popa.
# Rigidificam a parede curva e protegem-na de raspões; imprimem-se de pé com o casco.

# ------------------------------------------------------------------ tampa (o "balão"): almofadada, 2 laminados solares
CARAPACE = dict(
    lip=8.0,           # aba de 8 mm para fora do casco: a tampa lê-se como o balão, o casco como o corpo
    t=22.0,            # espessura acima do casco (rev. C: tampa-painel 6–13 mm acima do convés)
    shoulder=10.0,     # raio do ombro (rev. C: aresta tensa; era 36): a borda superior curva de vertical até 45° (imprime de cabeça para baixo
                       # sem suportes, porque nenhuma face fica a menos de 45° da horizontal)
    recess=8.0, recess_d=2.2,   # rebaixo dos 2 laminados solares (um de cada lado da crista → 2 strings)
    plug=18.0,         # bujão com 2 O-rings que entra na zona redonda do casco (interface P02.1)
    cavity_top=10.0,   # cavidade interior sobe 10 mm acima do casco
    x_ends=(-94.0, 116.0),   # rev. C: tampa-painel em gota (segue a planta do casco exterior, 18 mm para dentro,
    inset=17.0, sq=6.0,      # pontas em superelipse de grau 6); cobre o topo do casco + ≥ 6 mm em todo o contorno
    eye_d=6.0, eye_z=9.0,   # "olho" de proa: furo para LED estanque comprado (luz de sinalização), selado a epóxi
)

# ------------------------------------------------------------------ barbatana dorsal e espinha (rev. C)
# A crista da Physalia abstraída: uma espinha baixa (5 mm) na linha central da tampa, entre os 2 laminados, que nasce
# na proa do convés e sobe atrás dos laminados numa barbatana varrida para ré. A barbatana sai com a tampa (a parte de
# ré fica em balanço por cima do convés), leva por dentro o tubo de carbono Ø6 que segura o farol na ponta e passa o
# cabo. É a marca de dia (laranja, 2 faces) e a única peça alta: substitui o mastro de 420 mm e a bandeira.
CREST = dict(
    w=10.0,            # espessura da barbatana e da espinha (imprime deitada; aloja o tubo Ø6 com paredes de 1,7 mm)
    spine_h=5.0,       # altura da espinha acima da tampa
    le_root=-20.0,     # bordo de ataque na raiz (os laminados começam 6 mm à frente)
    le_tip=(-102.0, 440.0),   # ponta do bordo de ataque (x, z): 118 mm acima da tampa
    te_tip=(-138.0, 437.0),   # ponta do bordo de fuga
    te_root=(-124.0, 350.0),  # o bordo de fuga desce até aqui; daí o rebordo inferior sobe à ré (balanço sobre o convés)
    seat=2.0,          # encaixe na ranhura da tampa
    strake_h=5.0, strake_end=180.0,   # espinha de proa colada no convés do casco exterior, morre na roda
)


def crest_z(x):
    """Cota absoluta da aresta superior da espinha/barbatana em x (mm)."""
    c, ztop = CREST, HULL["H"] + CARAPACE["t"]
    z0 = ztop + c["spine_h"]
    if x >= c["le_root"]:
        xh = CARAPACE["x_ends"][1]
        if x > xh:                                     # espinha de proa, sobre o convés do casco exterior
            u = (x - xh) / (c["strake_end"] - xh)
            return float_zt(x) + c["strake_h"] * max(0.0, 1.0 - u * u)
        return z0
    (xl, zl), (xt, zt) = c["le_tip"], c["te_tip"]
    if x >= xl:                                        # bordo de ataque reto, varrido para ré
        return z0 + (zl - z0) * (c["le_root"] - x) / (c["le_root"] - xl)
    return zl + (zt - zl) * (xl - x) / (xl - xt)       # topo da ponta, ligeiramente descendente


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
    x_off=22.0,               # avanço do bolbo (mm): anula o caimento (rev. A: 18; rev. B com o balão: 22)
)

# ------------------------------------------------------------------ materiais de impressão
MAT = dict(rho_ASA=1070.0, fill=0.60, solid=1.00, rho_CF=1550.0)

# ------------------------------------------------------------------ cor, material, acabamento (CMF)
CMF = {
    # nome: (RGB 0–1 sRGB, rugosidade PBR, metalicidade, descrição)
    "branco": ((0.94, 0.94, 0.92), 0.55, 0.0, "ASA branco (balão, tampa, asas, metade da bandeira)"),
    "sinal": ((1.0, 0.36, 0.0), 0.50, 0.0, "ASA laranja de sinal (crista, casco submerso, condutas, metade da bandeira)"),
    "grafite": ((0.17, 0.18, 0.19), 0.70, 0.0, "ASA cinzento-escuro (esterno, quilha, gaiola, bolbo)"),
    "preto": ((0.055, 0.058, 0.062), 0.70, 0.0, "ASA preto mate (libré Sinal)"),
    "amarelo": ((1.0, 0.76, 0.0), 0.60, 0.0, "ASA amarelo de sinalização (libré Sinal)"),
    "azul": ((0.24, 0.40, 0.86), 0.45, 0.0, "ASA azul (libré Physalia)"),
    "magenta": ((0.82, 0.30, 0.62), 0.45, 0.0, "ASA magenta (crista da libré Physalia)"),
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
# "physalia" (rev. B): as cores da fotografia de referência — balão azul, crista magenta.
_SUB = ("esterno", "quilha_segmento_superior", "quilha_segmento_inferior", "gaiola_sensores", "bolbo_vante", "bolbo_re")
_CRESTS = ("crista", "crista_proa")
_FLOATS = ("balao_proa", "balao_popa", "carapaca")
_BELOW = ("casco_superior", "casco_inferior", "conduta_BB", "conduta_EB")
LIBRES = {
    "caravela": {},
    "sinal": {**{n: "amarelo" for n in _FLOATS}, **{n: "preto" for n in _CRESTS + _BELOW + _SUB},
              "asa_BB": "preto", "asa_EB": "preto"},
    "grafite": {**{n: "grafite" for n in _FLOATS + _BELOW}, **{n: "preto" for n in _SUB},
                "asa_BB": "preto", "asa_EB": "preto"},
    "physalia": {**{n: "azul" for n in _FLOATS + _BELOW}, **{n: "magenta" for n in _CRESTS},
                 "asa_BB": "azul", "asa_EB": "azul"},
}
LIBRE = "caravela"

# ------------------------------------------------------------------ espinha de carbono e farol (rev. C: sem mastro alto)
MAST = dict(
    base=(-60.0, 306.0),   # pé do tubo, encaixado 16 mm na tampa (x, z)
    top=(-120.0, 437.0),   # topo do tubo, sob o farol na ponta da barbatana
    D=6.0, d=4.0,          # tubo de carbono Ø6/4 comprado, por dentro da barbatana (estrutura + cabo do farol)
    beacon_D=28.0, beacon_h=22.0, lens_D=24.0, lens_h=16.0,   # envelope do farol LED estanque comprado [H]
)


# ------------------------------------------------------------------ inspiração → produto (para o documento e o pitch)
BIOMIMETICS = [
    ("Caravela-portuguesa: balão de gás deitado na água, uma ponta afilada e baixa, a outra romba e alta",
     "Balão branco de 410 × 216 mm assente na água (24 mm submersos), proa afilada a descer, popa romba e alta"),
    ("A crista do balão, que apanha o vento como uma vela, com a orla franzida",
     "Crista laranja de ponta a ponta, alta à popa e no mastro, baixa sobre os 2 laminados, orla ondulada"),
    ("Tentáculos e pólipos pendurados por baixo, onde a vida acontece",
     "Quilha, gaiola de sensores em favo e bolbo: tudo o que mede e equilibra fica submerso"),
    ("Caravela (navio): vela latina triangular numa verga inclinada",
     "Bandeira em vela latina, laranja e branca, que roda livre no mastro e se alinha com o vento"),
    ("Rhizostoma (medusa-barril): braços orais canelados sob a umbrela",
     "8 nervuras verticais no casco submerso: rigidificam a parede curva e protegem-na de raspões"),
]
