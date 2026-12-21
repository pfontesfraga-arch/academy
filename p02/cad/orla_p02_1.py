#!/usr/bin/env python3
"""ORLA P02.1 — Twin Wing Propulsion: modelo CAD paramétrico (CadQuery / OpenCascade).

Lê TODAS as cotas de p02/p02_params.py (a mesma fonte dos cálculos navais), gera em p02/out/:
  * ORLA_P02_1_conjunto.step  — montagem com as cores da identidade visual (abre no FreeCAD com cores)
  * ORLA_P02_1_conjunto.glb   — mesma montagem para visualização (render)
  * <peça>.step / <peça>.stl  — peças de fabrico (impressas: STL na orientação de impressão; compradas/maquinadas: STEP)
  * vista_explodida_p02_1.svg, vista_isometrica_p02_1.svg — vistas de linhas
Eixos: origem no eixo do corpo, z = 0 na base do corpo, x para vante (impulso positivo), y para bombordo. Unidades: mm.
Uso: python p02/cad/orla_p02_1.py      (requer cadquery ≥ 2.4)
SPDX-License-Identifier: CERN-OHL-W-2.0
"""
import math
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import p02_params as P  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), "out")
os.makedirs(OUT, exist_ok=True)

mm = 1000.0
B, R, T, W, K = P.BODY, P.RING, P.THR, P.WING, P.KEEL
RB = B["D"] / 2 * mm                       # raio exterior do tubo
RI = RB - B["t"] * mm                      # raio interior do tubo
RR = RB + R["t"] * mm                      # raio exterior do anel
H = B["H"] * mm
ZW = W["z"] * mm                           # plano das asas = eixo dos propulsores
YT = P.thruster_y() * mm                   # eixo do propulsor
DUCT_RO, DUCT_RI, DUCT_L = T["duct_OD"] / 2 * mm, T["duct_ID"] / 2 * mm, T["duct_L"] * mm
Y_PAD = RR + W["pad"] * mm                 # face de ligação sapata do anel ↔ asa amovível
Y_TIP = YT - DUCT_RO + 1.5                 # a asa entra 1,5 mm na parede da conduta (colagem/fusão)
SPIDER_T = R["spider_t"] * mm
KC, KT = K["c"] * mm, K["t"] * mm
Z_BULB = -K["H"] * mm
BULB_R = K["bulb_D"] / 2 * mm
CAGE_Z0, CAGE_Z1 = K["cage_z"][0] * mm, K["cage_z"][1] * mm
M5, M4 = 5.3, 4.3                          # furos de passagem
ROD = K["rod_D"] * mm + 0.3                # furo para tubo de carbono Ø8 (folga para colagem)
CABLE_R = 2.25                             # canal Ø4,5: 3 fios 20 AWG de silicone do motor
TONGUE = (W["tongue"][0] * mm, W["tongue"][1] * mm)   # lingueta da asa: extensão em x (atrás da longarina)
Y_BOLT = RR + W["pad"] * mm / 2            # linha dos 2 parafusos M5 (meio da sapata)
BOLTS_X = (-11.0, 0.0)                     # 2 parafusos M5 verticais na lingueta
XD_D, XD_H, XD_X = 36.0, 35.0, -36.0       # envelope do transdutor acústico (a selecionar), a ré na gaiola
SENS_CH_X = 5.0                            # canal de cabos dos sensores na quilha (entre os tubos da espinha)

COL = {  # identidade visual ORLA P02
    "branco": (0.94, 0.94, 0.92, 1.0), "laranja": (1.0, 0.42, 0.05, 1.0), "navy": (0.07, 0.12, 0.26, 1.0),
    "solar": (0.05, 0.09, 0.24, 1.0), "backsheet": (0.78, 0.80, 0.82, 1.0), "carbono": (0.08, 0.08, 0.08, 1.0), "aco": (0.45, 0.46, 0.48, 1.0),
    "pom": (0.80, 0.80, 0.78, 1.0), "motor": (0.20, 0.20, 0.22, 1.0), "sensor": (0.55, 0.60, 0.65, 1.0),
    "marca": (0.07, 0.12, 0.26, 1.0),
}


