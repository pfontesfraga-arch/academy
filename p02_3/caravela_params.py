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

# ------------------------------------------------------------------ balão (rev. B): flutuador comprido à volta do topo
# Planta em fuso assimétrico (proa afiada, popa romba), secção em "pão" (base plana, flancos com recolhimento, ombros
# redondos, convés plano à cota do topo do casco onde assenta a aba da tampa), pontas levantadas como na Physalia.
# A tampa fica embutida num poço do balão (sai ≈ 16 mm). Duas metades (proa e popa) cortadas em x = 0, onde o casco é
# mais largo: cada uma desliza ao longo de x até abraçar o casco e cola-se a ele e à outra metade. Imprime-se de pé sobre a base plana, sem suportes [H: a ponta levantada
# começa rasa — pequena saliência nas primeiras camadas]. Peça leve: pele de 4 perímetros + enchimento 10 % [H].
FLOAT = dict(
    x_bow=214.0, x_stern=-196.0,   # pontas do fuso (metades de 214 e 196 mm: cabem numa mesa de 220 × 220)
    hw=108.0,                      # meia-boca máxima: 216 mm
    n_bow=2.0, n_stern=3.2,        # planta: proa afilada, popa cheia e romba (como as pontas da Physalia)
    z_base=210.0,                  # base 24 mm abaixo da linha de água: o balão assenta NA água, como a Physalia, e o
                                   # volume submerso paga o próprio peso e mais lastro (GM 173 mm; com 12 mm: 154 mm)
    deck=312.0,                    # dorso sobre a escotilha: a tampa fica embutida (sai ≈ 16 mm acima do balão)
    x_deck=(-96.0, 112.0),         # dorso a direito por cima da escotilha; fora daí desce para as pontas
    drop_bow=56.0, drop_stern=10.0,        # proa baixa a descer para a água; popa alta (o lado da crista mais alta)
    x_lift_bow=160.0, lift_bow=18.0,       # base levantada nas pontas (sobe a ≥ 45° no fim)
    x_lift_stern=-140.0, lift_stern=34.0,
    end_bow=26.0, end_stern=40.0,  # arredondamento das pontas em vista lateral (mm finais)
    tb=4.0, R=26.0, tip=7.0,       # recolhimento dos flancos, raio dos ombros, meia-largura mínima nas pontas
    glue=0.2, well=0.5,            # folga de colagem ao casco; folga do poço da tampa
    skin=1.6, infill=0.10,         # [H] pele 4 × 0,4 mm + giroide 10 %: massa = ρ (A·pele + 10 % do resto)
)


def _pw(u, n):
    return max(0.0, 1.0 - min(1.0, u) ** n) ** 0.5


def float_hw(x):
    """Meia-largura da planta do balão na estação x (mm)."""
    f = FLOAT
    u = x / f["x_bow"] if x >= 0 else x / f["x_stern"]
    return max(f["tip"], f["hw"] * _pw(u, f["n_bow"] if x >= 0 else f["n_stern"]))


def _zt(x):
    f = FLOAT
    x0, x1 = f["x_deck"]
    if x > x1:
        return f["deck"] - f["drop_bow"] * min(1.0, (x - x1) / (f["x_bow"] - x1)) ** 1.4
    if x < x0:
        return f["deck"] - f["drop_stern"] * min(1.0, (x0 - x) / (x0 - f["x_stern"])) ** 1.6
    return f["deck"]


def _zu(x):
    f = FLOAT
    if x > f["x_lift_bow"]:
        return f["z_base"] + f["lift_bow"] * min(1.0, (x - f["x_lift_bow"]) / (f["x_bow"] - f["x_lift_bow"])) ** 2.4
    if x < f["x_lift_stern"]:
        return f["z_base"] + f["lift_stern"] * min(1.0, (f["x_lift_stern"] - x) / (f["x_lift_stern"] - f["x_stern"])) ** 1.7
    return f["z_base"]


def _end(x):
    """Fecho elíptico das pontas em vista lateral: 1 longe das pontas, → 0,25 na ponta."""
    f = FLOAT
    tip, L = (f["x_bow"], f["end_bow"]) if x >= 0 else (-f["x_stern"], f["end_stern"])
    v = (abs(x) - (tip - L)) / L
    return 1.0 if v <= 0 else max(0.25, (1 - min(1.0, v) ** 2) ** 0.5)


