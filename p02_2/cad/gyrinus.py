#!/usr/bin/env python3
"""ORLA P02.2 GYRINUS — modelo CAD paramétrico em build123d (OpenCascade), código aberto.

Lê a forma de p02_2/gyrinus_params.py e a função (propulsores, asas, quilha) de p02/p02_params.py.
Gera em p02_2/out/:
  * GYRINUS_conjunto.step / .glb      — montagem com cores CMF (STEP abre com cores no FreeCAD)
  * GYRINUS_explodida.glb             — vista explodida
  * impressao/<peça>.stl e .step      — peças impressas na orientação de impressão
  * impressao/GYRINUS_placa_*.3mf     — peças agrupadas por mesa (3MF, formato dos slicers abertos)
Uso: python p02_2/cad/gyrinus.py [--lastro KG]   (sem --lastro, resolve-o pela hidrostática do próprio CAD)
SPDX-License-Identifier: CERN-OHL-W-2.0
"""
import argparse
import math
import os
import sys

from build123d import (Axis, Color, Compound, Plane, Pos, Rot, Solid, Text, Vector, Wire, Face, Mesher,
                       export_gltf, export_step, export_stl, extrude)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import gyrinus_params as G  # noqa: E402

P = G.P
OUT = os.path.join(os.path.dirname(HERE), "out")
PRINT_DIR = os.path.join(OUT, "impressao")

mm = 1000.0
HU, CA, PD, DU, ST, CG_, BU, MS = G.HULL, G.CARAPACE, G.PAD, G.DUCT, G.STERNUM, G.CAGE, G.BULB, G.MAST
T, W, K = P.THR, P.WING, P.KEEL
H = HU["H"]
APO, APO_I = HU["apo"], HU["apo"] - HU["wall"]
RI = 76.0                                   # raio da zona de vedação redonda (Ø152, interface P02.1)
ZW = W["z"] * mm
YT = P.thruster_y() * mm
RR = (P.R_BODY + P.RING["t"]) * mm          # 88: o P02.1 media a sapata a partir do anel; mantém-se o mesmo y
Y_PAD = RR + W["pad"] * mm                  # 104: face de ligação sapata ↔ asa amovível (asas P02.1 compatíveis)
DUCT_RI, DUCT_L = T["duct_ID"] / 2 * mm, T["duct_L"] * mm
Y_TIP = YT - DUCT_RI - 1.5                  # a asa entra 1,5 mm na parede da conduta
Y_BOLT = RR + W["pad"] * mm / 2
BOLTS_X = (-11.0, 0.0)
TONGUE = (W["tongue"][0] * mm, W["tongue"][1] * mm)
M5, M4 = 5.3, 4.3
ROD = K["rod_D"] * mm + 0.3
CABLE_R = 2.25
KC, KT = K["c"] * mm, K["t"] * mm
Z_BULB = -K["H"] * mm
CAGE_Z0, CAGE_Z1 = K["cage_z"][0] * mm, K["cage_z"][1] * mm
XD_D, XD_H, XD_X = 36.0, 35.0, -36.0
SENS_CH_X = 5.0
SPAR_X = W["spar_x"] * mm


# ======================================================================== primitivas
def chamfered(pts, c):
    """Polígono com cada vértice cortado por um chanfro de comprimento ≈ c (em planta)."""
    out = []
    n = len(pts)
    for i in range(n):
        p0, p1, p2 = Vector(*pts[i - 1], 0), Vector(*pts[i], 0), Vector(*pts[(i + 1) % n], 0)
        a, b = (p0 - p1).normalized(), (p2 - p1).normalized()
        q0, q1 = p1 + a * c, p1 + b * c
        out += [(q0.X, q0.Y), (q1.X, q1.Y)]
    return out


def hexagon(apo, corner=0.0):
    """Hexágono com vértices em ±x (proa/popa) e faces planas em ±y (raízes das asas)."""
    r = apo / G.COS30
    pts = [(r * math.cos(math.radians(60 * i)), r * math.sin(math.radians(60 * i))) for i in range(6)]
    return chamfered(pts, corner) if corner else pts


def prism(pts, z0, z1):
    """Prisma vertical de um contorno (x, y) entre z0 e z1."""
    w = Wire.make_polygon([Vector(x, y, z0) for x, y in pts], close=True)
    return Solid.extrude(Face(w), Vector(0, 0, z1 - z0))


def cyl(r, z0, z1, x=0.0, y=0.0):
    return Pos(x, y, z0) * Solid.make_cylinder(r, z1 - z0)


def cyl_x(r, x0, x1, y, z):
    return Pos(x0, y, z) * Rot(0, 90, 0) * Solid.make_cylinder(r, x1 - x0)


def cyl_y(r, y0, y1, x, z):
    return Pos(x, y0, z) * Rot(-90, 0, 0) * Solid.make_cylinder(r, y1 - y0)