# ======================================================================== utilitários
def naca_pts(c, tc, n=36, te_cut=0.97):
    """Contorno NACA 00xx em coordenadas (x, t) com o bordo de ataque em x = +c/2 (vante) e bordo de fuga truncado
    (≥ 1 mm, imprimível). Devolve a lista fechada percorrida extradorso → intradorso."""
    xs = [te_cut * (1 - math.cos(math.pi * i / (2 * n))) for i in range(n + 1)]   # 0 … te_cut, densa no BA
    up = [(c / 2 - xi * c, P.naca_half_thickness(xi, tc) * c) for xi in xs]
    lo = [(x, -t) for x, t in up[1:]]
    return up[::-1] + lo   # BF sup → BA → BF inf


def airfoil_wire_y(c, tc, y, zc):
    """Secção NACA num plano y = const (asas): pontos (x, y, z)."""
    pts = [cq.Vector(x, y, zc + t) for x, t in naca_pts(c, tc)]
    return cq.Wire.makePolygon(pts, close=True)


def airfoil_solid_z(c, tc, z0, z1):
    """Prisma NACA vertical (quilha): espessura em y."""
    pts = naca_pts(c, tc)
    return cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(z1 - z0)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl_x(r, x0, x1, y, z):
    return cq.Workplane("YZ").workplane(offset=x0).center(y, z).circle(r).extrude(x1 - x0)


def cyl_y(r, y0, y1, x, z):
    return cq.Workplane("XZ").workplane(offset=-y0).center(x, z).circle(r).extrude(-(y1 - y0))


def cyl_z(r, z0, z1, x=0.0, y=0.0):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(r).extrude(z1 - z0)


# ======================================================================== corpo estanque
def body_tube():
    """Tubo inteiro (alternativa: PVC-U comprado, ou impressão numa só peça em impressoras com Z ≥ 300 mm)."""
    return cq.Workplane("XY").circle(RB).circle(RI).extrude(H)


def ring_z(ro, ri, z0, z1):
    return cyl_z(ro, z0, z1).cut(cyl_z(ri, z0, z1))


def body_segment(lower):
    """Tubo impresso em 2 segmentos (ADR-P02-08), junta de meia-espessura colada a epóxi: o segmento inferior tem o
    macho do lado de dentro (diâmetro interior contínuo para a bateria e o bujão), o superior a fêmea do lado de fora
    (diâmetro exterior contínuo para a tampa e a marcação)."""
    zs, lap, g = B["split_z"] * mm, B["lap"] * mm, B["glue_gap"] * mm
    rm = (RB + RI) / 2
    if lower:
        return ring_z(RB, RI, 0, zs).union(ring_z(rm - g, RI, zs - 0.5, zs + lap))
    return ring_z(RB, RI, zs + lap, H).union(ring_z(RB, rm + g, zs, zs + lap + 0.5))


def bottom_cap():
    """Bujão impresso em ASA maciço (era POM maquinado) com 2 O-rings radiais (ranhuras) e 4 passa-cascos M10 (motores BB/EB, sensores, transdutor);
    3 insertos M5 na face inferior para a aranha."""
    t = B["cap_bottom_t"] * mm
    cap = cq.Workplane("XY").circle(RI - 0.1).extrude(t)
    for gz in (4.0, 10.5):
        cap = cap.cut(cyl_z(RI + 1, gz - 1.4, gz + 1.4).cut(cyl_z(RI - 0.1 - 2.4, gz - 2, gz + 2)))
    pen = [(35 * math.cos(math.radians(a)), 35 * math.sin(math.radians(a))) for a in (45, 135, 225, 315)]
    cap = cap.cut(cq.Workplane("XY").pushPoints(pen).circle(5.1).extrude(t))
    ins = [(60 * math.cos(math.radians(a)), 60 * math.sin(math.radians(a))) for a in (90, 210, 330)]
    cap = cap.cut(cq.Workplane("XY").pushPoints(ins).circle(3.2).extrude(10))
    return cap