def float_zt(x):
    """Cota do dorso (linha central) do balão."""
    m = (_zt(x) + _zu(x)) / 2
    return m + (_zt(x) - m) * _end(x)


def float_zu(x):
    """Cota da base do balão (plana ao meio, levantada e fechada nas pontas)."""
    m = (_zt(x) + _zu(x)) / 2
    return m - (m - _zu(x)) * _end(x)


# ------------------------------------------------------------------ nervuras do casco submerso (da Rhizostoma, rev. B)
RIBS = dict(n=8, a0=22.5, w=8.0, h=3.0, z=((8.0, 40.0), (172.0, 204.0)))   # 8 nervuras de 8 × 3 mm, a afinar nas
# pontas (sobem a partir do fundo e morrem antes da base do balão); fora das asas (90°/270°), da proa e da popa.
# Rigidificam a parede curva e protegem-na de raspões; imprimem-se de pé com o casco.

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
# Rev. B: crista contínua de ponta a ponta do balão, em 3 peças (proa e popa coladas no dorso do balão, a do meio na
# tampa, com o cubo do mastro). Aresta superior = curva Catmull-Rom pelos pontos abaixo (cotas absolutas, mm), mais
# alta junto ao mastro, com uma orla ondulada (a franja da crista da Physalia e a orla serrilhada da Rhizostoma).
CREST = dict(
    w=6.0,             # espessura (impressa de pé)
    # alta à popa e no mastro (a vela da Physalia), baixa por cima dos laminados (sombra a 30°: ver hidrostática §6)
    line=((-190.0, 300.0), (-168.0, 336.0), (-120.0, 376.0), (-60.0, 392.0), (-48.0, 390.0), (-30.0, 366.0),
          (0.0, 348.0), (40.0, 336.0), (80.0, 331.0), (108.0, 330.0), (150.0, 306.0), (190.0, 276.0), (214.0, 252.0)),
    frill=2.2, pitch=24.0,   # orla: ondas de 2,2 mm de amplitude a cada 24 mm
    seat=2.0,          # encaixe nas ranhuras da tampa e do balão
    boss_r=9.0,        # cubo redondo que segura o mastro
    boss_h=72.0,
)


def _catmull(pts, x):
    xs = [p[0] for p in pts]
    if x <= xs[0]:
        return pts[0][1]
    if x >= xs[-1]:
        return pts[-1][1]
    i = max(j for j in range(len(xs) - 1) if xs[j] <= x)
    p0 = pts[max(i - 1, 0)]
    p1, p2 = pts[i], pts[i + 1]
    p3 = pts[min(i + 2, len(pts) - 1)]
    t = (x - p1[0]) / (p2[0] - p1[0])
    m1 = (p2[1] - p0[1]) / (p2[0] - p0[0]) * (p2[0] - p1[0])
    m2 = (p3[1] - p1[1]) / (p3[0] - p1[0]) * (p2[0] - p1[0])
    h00, h10, h01, h11 = 2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t, -2 * t**3 + 3 * t**2, t**3 - t**2
    return h00 * p1[1] + h10 * m1 + h01 * p2[1] + h11 * m2


def crest_z(x):
    """Cota absoluta da aresta superior da crista em x (mm), com a orla ondulada."""
    c = CREST
    return _catmull(c["line"], x) + c["frill"] * (abs(math.sin(math.pi * x / c["pitch"])) - 0.64)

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
_CRESTS = ("crista", "crista_proa", "crista_popa")
_FLOATS = ("balao_proa", "balao_popa", "carapaca")
_BELOW = ("casco_superior", "casco_inferior", "conduta_BB", "conduta_EB")
LIBRES = {
    "caravela": {},
    "sinal": {**{n: "amarelo" for n in _FLOATS}, **{n: "preto" for n in _CRESTS + _BELOW + _SUB},
              "asa_BB": "preto", "asa_EB": "preto"},
    "grafite": {**{n: "grafite" for n in _FLOATS + _BELOW}, **{n: "preto" for n in _SUB},
                "asa_BB": "preto", "asa_EB": "preto"},
    "physalia": {**{n: "azul" for n in _FLOATS + _BELOW}, **{n: "magenta" for n in _CRESTS},
                 "asa_BB": "azul", "asa_EB": "azul", "bandeira_laranja": "magenta"},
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