def box(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Solid.make_box(x1 - x0, y1 - y0, z1 - z0)


def loft(sections, ruled=True):
    return Solid.loft([Wire.make_polygon(s, close=True) for s in sections], ruled=ruled)


def naca_pts(c, tc, n=36, te_cut=0.97):
    xs = [te_cut * (1 - math.cos(math.pi * i / (2 * n))) for i in range(n + 1)]
    up = [(c / 2 - xi * c, P.naca_half_thickness(xi, tc) * c) for xi in xs]
    lo = [(x, -t) for x, t in up[1:]]
    return up[::-1] + lo


def airfoil_y(c, tc, y, zc):
    return [Vector(x, y, zc + t) for x, t in naca_pts(c, tc)]


def airfoil_z(c, tc, z0, z1):
    return prism(naca_pts(c, tc), z0, z1)


def o_ring_grooves(z_list, r_in, r_bore):
    g = None
    for gz in z_list:
        s = cyl(r_bore + 1, gz - 1.4, gz + 1.4) - cyl(r_in - 2.4, gz - 2, gz + 2)
        g = s if g is None else g + s
    return g


# ======================================================================== casco
def hull_envelope():
    """Volume estanque exterior do casco (para a hidrostática)."""
    return prism(hexagon(APO, HU["corner"]), 0, H)


def hull_lower():
    """Segmento inferior: copo hexagonal com fundo integrado, sapatas das asas (coxas) com reforço a 61° e o macho
    da junta colada. Imprime-se de pé, fundo na mesa, sem suportes."""
    zs, lap, g = HU["split"], HU["lap"], HU["glue"]
    am = (APO + APO_I) / 2
    s = prism(hexagon(APO, HU["corner"]), 0, zs)
    s -= prism(hexagon(APO_I, HU["corner"] * 0.6), HU["floor"], zs + 1)
    s += prism(hexagon(am - g, HU["corner"] * 0.8), zs - 0.5, zs + lap) - prism(hexagon(APO_I, HU["corner"] * 0.6),
                                                                               zs - 1, zs + lap + 1)
    # passa-cascos M10 e insertos M5 no fundo
    for a in (45, 135, 225, 315):
        s -= cyl(5.1, -1, HU["floor"] + 1, HU["pen_r"] * math.cos(math.radians(a)), HU["pen_r"] * math.sin(math.radians(a)))
    for a in (90, 210, 330):
        s -= cyl(3.2, -1, 10, HU["ins_r"] * math.cos(math.radians(a)), HU["ins_r"] * math.sin(math.radians(a)))
    for sg in (1, -1):
        s += pad(sg)
    return s


def pad(sg):
    """Sapata NACA (raiz da asa) + reforço triangular. Mesma interface que a braçadeira do P02.1: ranhura da
    lingueta, 2 M5 verticais (insertos por baixo), encaixe de 22 mm da longarina CF Ø8, canal do cabo do motor."""
    c0 = W["c_root"] * mm
    y0 = APO - 2.0
    p = loft([[Vector(v.X, sg * v.Y, v.Z) for v in airfoil_y(c0, W["tc"], y0, ZW)],
              [Vector(v.X, sg * v.Y, v.Z) for v in airfoil_y(P.chord(Y_PAD / mm) * mm, W["tc"], Y_PAD, ZW)]])
    tri = [(PD["gusset_y0"], 0.0), (PD["gusset_y_foot"], 0.0), (PD["gusset_y_top"], ZW), (PD["gusset_y0"], ZW)]
    x_le, x_te = c0 / 2, -c0 / 2 * 0.97
    gw = Wire.make_polygon([Vector(x_te, sg * y, z) for y, z in tri], close=True)
    gus = Solid.extrude(Face(gw), Vector(x_le - x_te, 0, 0))
    p = p + gus
    y_in, y_out = sorted((sg * (APO + 0.5), sg * (Y_PAD + 1)))
    tt = W["tongue"][2] * mm / 2 + 0.2
    p -= box(TONGUE[0] - 0.3, TONGUE[1] + 0.3, y_in, y_out, ZW - tt, ZW + tt)
    for x in BOLTS_X:
        p -= cyl(M5 / 2, -1, ZW + 12, x, sg * Y_BOLT)
    p -= cyl_y(ROD / 2, *sorted((sg * (APO + 2), sg * (Y_PAD + 1))), SPAR_X, ZW)
    p -= cyl(CABLE_R, -1, ZW, SPAR_X, sg * (APO + 4))
    return p


def hull_upper():
    """Segmento superior: fêmea da junta, zona de vedação redonda Ø152 no topo, marcação gravada."""
    zs, lap, g = HU["split"], HU["lap"], HU["glue"]
    am = (APO + APO_I) / 2
    s = prism(hexagon(APO, HU["corner"]), zs + lap, H) - prism(hexagon(APO_I, HU["corner"] * 0.6), zs + lap - 1, H + 1)
    s += prism(hexagon(APO, HU["corner"]), zs, zs + lap + 0.5) - prism(hexagon(am + g, HU["corner"] * 0.8), zs - 1, zs + lap + 1)
    land = prism(hexagon(APO_I + 0.5, HU["corner"] * 0.6), H - HU["land"], H) - cyl(RI, H - HU["land"] - 1, H + 1)
    s += land
    return s - marking()


def marking(depth=0.6):
    """Marcação gravada (não em relevo): limpa a imprimir na vertical, não acumula sujidade. Na face de proa-bombordo,
    acima da linha de água."""
    n = Vector(math.cos(math.radians(30)), math.sin(math.radians(30)), 0)
    xd = Vector(-math.sin(math.radians(30)), math.cos(math.radians(30)), 0)
    txt = None
    for s, z, size in (("ORLA", H - 22, 13.0), ("P02.2 GYRINUS", H - 38, 6.0)):
        pl = Plane(origin=n * APO + Vector(0, 0, z), x_dir=xd, z_dir=n)
        t = extrude(pl * Text(s, font_size=size), amount=-depth)
        txt = t if txt is None else txt + t
    return txt


# ======================================================================== carapaça (élitros)
def carapace_outline(off=0.0):
    b, s, fx, hw = CA["bow"] - off, CA["stern"] - off, CA["flank_x"], CA["half_w"] - off
    return chamfered([(b, 0), (fx, hw), (-fx, hw), (-s, 0), (-fx, -hw), (fx, -hw)], CA["corner"])


def carapace_envelope():
    return loft([[Vector(x, y, H) for x, y in carapace_outline()],
                 [Vector(x, y, H + CA["t"] - CA["top_chamfer"]) for x, y in carapace_outline()],
                 [Vector(x, y, H + CA["t"]) for x, y in carapace_outline(CA["top_chamfer"])]])


def carapace():
    """Tampa solar facetada: aba hexagonal alongada, faceta de 45° no topo, 2 rebaixos solares separados pela sutura,
    bujão redondo com 2 O-rings (interface P02.1), cavidade interior, olho de proa para LED estanque."""
    ztop = H + CA["t"]
    c = carapace_envelope()
    c += cyl(RI - 0.1, H - CA["plug"], H + 0.01)
    c -= cyl(RI - 6, H - CA["plug"] - 1, H + CA["cavity_top"])
    c -= o_ring_grooves((H - 6, H - 13), RI - 0.1, RI)
    # 2 rebaixos solares (élitros) separados pela sutura
    rec = carapace_outline(CA["top_chamfer"] + CA["recess"])
    for sg in (1, -1):
        half = prism(rec, ztop - CA["recess_d"], ztop + 1) & box(-200, 200, *sorted((sg * CA["suture_w"] * 1.5, sg * 200)), ztop - 5, ztop + 2)
        c -= half
        c -= cyl(4.0, H + CA["cavity_top"] - 1, ztop, -20, sg * 22)          # saída dos fios de cada laminado
    c -= box(-200, 200, -CA["suture_w"] / 2, CA["suture_w"] / 2, ztop - CA["suture_d"], ztop + 1)
    c -= cyl_x(CA["eye_d"] / 2, 60, CA["bow"] + 5, 0, H + CA["eye_z"])       # olho de proa
    c -= cyl(MS["D"] / 2 + 0.15, ztop - MS["socket"], ztop + 1, MS["x"], 0)  # encaixe do mastro
    return c


def suture_strip():
    """Friso laranja de sinal (impresso à parte, colado na ranhura): único acento de cor, marca a proa."""
    ztop = H + CA["t"]
    s = box(-200, 200, -CA["suture_w"] / 2 + 0.15, CA["suture_w"] / 2 - 0.15, ztop - CA["suture_d"], ztop)
    return (s & carapace_envelope()) - box(-200, MS["x"] + MS["collar_apo"] / G.COS30 + 1, -5, 5, ztop - 5, ztop + 1)


# ======================================================================== mastro, bandeira e farol (ADR-P02-12)
ZTOP = H + CA["t"]
Z_MAST = ZTOP + MS["h"]


def mast_collar():
    """Base hexagonal impressa (a forma-mãe), colada sobre a sutura na popa da carapaça; chanfro de 45° no topo."""
    a, h, x = MS["collar_apo"], MS["collar_h"], MS["x"]
    sec = lambda ap, z: [Vector(px + x, py, z) for px, py in hexagon(ap)]   # noqa: E731
    c = loft([sec(a, ZTOP), sec(a, ZTOP + h - 3), sec(a - 3, ZTOP + h)])
    return c - cyl(MS["D"] / 2 + 0.15, ZTOP - 1, ZTOP + h + 1, x, 0)


def mast():
    z0 = ZTOP - MS["socket"]
    return cyl(MS["D"] / 2, z0, Z_MAST, MS["x"], 0) - cyl(MS["d"] / 2, z0 - 1, Z_MAST + 1, MS["x"], 0)


def flag_half(upper):
    """Meia bandeira rígida impressa: manga hexagonal que roda no mastro + placa para ré. A face y = −apo é plana
    (manga e placa à face): imprime deitada sem suportes. As duas metades colam-se topo a topo."""
    x, sa, t = MS["x"], MS["sleeve_apo"], MS["flag_t"]
    zt = Z_MAST - 10
    zm = zt - MS["flag_h"] / 2
    z0, z1 = (zm, zt) if upper else (zt - MS["flag_h"], zm)
    sleeve = Pos(x, 0, 0) * prism(hexagon(sa), z0, z1)
    plate = box(x - sa - MS["flag_w"], x - sa + 1, -sa, -sa + t, z0, z1)
    return (sleeve + plate) - cyl(MS["bore"] / 2, z0 - 1, z1 + 1, x, 0)


def beacon():
    return cyl(MS["beacon_D"] / 2, Z_MAST, Z_MAST + MS["beacon_h"], MS["x"], 0)


def beacon_lens():
    z = Z_MAST + MS["beacon_h"]
    r = MS["lens_D"] / 2
    return cyl(r, z, z + MS["lens_h"] - 4, MS["x"], 0) + Pos(MS["x"], 0, z + MS["lens_h"] - 4) * Solid.make_cone(r, r - 4, 4)


def solar_laminates():
    ztop = H + CA["t"]
    rec = carapace_outline(CA["top_chamfer"] + CA["recess"] + 0.5)
    lam = None
    for sg in (1, -1):
        h = prism(rec, ztop - CA["recess_d"], ztop - 0.4) & box(-200, 200, *sorted((sg * (CA["suture_w"] * 1.5 + 0.5), sg * 200)), ztop - 5, ztop)
        lam = h if lam is None else lam + h
    return lam


def eye_led():
    return cyl_x(CA["eye_d"] / 2 - 0.3, 75, CA["bow"] - 1.5, 0, H + CA["eye_z"])


# ======================================================================== esterno (placa sob o fundo + raiz da quilha)
def sternum():
    t = ST["t"]
    out = hexagon(APO, HU["corner"])
    s = prism(out, -t, 0)
    x_le, x_te = W["c_root"] * mm / 2, -W["c_root"] * mm / 2 * 0.97
    for sg in (1, -1):                                   # abas trapezoidais sob os reforços das asas
        tab = [(x_te, sg * 60), (x_le, sg * 60), (x_le - 8, sg * ST["tab_y"]), (x_te + 8, sg * ST["tab_y"])]
        s += prism(tab if sg > 0 else tab[::-1], -t, 0)
    for a in (45, 135, 225, 315):
        s -= cyl(11, -t - 1, 1, HU["pen_r"] * math.cos(math.radians(a)), HU["pen_r"] * math.sin(math.radians(a)))
    for a in (90, 210, 330):
        s -= cyl(M5 / 2, -t - 1, 1, HU["ins_r"] * math.cos(math.radians(a)), HU["ins_r"] * math.sin(math.radians(a)))
    # canais dos cabos dos motores: da descida no reforço da asa até à janela do passa-casco mais próximo
    for sg in (1, -1):
        x1, y1 = HU["pen_r"] * math.cos(math.radians(45)), sg * HU["pen_r"] * math.sin(math.radians(45))
        x0, y0 = SPAR_X, sg * (APO + 4)
        L = math.hypot(x1 - x0, y1 - y0)
        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        s -= Pos(x0, y0, -3.0) * Rot(0, 0, ang) * box(0, L, -2.5, 2.5, 0, 3.1)
        s -= cyl(CABLE_R, -t - 1, 1, x0, y0) & box(-300, 300, -300, 300, -3.1, 1)
    s += airfoil_z(KC, KT / KC, -t - 6, -t + 0.01)
    for xr in K["rod_x"]:
        s -= cyl(ROD / 2, -t - 6.1, -2, xr * mm)
    return s


# ======================================================================== asas, condutas, propulsores (comprados)
def wing(side):
    """Asa NACA amovível — geometria do P02.1 (as asas P02.1 e P02.2 são intermutáveis)."""
    secs = []
    for i in range(5):
        y = Y_PAD + (Y_TIP - Y_PAD) * i / 4
        secs.append(airfoil_y(P.chord(y / mm) * mm, W["tc"], y, ZW))
    w = Solid.loft([Wire.make_polygon(s, close=True) for s in secs], ruled=False)
    tt = W["tongue"][2] * mm / 2
    w += box(TONGUE[0], TONGUE[1], APO + 2.3, Y_PAD + 0.5, ZW - tt, ZW + tt)
    w -= cyl_y(ROD / 2, Y_PAD - 0.1, Y_TIP + 0.1, SPAR_X, ZW)
    for x in BOLTS_X:
        w -= cyl(M5 / 2, ZW - 8, ZW + 8, x, Y_BOLT)
    return w if side > 0 else w.mirror(Plane.XZ)


def duct(side):
    """Conduta impressa: exterior hexagonal (linguagem do casco), interior Ø50, entrada e saída chanfradas a 45°,
    3 braços do estator que seguram o propulsor comprado."""
    L = DUCT_L
    hx = hexagon(DU["apo"], DU["corner"])        # no plano y–z: vértices em cima/baixo, face plana virada para o corpo
    ring = Solid.extrude(Face(Wire.make_polygon([Vector(-L / 2, y, x) for x, y in hx], close=True)), Vector(L, 0, 0))
    ring -= cyl_x(DUCT_RI, -L / 2 - 1, L / 2 + 1, 0, 0)
    lip = DU["lip"]
    for x0, sgn in ((L / 2, 1), (-L / 2, -1)):
        cone = Solid.make_cone(DUCT_RI, DUCT_RI + lip + 0.01, lip + 0.01)
        cone = (Pos(x0 - sgn * lip, 0, 0) * Rot(0, 90, 0) * cone) if sgn > 0 else (Pos(x0 + lip, 0, 0) * Rot(0, -90, 0) * cone)
        ring -= cone
    rm = T["motor_D"] / 2 * mm
    hub = cyl_x(rm + 2.0, 4, 18, 0, 0)
    d = ring + hub
    for ang in (180.0, 60.0, -60.0):
        vane = Rot(ang, 0, 0) * box(5, 17, rm, DUCT_RI + 0.5, -1.2, 1.2)
        d += vane
    d -= cyl_x(rm + 0.2, 3, 19, 0, 0)
    d -= cyl_y(CABLE_R - 0.5, -DUCT_RI - 3, -rm + 1, 11, 0)
    d = Pos(0, YT, ZW) * d
    return d if side > 0 else d.mirror(Plane.XZ)


def thruster(side):
    """Envelope do propulsor comprado (motor selado + cone) — referência por escolher [classe P02.1]."""
    rm, Lm = T["motor_D"] / 2 * mm, T["motor_L"] * mm
    m = cyl_x(rm, -14, -14 + Lm, 0, 0)
    m += Pos(-14 + Lm, 0, 0) * Rot(0, 90, 0) * Solid.make_cone(rm, 4, 10)
    m = Pos(0, YT, ZW) * m
    return m if side > 0 else m.mirror(Plane.XZ)


def propeller(side):
    """Envelope da hélice comprada (3 pás Ø46) — só para visualização e verificação de folgas."""
    rp = T["prop_D"] / 2 * mm
    p = cyl_x(6.0, -26, -14, 0, 0)
    for k in range(3):
        blade = Rot(120 * k, 0, 0) * (Pos(-20, 0, 0) * Rot(0, 25 * side, 0) * box(-4.5, 4.5, 5, rp, -0.7, 0.7))
        p += blade
    p = Pos(0, YT, ZW) * p
    return p if side > 0 else p.mirror(Plane.XZ)


def spar(side):
    y0, y1 = APO + 2.3, Y_TIP
    s = cyl_y(K["rod_D"] / 2 * mm, y0, y1, SPAR_X, ZW) - cyl_y(W["spar_ID"] / 2 * mm, y0 - 1, y1 + 1, SPAR_X, ZW)
    return s if side > 0 else s.mirror(Plane.XZ)


# ======================================================================== quilha, gaiola, bolbo
def keel_fairing(z0, z1):
    s = airfoil_z(KC, KT / KC, z0, z1)
    for xr in K["rod_x"]:
        s -= cyl(ROD / 2, z0 - 1, z1 + 1, xr * mm)
    s -= cyl(2.6, z0 - 1, z1 + 1, SENS_CH_X)
    return s


def cage_outline():
    return chamfered([(KC / 2, 0), (KC / 2 - 25, K["cage_W"] * mm / 2), (-(KC / 2 - 25), K["cage_W"] * mm / 2),
                      (-KC / 2, 0), (-(KC / 2 - 25), -K["cage_W"] * mm / 2), (KC / 2 - 25, -K["cage_W"] * mm / 2)], 2.0)


def cage():
    """Gaiola de sensores — "olho inferior": pratos hexagonais com janelas em favo, 4 montantes hexagonais."""
    t = CG_["plate"]

    def plate(z0):
        pl = prism(cage_outline(), z0, z0 + t)
        cells = [(38, 14), (38, -14), (16, 22), (16, -22), (-8, 24), (-8, -24)]
        for x, y in cells:
            pl -= prism([(x + px, y + py) for px, py in hexagon(CG_["cell"] / 2 * G.COS30 * 1.0)], z0 - 1, z0 + t + 1)
        for xr in K["rod_x"]:
            pl -= cyl(ROD / 2, z0 - 1, z0 + t + 1, xr * mm)
        return pl
    c = plate(CAGE_Z1 - t) + plate(CAGE_Z0)
    W2 = K["cage_W"] * mm / 2
    for x, y in ((KC / 2 - 30, W2 - 7), (KC / 2 - 30, -(W2 - 7)), (-(KC / 2 - 30), W2 - 7), (-(KC / 2 - 30), -(W2 - 7))):
        c += prism([(x + px, y + py) for px, py in hexagon(CG_["post_apo"])], CAGE_Z0, CAGE_Z1)
    c += cyl(XD_D / 2 + 3, CAGE_Z0 + t, CAGE_Z0 + t + 4, XD_X) - cyl(XD_D / 2 + 0.3, CAGE_Z0, CAGE_Z1, XD_X)
    c -= cyl(2.6, CAGE_Z0 - 1, CAGE_Z1 + 1, SENS_CH_X)
    return c


def transducer():
    z = P.EQUIP[5][2] * mm
    return cyl(XD_D / 2, z - XD_H / 2, z + XD_H / 2, XD_X)


def sensors():
    z = P.EQUIP[6][2] * mm
    return cyl(8.0, z - 22, z + 22, 38, 12) + cyl(6.0, z - 12, z + 12, 38, -14)


def keel_rods(z_bot):
    r = None
    for xr in K["rod_x"]:
        t = cyl(K["rod_D"] / 2 * mm, z_bot, -2.0, xr * mm) - cyl(K["rod_d"] / 2 * mm, z_bot - 1, -1, xr * mm)
        r = t if r is None else r + t
    return r


def bulb_sections(L_mid, apo):
    """Secções (x, y–z) do bolbo: ponta de proa → corpo hexagonal → cauda. Hexágono com faces planas em cima e em
    baixo; as pontas afilam só por cima e pelos lados (fundo plano contínuo, como o abdómen do besouro)."""
    z_floor = Z_BULB - BU["apo"]

    def hx(x, a):
        zc = z_floor + a + (BU["apo"] - apo)
        return [Vector(x, px, zc + py) for px, py in hexagon(a, 0)]
    a_tip = BU["tip_apo"] * apo / BU["apo"]
    return [hx(L_mid / 2 + BU["nose"], a_tip), hx(L_mid / 2, apo), hx(-L_mid / 2, apo), hx(-L_mid / 2 - BU["tail"], a_tip)]


def bulb_shell(L_mid):
    """Bolbo de lastro IMPRESSO: casca ASA facetada (abdómen), cheia de granalha de aço + epóxi pela boca de
    enchimento; os 2 tubos da espinha entram em mangas de 20 mm embebidas no enchimento."""
    outer = loft(bulb_sections(L_mid, BU["apo"]))
    inner = loft(bulb_sections(L_mid - 2 * BU["wall"], BU["apo"] - BU["wall"]))
    s = outer - inner
    for xr in K["rod_x"]:
        s += cyl(ROD / 2 + 2.0, Z_BULB + BU["apo"] - BU["sleeve"], Z_BULB + BU["apo"], xr * mm)
        s -= cyl(ROD / 2, Z_BULB + BU["apo"] - BU["sleeve"] + 2, Z_BULB + BU["apo"] + 1, xr * mm)
    s -= cyl(8.0, Z_BULB + BU["apo"] - BU["wall"] - 1, Z_BULB + BU["apo"] + 1, -45.0)     # boca de enchimento
    return s


def bulb_half(L_mid, front):
    """O bolbo imprime-se em 2 metades de pé sobre a face de corte (≤ 205 mm de altura, pontas a ≤ 28° da vertical,
    sem suportes); coladas topo a topo e depois cheias: o enchimento de granalha + epóxi é o núcleo estrutural e a
    casca é cofragem perdida + carenagem."""
    b = bulb_shell(L_mid)
    return b & box(0, 400, -100, 100, -500, 0) if front else b & box(-400, 0, -100, 100, -500, 0)


def bulb_fill(L_mid):
    inner = loft(bulb_sections(L_mid - 2 * BU["wall"], BU["apo"] - BU["wall"]))
    for xr in K["rod_x"]:
        inner -= cyl(ROD / 2 + 2.0, Z_BULB + BU["apo"] - BU["sleeve"], Z_BULB + BU["apo"], xr * mm)
    return inner


def bulb_fill_volume_per_mm():
    a = (BU["apo"] - BU["wall"])
    return 2 * math.sqrt(3) * a ** 2       # área do hexágono interior (mm²)


def bulb_L_for_mass(m_fill_kg):
    """Comprimento do corpo do bolbo para uma massa de enchimento (inclui as pontas)."""
    a, A = BU["apo"] - BU["wall"], bulb_fill_volume_per_mm()
    k = (BU["tip_apo"] / BU["apo"])
    tips = (BU["nose"] + BU["tail"]) * A * (1 + k + k * k) / 3          # troncos de pirâmide
    v_needed = m_fill_kg / BU["rho_fill"] * 1e9
    del a
    L = max((v_needed - tips) / A + 2 * BU["wall"], 40.0)
    # a fórmula dos troncos é aproximada (fundo plano, chanfros): acerta-se pelo volume do próprio sólido de enchimento
    for _ in range(3):
        L += (v_needed - bulb_fill(L).volume) / A
    return L


# ======================================================================== montagem
KEEL_TOP = -ST["t"] - 6


def build(L_mid=170.0):
    """Peças: nome → (sólido, cor CMF, fabrico)."""
    z_rod_bot = Z_BULB + BU["apo"] - BU["sleeve"] + 2
    parts = {
        "casco_inferior": (hull_lower(), "grafite", "impresso maciço"),
        "casco_superior": (hull_upper(), "grafite", "impresso maciço"),
        "carapaca": (carapace(), "grafite", "impresso"),
        "friso_sutura": (suture_strip(), "sinal", "impresso"),
        "laminados_solares": (solar_laminates(), "solar", "comprado"),
        "olho_LED": (eye_led(), "sinal", "comprado"),
        "esterno": (sternum(), "preto", "impresso"),
        "asa_BB": (wing(+1), "preto", "impresso"),
        "asa_EB": (wing(-1), "preto", "impresso"),
        "longarina_CF_BB": (spar(+1), "carbono", "comprado"),
        "longarina_CF_EB": (spar(-1), "carbono", "comprado"),
        "conduta_BB": (duct(+1), "preto", "impresso"),
        "conduta_EB": (duct(-1), "preto", "impresso"),
        "propulsor_BB": (thruster(+1), "motor", "comprado"),
        "propulsor_EB": (thruster(-1), "motor", "comprado"),
        "helice_BB": (propeller(+1), "helice", "comprado"),
        "helice_EB": (propeller(-1), "helice", "comprado"),
        "quilha_segmento_superior": (keel_fairing(CAGE_Z1, KEEL_TOP), "preto", "impresso"),
        "gaiola_sensores": (cage(), "preto", "impresso"),
        "quilha_segmento_inferior": (keel_fairing(Z_BULB + BU["apo"] - 2, CAGE_Z0), "preto", "impresso"),
        "espinha_tubos_CF": (keel_rods(z_rod_bot), "carbono", "comprado"),
        "transdutor_envelope": (transducer(), "sensor", "comprado"),
        "sensores_envelope": (sensors(), "sensor", "comprado"),
        "bolbo_vante": (bulb_half(L_mid, True), "grafite", "impresso maciço"),
        "bolbo_re": (bulb_half(L_mid, False), "grafite", "impresso maciço"),
        "base_mastro": (mast_collar(), "preto", "impresso maciço"),
        "mastro_CF": (mast(), "carbono", "comprado"),
        "bandeira_laranja": (flag_half(True), "sinal", "impresso maciço"),
        "bandeira_branca": (flag_half(False), "branco", "impresso maciço"),
        "farol_LED": (beacon(), "farol", "comprado"),
        "farol_lente": (beacon_lens(), "sinal", "comprado"),
    }
    return parts


def apply_libre(parts, libre=None):
    """As mesmas peças com as cores de uma libré (G.LIBRES)."""
    over = G.LIBRES[libre or G.LIBRE]
    return {n: (s, over.get(n, col), fab) for n, (s, col, fab) in parts.items()}


EXPLODE = {
    "carapaca": (0, 0, 170), "friso_sutura": (0, 0, 200), "laminados_solares": (0, 0, 200), "olho_LED": (60, 0, 170),
    "casco_superior": (0, 0, 70),
    "asa_BB": (0, 120, 0), "asa_EB": (0, -120, 0), "longarina_CF_BB": (0, 120, 0), "longarina_CF_EB": (0, -120, 0),
    "conduta_BB": (0, 200, 0), "conduta_EB": (0, -200, 0), "propulsor_BB": (0, 200, 0), "propulsor_EB": (0, -200, 0),
    "helice_BB": (-60, 200, 0), "helice_EB": (-60, -200, 0),
    "esterno": (0, 0, -70), "quilha_segmento_superior": (0, 0, -120), "espinha_tubos_CF": (0, 0, -160),
    "gaiola_sensores": (0, 0, -200), "transdutor_envelope": (0, 0, -200), "sensores_envelope": (0, 0, -200),
    "quilha_segmento_inferior": (0, 0, -240), "bolbo_vante": (40, 0, -290), "bolbo_re": (-40, 0, -290),
    "base_mastro": (0, 0, 230), "mastro_CF": (0, 0, 290), "bandeira_laranja": (-50, 0, 340), "bandeira_branca": (-50, 0, 310),
    "farol_LED": (0, 0, 370), "farol_lente": (0, 0, 390),
}

PRINT_ORIENT = {  # (eixo, ângulo): camadas no plano de maior esforço, superfícies visíveis sem marcas de suporte
    "carapaca": ((1, 0, 0), 180),           # topo na mesa: a faceta de 45° e os rebaixos saem limpos
    "friso_sutura": ((1, 0, 0), 0),
    "esterno": ((1, 0, 0), 180),            # face de encosto ao fundo na mesa, raiz da quilha para cima
    "quilha_segmento_superior": ((1, 0, 0), 90), "quilha_segmento_inferior": ((1, 0, 0), 90),
    "conduta_BB": ((0, 1, 0), 90), "conduta_EB": ((0, 1, 0), 90),
    "asa_BB": ((1, 0, 0), 0), "asa_EB": ((1, 0, 0), 0),
    "bolbo_vante": ((0, 1, 0), -90),        # de pé sobre a face de corte: pirâmide para cima, sem suportes
    "bolbo_re": ((0, 1, 0), 90),
    "bandeira_laranja": ((1, 0, 0), 90), "bandeira_branca": ((1, 0, 0), 90),   # face plana na mesa
}


def colored(shape, name, cmf):
    shape.label = name
    shape.color = Color(*G.CMF[cmf][0])
    return shape


def assembly(parts, offsets=None):
    ch = []
    for n, (s, col, _) in parts.items():
        o = (offsets or {}).get(n, (0, 0, 0))
        ch.append(colored(Pos(*o) * s, n, col))
    return Compound(children=ch, label="ORLA_P02_2_GYRINUS")


def print_pose(n, s):
    if n in PRINT_ORIENT:
        ax, ang = PRINT_ORIENT[n]
        s = s.rotate(Axis((0, 0, 0), ax), ang)
    bb = s.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * s


PLATES = {  # agrupamento por mesa de impressão (≥ 220 × 220 mm)
    "1_casco_inferior": ["casco_inferior"],
    "2_casco_superior": ["casco_superior"],
    "3_carapaca": ["carapaca", "friso_sutura"],
    "4_asas_condutas": ["asa_BB", "asa_EB", "conduta_BB", "conduta_EB"],
    "5_quilha_esterno": ["esterno", "quilha_segmento_superior", "quilha_segmento_inferior", "gaiola_sensores"],
    "6_bolbo": ["bolbo_vante", "bolbo_re"],
    "7_mastro_bandeira": ["base_mastro", "bandeira_laranja", "bandeira_branca"],
}


def export_print(parts):
    os.makedirs(PRINT_DIR, exist_ok=True)
    for f in os.listdir(PRINT_DIR):                      # sem ficheiros antigos de peças que deixaram de existir
        if f.endswith((".stl", ".step", ".3mf")):
            os.remove(os.path.join(PRINT_DIR, f))
    info = {}
    for n, (s, col, fab) in parts.items():
        if not fab.startswith("impresso"):
            continue
        sp = print_pose(n, s)
        export_stl(sp, os.path.join(PRINT_DIR, f"{n}.stl"), tolerance=0.03, angular_tolerance=0.15)
        export_step(s, os.path.join(PRINT_DIR, f"{n}.step"))
        bb = sp.bounding_box()
        info[n] = dict(vol=s.volume / 1e3, bb=(bb.size.X, bb.size.Y, bb.size.Z), fab=fab, col=col)
    for plate, names in PLATES.items():
        m = Mesher()
        x = 0.0
        for n in names:
            sp = print_pose(n, parts[n][0])
            bb = sp.bounding_box()
            sp = Pos(x - bb.min.X, 0, 0) * sp
            x += bb.size.X + 8
            m.add_shape(colored(sp, n, parts[n][1]), linear_deflection=0.05, angular_deflection=0.3)
        m.write(os.path.join(PRINT_DIR, f"GYRINUS_placa_{plate}.3mf"))
    return info


FACETED = ("casco", "carapaca", "esterno", "conduta", "bolbo", "gaiola", "friso", "base_mastro")


def write_cmf(parts, base, path=os.path.join(os.path.dirname(HERE), "render", "cmf.json")):
    """Mapa peça → material PBR (rugosidade, metalicidade) para o estúdio de render, a partir da tabela CMF; guarda
    também a cor de base de cada peça e as librés, para o pitch trocar de cores."""
    import json
    spec = {}
    for n, (_, col, _) in parts.items():
        _, rough, metal, _ = G.CMF[col]
        d = dict(cmf=col, base=base[n][1], rough=rough, metal=metal, edges=n.startswith(FACETED))
        if col == "solar":
            d["clearcoat"] = 1.0
        if col == "sinal" and n != "bandeira_laranja":
            d["emissive"] = 0.25
        spec[n] = d
    with open(path, "w") as f:
        json.dump({"parts": spec, "libre": G.LIBRE, "libres": G.LIBRES,
                   "cmf": {k: dict(rgb=v[0], rough=v[1], metal=v[2]) for k, v in G.CMF.items()}}, f, indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lastro", type=float, default=None, help="massa de enchimento do bolbo (kg)")
    ap.add_argument("--sem-impressao", action="store_true")
    a = ap.parse_args()
    if a.lastro is None:
        sys.path.insert(0, os.path.dirname(HERE))
        import gyrinus_hidro as HY
        a.lastro = HY.solve()["m_fill"]
    L_mid = bulb_L_for_mass(a.lastro)
    base = build(L_mid)
    parts = apply_libre(base)                          # cores da libré de referência (G.LIBRE)
    for n, (s, _, _) in parts.items():
        if not s.is_valid:
            print("AVISO: sólido inválido:", n)
    os.makedirs(OUT, exist_ok=True)
    asm = assembly(parts)
    export_step(asm, os.path.join(OUT, "GYRINUS_conjunto.step"))
    export_gltf(asm, os.path.join(OUT, "GYRINUS_conjunto.glb"), binary=True, linear_deflection=0.05, angular_deflection=0.2)
    export_gltf(assembly(parts, EXPLODE), os.path.join(OUT, "GYRINUS_explodida.glb"), binary=True,
                linear_deflection=0.05, angular_deflection=0.2)
    write_cmf(parts, base)
    info = {} if a.sem_impressao else export_print(parts)
    bb = asm.bounding_box()
    print(f"Enchimento do bolbo {a.lastro:.3f} kg → corpo hexagonal de {L_mid:.0f} mm")
    print(f"Caixa envolvente do conjunto: {bb.size.X:.0f} × {bb.size.Y:.0f} × {bb.size.Z:.0f} mm")
    print("| Peça | Fabrico | Volume (cm³) | Caixa na mesa (mm) |")
    print("|---|---|---:|---|")
    for n, d in info.items():
        print(f"| {n} | {d['fab']} | {d['vol']:.1f} | {d['bb'][0]:.0f} × {d['bb'][1]:.0f} × {d['bb'][2]:.0f} |")


if __name__ == "__main__":
    main()