def solar_cap():
    """Tampa circular laranja com painel solar integrado (rebaixo), bujão com 2 O-rings que entra no tubo."""
    D, t = B["cap_top_D"] * mm, B["cap_top_t"] * mm
    cap = cyl_z(D / 2, H, H + t).edges(">Z").fillet(4.0).edges("<Z").fillet(1.5)
    cap = cap.union(cyl_z(RI - 0.1, H - 18, H))
    cap = cap.cut(cyl_z(RI - 6, H - 18, H - 4))                       # aligeiramento / volume para eletrónica
    for gz in (H - 6, H - 13):
        cap = cap.cut(cyl_z(RI + 1, gz - 1.4, gz + 1.4).cut(cyl_z(RI - 0.1 - 2.4, gz - 2, gz + 2)))
    cap = cap.cut(cyl_z(D / 2 - 11, H + t - 2.2, H + t + 1))           # rebaixo do laminado solar
    cap = cap.cut(cyl_z(4.0, H + 6, H + t, x=0, y=0))                  # saída dos fios do painel (selada)
    return cap


SOLAR_INFO = {}


def solar_panel():
    """Laminado solar no rebaixo da tampa: base (backsheet) + matriz de células (envelope para posicionamento;
    o número/tamanho real das células depende do fornecedor [H])."""
    D, t = B["cap_top_D"] * mm, B["cap_top_t"] * mm
    r = D / 2 - 11.5
    base = cyl_z(r, H + t - 2.2, H + t - 0.9)
    cell, gap = 15.6, 1.0          # células cortadas (1/10 de bolacha 156 mm) — maximizam a cobertura do disco
    pts = []
    n = int(r // (cell + gap)) + 1
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x, y = (i + 0.5) * (cell + gap), (j + 0.5) * (cell + gap)
            corners = [(x + a * cell / 2, y + b * cell / 2) for a in (-1, 1) for b in (-1, 1)]
            if all(math.hypot(cx, cy) < r - 2 for cx, cy in corners):
                pts.append((x, y))
    cells = cq.Workplane("XY").workplane(offset=H + t - 0.9).pushPoints(pts).rect(cell, cell).extrude(0.3)
    SOLAR_INFO.update(n=len(pts), frac=len(pts) * cell ** 2 / (math.pi * D ** 2 / 4))
    return base, cells


def marking():
    """Marcação mínima "ORLA P02 / SOLAR" em relevo de 0,4 mm a bombordo-vante do tubo (vinil ou impressão UV
    no protótipo; o sólido serve de gabarito de posição)."""
    txt = None
    for s, z, size in (("ORLA P02", H - 20, 12.0), ("SOLAR", H - 37, 7.0)):
        w = (cq.Workplane("YZ").workplane(offset=RB - 20).center(0, z)          # projeção radial (em x) sobre o tubo
             .text(s, size, 21.0, halign="center", valign="center", kind="bold"))
        txt = w if txt is None else txt.union(w)
    shell = cq.Workplane("XY").circle(RB + 0.4).circle(RB - 0.2).extrude(H)
    return txt.intersect(shell).rotate((0, 0, 0), (0, 0, 1), 20)


# ======================================================================== anel estrutural + aranha
def ring_half(side):
    """Meia-braçadeira impressa (side +1 = bombordo, -1 = estibordo). Abraça o tubo; contém a sapata NACA da asa com a
    ranhura da lingueta, 2 insertos M5 verticais, canal de cabo do motor até à aranha; orelhas de aperto M5 a vante e
    a ré; 2 furos M4 para a aranha."""
    h = R["h"] * mm
    ring = cq.Workplane("XY").circle(RR).circle(RB + 0.15).extrude(h)
    # orelhas de aperto a vante/ré (atravessam o plano de partição y = 0)
    ring = ring.union(box(RB - 2, RR + 12, -9, 9, 8, h - 8)).union(box(-(RR + 12), -(RB - 2), -9, 9, 8, h - 8))
    ring = ring.cut(cyl_z(RB + 0.15, 0, h))
    for xs in (1, -1):
        for z in (17, h - 17):
            ring = ring.cut(cyl_y(M5 / 2, -12, 12, xs * (RR + 5), z))
    # sapatas (raiz NACA prolongada até Y_PAD), ranhuras, furos e canais — dos dois lados (geometria simétrica)
    c_root = W["c_root"] * mm
    xs = W["spar_x"] * mm
    for sg in (1, -1):
        pad = cq.Solid.makeLoft([airfoil_wire_y(c_root, W["tc"], sg * RB, ZW),
                                 airfoil_wire_y(P.chord(Y_PAD / mm) * mm, W["tc"], sg * Y_PAD, ZW)], True)
        ring = ring.union(cq.Workplane("XY").add(pad))
    ring = ring.cut(cyl_z(RB + 0.15, -1, h + 1))
    for sg in (1, -1):
        y0, y1 = sorted((sg * (RB + 2), sg * (Y_PAD + 1)))
        # ranhura da lingueta (até 2 mm da parede do tubo)
        tt = W["tongue"][2] * mm / 2 + 0.2
        ring = ring.cut(box(TONGUE[0] - 0.3, TONGUE[1] + 0.3, y0, y1, ZW - tt, ZW + tt))
        # 2 furos M5 verticais (insertos roscados por baixo) através da sapata e da lingueta
        for x in BOLTS_X:
            ring = ring.cut(cyl_z(M5 / 2, ZW - 12, ZW + 12, x=x, y=sg * Y_BOLT))
        # encaixe da longarina CF (22 mm) — também passagem do cabo, que desce pela braçadeira até à aranha
        y0, y1 = sorted((sg * (RB + 2), sg * (Y_PAD + 1)))
        ring = ring.cut(cyl_y(ROD / 2, y0, y1, xs, ZW))
        ring = ring.cut(cyl_z(CABLE_R, -1, ZW, x=xs, y=sg * (RB + 4)))
        # furos M4 para a aranha (de baixo)
        for x in (-60.0, 60.0):
            ring = ring.cut(cyl_z(M4 / 2, -1, 12, x=x, y=sg * (RB + 4)))
    # partição no plano y = 0
    keep = box(-200, 200, 0, 200, -10, h + 10) if side > 0 else box(-200, 200, -200, 0, -10, h + 10)
    return ring.intersect(keep)


def spider():
    """Aranha inferior (disco aberto ASA): apoio das duas meias-braçadeiras (4 M4), fixação à tampa inferior (3 M5),
    tomadas dos 2 tubos da espinha da quilha, janelas para os 4 conectores IP68."""
    t = SPIDER_T
    s = cyl_z(R["spider_D"] / 2 * mm, -t, 0).edges("<Z").chamfer(1.5)
    pen = [(35 * math.cos(math.radians(a)), 35 * math.sin(math.radians(a))) for a in (45, 135, 225, 315)]
    s = s.cut(cq.Workplane("XY").workplane(offset=-t).pushPoints(pen).circle(11).extrude(t))
    ins = [(60 * math.cos(math.radians(a)), 60 * math.sin(math.radians(a))) for a in (90, 210, 330)]
    s = s.cut(cq.Workplane("XY").workplane(offset=-t).pushPoints(ins).circle(M5 / 2).extrude(t))
    for x in (-60.0, 60.0):
        for y in (RB + 4, -(RB + 4)):
            s = s.cut(cyl_z(M4 / 2, -t, 0, x=x, y=y))
    # canais dos cabos dos motores (vindos das braçadeiras) até às janelas dos conectores
    xs = W["spar_x"] * mm
    for y in (RB + 4, -(RB + 4)):
        s = s.cut(cyl_z(CABLE_R, -t, 0, x=xs, y=y))
    # raiz da quilha: perfil NACA sob a aranha com as tomadas dos tubos
    s = s.union(airfoil_solid_z(KC, KT / KC, -t - 6, -t))
    for xr in K["rod_x"]:
        s = s.cut(cyl_z(ROD / 2, -t - 6, -2, x=xr * mm))
    s = s.cut(cyl_z(9.0, -t, 0, x=0, y=0))          # alívio central
    return s


# ======================================================================== asas e propulsores
def wing(side):
    """Asa amovível NACA 00xx afilada, de Y_PAD até entrar na conduta. Longarina/conduta de cabo CF Ø8 reta;
    lingueta de ligação na raiz com 2 furos M5. side +1 = bombordo."""
    secs = []
    n = 4
    for i in range(n + 1):
        y = Y_PAD + (Y_TIP - Y_PAD) * i / n
        secs.append(airfoil_wire_y(P.chord(y / mm) * mm, W["tc"], y, ZW))
    w = cq.Workplane("XY").add(cq.Solid.makeLoft(secs, True))
    tt = W["tongue"][2] * mm / 2
    tongue = box(TONGUE[0], TONGUE[1], RB + 2.3, Y_PAD + 0.5, ZW - tt, ZW + tt).edges("|Z and <Y").fillet(1.0)
    w = w.union(tongue)
    xs = W["spar_x"] * mm
    w = w.cut(cyl_y(ROD / 2, Y_PAD - 0.1, Y_TIP + 0.1, xs, ZW))      # tubo CF Ø8: sai pela raiz e encaixa na sapata
    for x in BOLTS_X:
        w = w.cut(cyl_z(M5 / 2, ZW - 8, ZW + 8, x=x, y=Y_BOLT))
    if side < 0:
        w = w.mirror("XZ")
    return w


def duct(side):
    """Conduta (ASA navy) com perfil de lábio arredondado, 3 braços do estator que seguram o motor; o braço horizontal
    interior leva o cabo da longarina ao motor."""
    ro, ri, L = DUCT_RO, DUCT_RI, DUCT_L
    d = cyl_x(ro, -L / 2, L / 2, 0, 0).cut(cyl_x(ri, -L / 2 - 1, L / 2 + 1, 0, 0))
    d = d.faces(">X").edges().fillet(1.6).faces("<X").edges().fillet(1.6)
    rm = T["motor_D"] / 2 * mm
    hub = cyl_x(rm + 2.0, 4, 18, 0, 0)                               # anel de fixação do motor
    d = d.union(hub)
    for ang in (180.0, 60.0, -60.0):                                  # 180° = braço do lado do corpo (y−)
        vane = (cq.Workplane("XY").box(12, ri - rm + 1, 2.4).translate((11, (rm + (ri - rm) / 2), 0))
                .rotate((0, 0, 0), (1, 0, 0), ang))
        d = d.union(vane)
    d = d.cut(cyl_x(rm + 0.2, 3, 19, 0, 0))
    d = d.cut(cyl_y(CABLE_R - 0.5, -ro - 1, -rm + 1, 11, 0))                    # canal do cabo no braço interior
    d = d.translate((0, YT, ZW)) if side > 0 else d.mirror("XZ").translate((0, -YT, ZW))
    return d


def motor(side):
    """Envelope do motor BLDC selado + cone de nariz (componente comprado)."""
    rm, Lm = T["motor_D"] / 2 * mm, T["motor_L"] * mm
    m = cyl_x(rm, -14, -14 + Lm, 0, 0)
    m = m.union(cq.Workplane("YZ").workplane(offset=-14 + Lm).circle(rm).workplane(offset=10).circle(4).loft())
    y = YT if side > 0 else -YT
    return m.translate((0, y, ZW))


def propeller(side):
    """Hélice de 3 pás Ø46 (laranja) a ré do motor; envelope simplificado (pás planas com passo)."""
    rp = T["prop_D"] / 2 * mm
    hub = cyl_x(6.0, -26, -14, 0, 0)
    p = hub
    for k in range(3):
        blade = (cq.Workplane("XY").box(9, rp - 5, 1.4).translate((-20, 5 + (rp - 5) / 2, 0))
                 .rotate((-20, 0, 0), (-20, 1, 0), 25 * side)
                 .rotate((0, 0, 0), (1, 0, 0), 120 * k))
        p = p.union(blade)
    y = YT if side > 0 else -YT
    return p.translate((0, y, ZW))


# ======================================================================== quilha, gaiola, lastro
def keel_fairing(z0, z1):
    """Segmento de carenagem NACA (impresso deitado), enfiado nos 2 tubos da espinha."""
    s = airfoil_solid_z(KC, KT / KC, z0, z1)
    for xr in K["rod_x"]:
        s = s.cut(cyl_z(ROD / 2, z0 - 1, z1 + 1, x=xr * mm))
    s = s.cut(cyl_z(2.6, z0 - 1, z1 + 1, x=SENS_CH_X))                # passagem de cabos dos sensores (Ø5)
    return s


def cage():
    """Gaiola de sensores aberta: pratos superior e inferior em perfil hidrodinâmico ligados pelos tubos da espinha
    e por 4 montantes de proteção; água circula livremente. Transdutor a ré, sensores P/T/C a vante."""
    W2 = K["cage_W"] * mm / 2
    plate_t = 5.0

    def plate(z0):
        pl = (cq.Workplane("XY").workplane(offset=z0).slot2D(KC, 2 * W2, 0).extrude(plate_t))
        pl = pl.cut(cq.Workplane("XY").workplane(offset=z0).pushPoints([(38, 15), (38, -15), (5, 20), (5, -20)])
                    .circle(7).extrude(plate_t))                        # janelas de fluxo
        for xr in K["rod_x"]:
            pl = pl.cut(cyl_z(ROD / 2, z0, z0 + plate_t, x=xr * mm))
        return pl
    c = plate(CAGE_Z1 - plate_t).union(plate(CAGE_Z0))
    for x, y in ((KC / 2 - 14, W2 - 6), (KC / 2 - 14, -(W2 - 6)), (-(KC / 2 - 14), W2 - 6), (-(KC / 2 - 14), -(W2 - 6))):
        c = c.union(cyl_z(3.0, CAGE_Z0, CAGE_Z1, x=x, y=y))
    # suportes: berço do transdutor (a ré) e abraçadeira dos sensores (a vante)
    c = c.union(cyl_z(XD_D / 2 + 3, CAGE_Z0 + plate_t, CAGE_Z0 + plate_t + 4, x=XD_X)
                .cut(cyl_z(XD_D / 2 + 0.3, CAGE_Z0, CAGE_Z1, x=XD_X)))
    c = c.cut(cyl_z(2.6, CAGE_Z0 - 1, CAGE_Z1 + 1, x=SENS_CH_X))
    return c


def transducer():
    z = P.EQUIP[5][2] * mm
    return cyl_z(XD_D / 2, z - XD_H / 2, z + XD_H / 2, x=XD_X).edges(">Z").fillet(5)


def sensors():
    z = P.EQUIP[6][2] * mm
    s = cyl_z(8.0, z - 22, z + 22, x=38, y=12)     # célula de condutividade + T (envelope)
    s = s.union(cyl_z(6.0, z - 12, z + 12, x=38, y=-14))   # sensor de pressão (envelope)
    return s


def keel_rods():
    z_top, z_bot = -2.0, Z_BULB + BULB_R - 20     # 20 mm de inserção no lastro (furo cego desde o topo)
    r = None
    for xr in K["rod_x"]:
        t = cyl_z(K["rod_D"] / 2 * mm, z_bot, z_top, x=xr * mm).cut(cyl_z(K["rod_d"] / 2 * mm, z_bot, z_top, x=xr * mm))
        r = t if r is None else r.union(t)
    return r


def ballast_length(mass):
    return mass / (K["rho_ballast"] * math.pi * (K["bulb_D"] / 2) ** 2) * mm


def ballast(mass):
    """Varão de aço Ø50 cortado ao comprimento resolvido pelo equilíbrio (p02_naval), 2 furos cegos para os tubos."""
    L = ballast_length(mass)
    b = cyl_x(BULB_R, -L / 2, L / 2, 0, Z_BULB).faces("<X or >X").chamfer(2)
    for xr in K["rod_x"]:
        b = b.cut(cyl_z(ROD / 2, Z_BULB + BULB_R - 20, Z_BULB + BULB_R + 1, x=xr * mm))
    return b


def bulb_cone(mass, front):
    """Cone de nariz / cauda impresso que fecha o lastro (fuselagem), fixo por parafuso M6 axial."""
    L = ballast_length(mass)
    lc = 34.0 if front else 46.0
    x0 = L / 2 if front else -L / 2
    sgn = 1 if front else -1
    c = (cq.Workplane("YZ").workplane(offset=x0).center(0, Z_BULB).circle(BULB_R)
         .workplane(offset=sgn * lc).circle(5).loft())
    c = c.cut(cyl_x(3.3, min(x0, x0 + sgn * lc), max(x0, x0 + sgn * lc), 0, Z_BULB))
    return c


# ======================================================================== montagem
def build(ballast_mass):
    keel_top = -SPIDER_T - 6
    parts = {
        # nome: (sólido, cor, fabrico)
        "corpo_segmento_inferior": (body_segment(True), "branco", "impresso"),
        "corpo_segmento_superior": (body_segment(False), "branco", "impresso"),
        "tampa_inferior": (bottom_cap(), "pom", "impresso"),
        "tampa_solar": (solar_cap(), "laranja", "impresso"),
        "laminado_solar": (solar_panel()[0], "backsheet", "comprado"),
        "celulas_solares": (solar_panel()[1], "solar", "comprado"),
        "marcacao_ORLA_P02_SOLAR": (marking(), "marca", "relevo no corpo (pintar)"),
        "bracadeira_BB": (ring_half(+1), "navy", "impresso"),
        "bracadeira_EB": (ring_half(-1), "navy", "impresso"),
        "aranha_inferior": (spider(), "navy", "impresso"),
        "asa_BB": (wing(+1), "navy", "impresso"),
        "asa_EB": (wing(-1), "navy", "impresso"),
        "conduta_BB": (duct(+1), "navy", "impresso"),
        "conduta_EB": (duct(-1), "navy", "impresso"),
        "motor_BB": (motor(+1), "motor", "comprado"),
        "motor_EB": (motor(-1), "motor", "comprado"),
        "helice_BB": (propeller(+1), "laranja", "comprado/impresso"),
        "helice_EB": (propeller(-1), "laranja", "comprado/impresso"),
        "quilha_segmento_superior": (keel_fairing(CAGE_Z1, keel_top), "navy", "impresso"),
        "gaiola_sensores": (cage(), "navy", "impresso"),
        "quilha_segmento_inferior": (keel_fairing(Z_BULB + BULB_R - 2, CAGE_Z0), "navy", "impresso"),
        "espinha_tubos_CF": (keel_rods(), "carbono", "comprado"),
        "transdutor_envelope": (transducer(), "sensor", "comprado"),
        "sensores_envelope": (sensors(), "sensor", "comprado"),
        "lastro_aco": (ballast(ballast_mass), "aco", "maquinado"),
        "cone_lastro_vante": (bulb_cone(ballast_mass, True), "laranja", "impresso"),
        "cone_lastro_re": (bulb_cone(ballast_mass, False), "navy", "impresso"),
    }
    # longarinas das asas (tubo CF reto)
    xs = W["spar_x"] * mm
    for side, n in ((1, "BB"), (-1, "EB")):
        y0, y1 = RB + 2.3, Y_TIP
        sp = cyl_y(K["rod_D"] / 2 * mm, y0, y1, xs, ZW).cut(cyl_y(W["spar_ID"] / 2 * mm, y0, y1, xs, ZW))
        parts[f"longarina_CF_{n}"] = (sp if side > 0 else sp.mirror("XZ"), "carbono", "comprado")
    return parts


EXPLODE = {  # deslocamentos da vista explodida (mm)
    "tampa_solar": (0, 0, 150), "laminado_solar": (0, 0, 180), "celulas_solares": (0, 0, 180),
    "tampa_inferior": (0, 0, -60), "corpo_segmento_superior": (0, 0, 60), "marcacao_ORLA_P02_SOLAR": (0, 0, 60),
    "bracadeira_BB": (0, 70, 0), "bracadeira_EB": (0, -70, 0),
    "asa_BB": (0, 150, 0), "asa_EB": (0, -150, 0), "longarina_CF_BB": (0, 150, 0), "longarina_CF_EB": (0, -150, 0),
    "conduta_BB": (0, 230, 0), "conduta_EB": (0, -230, 0), "motor_BB": (0, 230, 0), "motor_EB": (0, -230, 0),
    "helice_BB": (-60, 230, 0), "helice_EB": (-60, -230, 0),
    "aranha_inferior": (0, 0, -110), "quilha_segmento_superior": (0, 0, -160), "espinha_tubos_CF": (0, 0, -200),
    "gaiola_sensores": (0, 0, -240), "transdutor_envelope": (0, 0, -240), "sensores_envelope": (0, 0, -240),
    "quilha_segmento_inferior": (0, 0, -280), "lastro_aco": (0, 0, -330), "cone_lastro_vante": (60, 0, -330),
    "cone_lastro_re": (-60, 0, -330),
}

PRINT_ORIENT = {  # rotação para a orientação de impressão (eixo, ângulo) — camadas no plano de maior esforço
    "quilha_segmento_superior": ((1, 0, 0), 90), "quilha_segmento_inferior": ((1, 0, 0), 90),
    "conduta_BB": ((0, 1, 0), 90), "conduta_EB": ((0, 1, 0), 90),
    "tampa_solar": ((1, 0, 0), 180),
    "helice_BB": ((0, 1, 0), 90), "helice_EB": ((0, 1, 0), 90),
}


def ballast_from_design():
    try:
        import p02_naval as NV
        return NV.design()["mb"]
    except Exception as exc:  # noqa: BLE001
        print("aviso: p02_naval indisponível, lastro 2,32 kg por omissão:", exc)
        return 2.32


def export_parts(parts):
    for n, (s, _, fab) in parts.items():
        if n.startswith(("motor_", "laminado", "celulas", "marcacao", "transdutor", "sensores", "espinha", "longarina")):
            continue
        if n == "corpo_segmento_superior":
            s = s.union(parts["marcacao_ORLA_P02_SOLAR"][0])      # marcação em relevo de 0,4 mm, impressa com o tubo
        cq.exporters.export(s, os.path.join(OUT, f"{n}.step"))
        if "impresso" in fab:
            shp = s
            if n in PRINT_ORIENT:
                ax, ang = PRINT_ORIENT[n]
                shp = shp.rotate((0, 0, 0), ax, ang)
            bb = shp.val().BoundingBox()
            shp = shp.translate((-bb.center.x, -bb.center.y, -bb.zmin))
            cq.exporters.export(shp, os.path.join(OUT, f"{n}.stl"), tolerance=0.05, angularTolerance=0.15)
    # alternativa: tubo numa só peça, para impressoras com Z ≥ 300 mm
    whole = body_tube().union(parts["marcacao_ORLA_P02_SOLAR"][0])
    cq.exporters.export(whole, os.path.join(OUT, "corpo_tubo_inteiro.step"))
    cq.exporters.export(whole, os.path.join(OUT, "corpo_tubo_inteiro.stl"), tolerance=0.05, angularTolerance=0.15)


def assembly(parts, offsets=None, name="ORLA_P02_1"):
    asm = cq.Assembly(name=name)
    for n, (s, col, _) in parts.items():
        o = (offsets or {}).get(n, (0, 0, 0))
        asm.add(s.translate(o), name=n, color=cq.Color(*COL[col]))
    return asm


def svg(shape, path, proj=(1, -1.2, 0.6)):
    shape = shape.rotate((0, 0, 0), (1, 0, 0), 180)  # o exportador SVG apresenta +z para baixo nesta projeção
    cq.exporters.export(shape, path, opt={"width": 900, "height": 900, "projectionDir": proj, "showHidden": False,
                                          "strokeWidth": 0.35, "marginLeft": 30, "marginTop": 30})


def main():
    mb = ballast_from_design()
    parts = build(mb)
    for n, (s, _, _) in parts.items():
        if not s.val().isValid():
            print("AVISO: sólido inválido:", n)
    export_parts(parts)
    asm = assembly(parts)
    asm.save(os.path.join(OUT, "ORLA_P02_1_conjunto.step"))
    asm.save(os.path.join(OUT, "ORLA_P02_1_conjunto.glb"))
    assembly(parts, EXPLODE, "ORLA_P02_1_explodida").save(os.path.join(OUT, "ORLA_P02_1_explodida.glb"))
    comp = cq.Compound.makeCompound([s.val() for s, _, _ in parts.values()])
    svg(cq.Workplane("XY").add(comp), os.path.join(OUT, "vista_isometrica_p02_1.svg"))
    comp_e = cq.Compound.makeCompound([s.translate(EXPLODE.get(n, (0, 0, 0))).val() for n, (s, _, _) in parts.items()])
    svg(cq.Workplane("XY").add(comp_e), os.path.join(OUT, "vista_explodida_p02_1.svg"))
    # resumo de massas das peças impressas (verificação cruzada com p02_naval)
    print(f"Células solares: {SOLAR_INFO['n']} → {SOLAR_INFO['frac']:.0%} da área do disco da tampa")
    print(f"Lastro {mb:.3f} kg → varão Ø{K['bulb_D'] * mm:.0f} × {ballast_length(mb):.0f} mm")
    print("| Peça | Fabrico | Volume (cm³) | Caixa envolvente (mm) |")
    print("|---|---|---:|---|")
    for n, (s, _, fab) in parts.items():
        v = s.val().Volume() / 1e3
        bb = s.val().BoundingBox()
        print(f"| {n} | {fab} | {v:.1f} | {bb.xlen:.0f} × {bb.ylen:.0f} × {bb.zlen:.0f} |")


if __name__ == "__main__":
    main()
