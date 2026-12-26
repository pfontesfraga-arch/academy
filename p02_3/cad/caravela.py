#!/usr/bin/env python3
"""ORLA P02.3 CARAVELA — modelo CAD paramétrico em build123d (OpenCascade), código aberto.

Lê a forma de p02_3/caravela_params.py e a função (propulsores, asas, quilha) de p02/p02_params.py.
Gera em p02_3/out/:
  * CARAVELA_conjunto.step / .glb      — montagem com cores CMF (STEP abre com cores no FreeCAD)
  * CARAVELA_explodida.glb             — vista explodida
  * impressao/<peça>.stl e .step      — peças impressas na orientação de impressão
  * impressao/CARAVELA_placa_*.3mf     — peças agrupadas por mesa (3MF, formato dos slicers abertos)
Uso: python p02_3/cad/caravela.py [--lastro KG]   (sem --lastro, resolve-o pela hidrostática do próprio CAD)
SPDX-License-Identifier: CERN-OHL-W-2.0
"""
import argparse
import math
import os
import sys

from build123d import (Axis, Color, Compound, Edge, Plane, Pos, Rot, Solid, Text, Vector, Wire, Face, Mesher,
                       export_gltf, export_step, export_stl, extrude)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import caravela_params as G  # noqa: E402

P = G.P
OUT = os.path.join(os.path.dirname(HERE), "out")
PRINT_DIR = os.path.join(OUT, "impressao")

mm = 1000.0
HU, CA, PD, DU, ST, CG_, BU, MS, CREST = G.HULL, G.CARAPACE, G.PAD, G.DUCT, G.STERNUM, G.CAGE, G.BULB, G.MAST, G.CREST
FL, RB = G.FLOAT, G.RIBS
T, W, K = P.THR, P.WING, P.KEEL
H = HU["H"]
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
    """Hexágono (células da gaiola, mangas da bandeira): vértices em ±x, faces planas em ±y."""
    r = apo / G.COS30
    pts = [(r * math.cos(math.radians(60 * i)), r * math.sin(math.radians(60 * i))) for i in range(6)]
    return chamfered(pts, corner) if corner else pts


def prism(pts, z0, z1):
    """Prisma vertical de um contorno poligonal (x, y) entre z0 e z1."""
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


# ======================================================================== planta em ovo (curvas suaves, B-spline)
NPLAN = 96


bulge = G.hull_scale                        # escala da secção com a altura (perfil de flutuador)


def plan_point(t, sc=1.0):
    """Ponto e normal exterior da planta no parâmetro t: meia-elipse de proa (bow × b) + meio círculo de popa."""
    c, s = math.cos(t), math.sin(t)
    a = HU["bow"] if c >= 0 else HU["stern"]
    p = (a * c * sc, HU["b"] * s * sc)
    nx, ny = HU["b"] * c, a * s
    L = math.hypot(nx, ny)
    return p, (nx / L, ny / L)


def plan(off=0.0, sc=1.0, n=NPLAN):
    """Contorno da planta escalado e deslocado para dentro de `off` mm (off < 0: para fora)."""
    out = []
    for i in range(n):
        (x, y), (nx, ny) = plan_point(2 * math.pi * i / n, sc)
        out.append((x - nx * off, y - ny * off))
    return out


def plan_wire(off=0.0, sc=1.0, z=0.0):
    return Wire([Edge.make_spline([Vector(x, y, z) for x, y in plan(off, sc)], periodic=True)])


def plan_prism(off, z0, z1, sc=1.0):
    return Solid.extrude(Face(plan_wire(off, sc, z0)), Vector(0, 0, z1 - z0))


def hatch_hw(x):
    """Meia-largura da tampa-painel (rev. C) em x: planta do casco exterior 18 mm para dentro, fechada nas pontas."""
    xa, xb = CA["x_ends"]
    xc, a = (xa + xb) / 2, (xb - xa) / 2
    u = min(1.0, abs(x - xc) / a)
    return max(0.0, G.float_hw(x) - CA["inset"]) * (1.0 - u ** CA["sq"]) ** (1.0 / CA["sq"])


def hatch_outline(off=0.0, n=72):
    xa, xb = CA["x_ends"]
    xc, a = (xa + xb) / 2, (xb - xa) / 2
    xs = [xc - a * math.cos(math.pi * i / n) for i in range(n + 1)]
    pts = [(x, hatch_hw(x)) for x in xs] + [(x, -hatch_hw(x)) for x in reversed(xs[1:-1])]
    if off == 0.0:
        return pts
    m = len(pts)
    out = []
    for i in range(m):
        (x0, y0), (x1, y1) = pts[i - 1], pts[(i + 1) % m]
        tx, ty = x1 - x0, y1 - y0
        L = math.hypot(tx, ty) or 1.0
        nx, ny = ty / L, -tx / L                    # normal exterior (contorno no sentido horário visto de cima)
        out.append((pts[i][0] - nx * off, pts[i][1] - ny * off))
    return out


def hatch_wire(off=0.0, z=0.0):
    return Wire([Edge.make_spline([Vector(x, y, z) for x, y in hatch_outline(off)], periodic=True)])


def hatch_prism(off, z0, z1):
    return Solid.extrude(Face(hatch_wire(off, z0)), Vector(0, 0, z1 - z0))


def hull_loft(off, zs):
    """Sólido do casco (ou da sua cavidade, com off = parede) entre as cotas zs, com o perfil de flutuador."""
    return Solid.loft([plan_wire(off, bulge(z), z) for z in zs], ruled=False)


def stations(z0, z1, n=4):
    return [z0 + (z1 - z0) * i / (n - 1) for i in range(n)]


# ======================================================================== casco
APO = HU["b"]                               # meia-largura nas raízes das asas (como o apótema do P02.2)


def hull_envelope():
    """Volume estanque exterior do casco (para a hidrostática)."""
    return hull_loft(0.0, stations(0, H, 9))


def hull_lower():
    """Segmento inferior: copo em ovo com fundo integrado, sapatas das asas com reforço a 61° e o macho da junta
    colada. Imprime-se de pé, fundo na mesa, sem suportes (a parede abre < 5° com a vertical)."""
    zs, lap, g, wl = HU["split"], HU["lap"], HU["glue"], HU["wall"]
    s = hull_loft(0.0, stations(0, zs, 5))
    s -= hull_loft(wl, stations(HU["floor"], zs + 1, 5))
    sc = bulge(zs)
    # macho da junta: 0,8 mm mais para dentro do que a parede (evita superfícies coincidentes com a cavidade em loft)
    s += plan_prism(wl / 2 + g, zs - 0.5, zs + lap, sc) - plan_prism(wl + 0.8, zs - 1, zs + lap + 1, sc)
    for a in (45, 135, 225, 315):                        # passa-cascos M10 e insertos M5 no fundo
        s -= cyl(5.1, -1, HU["floor"] + 1, HU["pen_r"] * math.cos(math.radians(a)), HU["pen_r"] * math.sin(math.radians(a)))
    for a in (90, 210, 330):
        s -= cyl(3.2, -1, 10, HU["ins_r"] * math.cos(math.radians(a)), HU["ins_r"] * math.sin(math.radians(a)))
    for sg in (1, -1):
        s += pad(sg)
    return s + ribs(RB["z"][0][0], zs - 0.2) if RB["n"] else s


def _rib_h(z):
    """Altura da nervura à cota z: sobe do fundo, mantém-se, e morre antes da base do balão."""
    (a0, a1), (b0, b1) = RB["z"]
    if z <= a1:
        u = (z - a0) / (a1 - a0)
    elif z >= b0:
        u = (b1 - z) / (b1 - b0)
    else:
        u = 1.0
    u = max(0.0, min(1.0, u))
    return 0.3 + (RB["h"] - 0.3) * (0.5 - 0.5 * math.cos(math.pi * u))


def ribs(z0, z1):
    """Nervuras verticais do casco submerso (os braços da Rhizostoma): 8 tiras de 8 mm que saem 3 mm da parede,
    afinadas nas pontas; a face interior fica 1 mm dentro da parede (sem superfícies coincidentes)."""
    if RB["n"] == 0:                                   # rev. C: casco liso
        return Solid()
    (a0, a1), (b0, b1) = RB["z"]
    marks = (a0 + 8, a0 + 16, a0 + 24, a1, b0, b0 + 9, b0 + 18, b0 + 27, *range(int(a1) + 20, int(b0), 20))
    zs = sorted({z0, z1, *[z for z in marks if z0 + 2 < z < z1 - 2]})
    # loft regrado: com espessura variável o loft suave do OCC ondula; estações a ≤ 20 mm seguem o bojo do casco
    out_ = Solid.loft([plan_wire(-_rib_h(z), bulge(z), z) for z in zs], ruled=True)
    shell = out_ - hull_loft(1.0, [zs[0] - 1] + zs[1:-1] + [zs[-1] + 1])
    wedges = None
    for i in range(RB["n"]):
        w = Rot(0, 0, RB["a0"] + 360.0 * i / RB["n"]) * box(0, 220, -RB["w"] / 2, RB["w"] / 2, z0 - 1, z1 + 1)
        wedges = w if wedges is None else wedges + w
    return shell & wedges


def pad(sg):
    """Sapata NACA (raiz da asa) + reforço triangular. Interface P02.1/P02.2: ranhura da lingueta, 2 M5 verticais,
    encaixe de 22 mm da longarina CF Ø8, canal do cabo do motor."""
    c0 = W["c_root"] * mm
    y0 = HU["b"] * bulge(ZW) - 2.0                     # a sapata nasce 2 mm dentro da parede, à cota das asas
    p = loft([[Vector(v.X, sg * v.Y, v.Z) for v in airfoil_y(c0, W["tc"], y0, ZW)],
              [Vector(v.X, sg * v.Y, v.Z) for v in airfoil_y(P.chord(Y_PAD / mm) * mm, W["tc"], Y_PAD, ZW)]])
    tri = [(PD["gusset_y0"], 0.0), (PD["gusset_y_foot"], 0.0), (PD["gusset_y_top"], ZW), (PD["gusset_y0"], ZW)]
    x_le, x_te = c0 / 2, -c0 / 2 * 0.97
    gw = Wire.make_polygon([Vector(x_te, sg * y, z) for y, z in tri], close=True)
    p = p + Solid.extrude(Face(gw), Vector(x_le - x_te, 0, 0))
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
    zs, lap, g, wl = HU["split"], HU["lap"], HU["glue"], HU["wall"]
    sc = bulge(zs)
    s = hull_loft(0.0, stations(zs, H, 5)) - hull_loft(wl, stations(zs + lap - 1, H + 1, 5))
    s -= plan_prism(wl / 2 - g, zs - 1, zs + lap + 0.5, sc)          # fêmea da junta (o macho é vertical)
    s += plan_prism(wl - 0.5, H - HU["land"], H) - cyl(RI, H - HU["land"] - 1, H + 1)
    return s + ribs(zs + 0.2, RB["z"][1][1]) if RB["n"] else s


def marking(depth=0.6):
    """Marcação "ORLA" gravada 0,6 mm nas duas faces planas da crista, junto ao mastro (lê-se de bombordo e de
    estibordo; gravar na parede curva do casco deixaria letras com profundidade desigual)."""
    w = CREST["w"]
    txt = None
    for sg in (1, -1):
        pl = Plane(origin=Vector(-104.0, sg * w / 2, 424.0), x_dir=Vector(-sg, 0, 0), z_dir=Vector(0, sg, 0))
        t = extrude(pl * Text("ORLA", font_size=11.0), amount=-depth)
        txt = t if txt is None else txt + t
    return txt


# ======================================================================== tampa (o balão) e crista
ZTOP = H + CA["t"]
_SH_PHI = (0.0, 15.0, 30.0, 45.0)


def _shoulder():
    """(recuo, cota) da borda superior da tampa: vertical → 45° com raio `shoulder` (imprime de cabeça para baixo)."""
    r = CA["shoulder"]
    rise = r * math.sin(math.radians(45))
    z0 = ZTOP - rise
    return [(r * (1 - math.cos(math.radians(f))), z0 + r * math.sin(math.radians(f))) for f in _SH_PHI]


TOP_INSET = _shoulder()[-1][0]              # recuo do topo plano em relação ao contorno da tampa


def carapace_envelope():
    sh = _shoulder()
    base = hatch_prism(0.0, H, sh[0][1])
    top = Solid.loft([hatch_wire(d, z) for d, z in sh], ruled=False)
    return base + top


def carapace():
    """Tampa solar almofadada: aba de 7 mm, ombro curvo, 2 rebaixos solares separados pela ranhura da crista, bujão
    redondo com 2 O-rings (interface P02.1), cavidade interior, olho de proa, encaixe do mastro."""
    c = carapace_envelope()
    c += cyl(RI - 0.1, H - CA["plug"], H + 0.01)
    c -= cyl(RI - 6, H - CA["plug"] - 1, H + CA["cavity_top"])
    c -= o_ring_grooves((H - 6, H - 13), RI - 0.1, RI)
    gap = CREST["w"] / 2 + 3.0
    x_aft = CREST["le_root"] + 6.0
    rec = hatch_prism(TOP_INSET + CA["recess"], ZTOP - CA["recess_d"], ZTOP + 1)
    for sg in (1, -1):
        c -= rec & box(x_aft, 300, *sorted((sg * gap, sg * 300)), ZTOP - 5, ZTOP + 2)
        c -= cyl(4.0, H + CA["cavity_top"] - 1, ZTOP, -10, sg * 22)          # saída dos fios de cada laminado
    c -= blade_xz(CAP_X[0] - 1, CAP_X[1] + 1, lambda x: cap_z(x) + 1.5, crest_bottom, CREST["w"] + 0.3)  # ranhura
    c -= mast_tube(MS["D"] / 2 + 0.15, extra=4.0)                           # encaixe do tubo da barbatana
    for y in EYE_Y:                                       # 2 olhos de proa, um de cada lado da crista
        c -= cyl_x(CA["eye_d"] / 2, 60, CA["x_ends"][1] + 5, y, H + CA["eye_z"])
    return c


CAP_X = CA["x_ends"]                        # extremos da tampa na linha central
EYE_Y = (22.0, -22.0)


def cap_z(x):
    """Cota do topo da tampa na linha central (topo plano + ombro curvo nas pontas)."""
    r = CA["shoulder"]
    d = min(x - CAP_X[0], CAP_X[1] - x)
    if d >= TOP_INSET:
        return ZTOP
    d = max(d, 0.0)
    phi = math.acos(max(-1.0, min(1.0, 1 - d / r)))
    return ZTOP - r * math.sin(math.radians(45)) + r * math.sin(phi)


def crest_bottom(x):
    return max(cap_z(x) - CREST["seat"], H + 0.3)


def blade_xz(x0, x1, ztop, zbot, w, n=None):
    """Lâmina vertical de espessura w (centrada em y = 0) entre as curvas zbot(x) e ztop(x), x de x0 a x1."""
    n = n or max(8, int(abs(x1 - x0) / 1.5))
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    pts = [(x, zbot(x)) for x in xs] + [(x, ztop(x)) for x in reversed(xs)]
    face = Face(Wire.make_polygon([Vector(x, -w / 2, z) for x, z in pts], close=True))
    return Solid.extrude(face, Vector(0, w, 0))


def fin_bottom(x):
    """Rebordo inferior da barbatana: assenta na ranhura da tampa; a ré da tampa sobe em balanço sobre o convés;
    na ponta é o bordo de fuga."""
    c = CREST
    (xr, zr), (xt, zt) = c["te_root"], c["te_tip"]
    if x >= CAP_X[0]:
        return crest_bottom(x)
    if x >= xr:
        return ZTOP + (zr - ZTOP) * (CAP_X[0] - x) / (CAP_X[0] - xr)
    return zr + (zt - zr) * (xr - x) / (xr - xt)


def mast_tube(r, extra=0.0):
    """Cilindro ao longo do eixo do tubo de carbono (inclinado, por dentro da barbatana)."""
    (x0, z0), (x1, z1) = MS["base"], MS["top"]
    d = Vector(x1 - x0, 0, z1 - z0)
    L = d.length
    u = d.normalized()
    o = Vector(x0, 0, z0) - u * extra
    return Solid.make_cylinder(r, L + 2 * extra, Plane(origin=o, x_dir=Vector(u.Z, 0, -u.X), z_dir=u))


def crest():
    """Espinha + barbatana dorsal (rev. C): lâmina de 10 mm. A espinha corre entre os 2 laminados; atrás deles sobe a
    barbatana varrida para ré, com a parte de ré em balanço sobre o convés. Leva o tubo de carbono do farol por dentro.
    Imprime-se deitada (face na mesa), sem suportes. Colada na ranhura da tampa; sai com a tampa."""
    x0 = CREST["te_tip"][0]
    blade = blade_xz(x0, CAP_X[1], G.crest_z, fin_bottom, CREST["w"], n=260)
    return blade - mast_tube(MS["D"] / 2 + 0.15, extra=1.0) - marking()


def fin_range(front=True):
    """Extensão em x da espinha de proa sobre o convés do casco exterior (até ter ≥ 1 mm)."""
    x0 = x = CAP_X[1] + 0.6
    while G.crest_z(x + 1.0) - G.float_zt(x + 1.0) >= 1.0 and x + 1.0 < G.stem_x(G.float_zt(x)) - 6:
        x += 1.0
    return x0, x


def crest_fin(front=True):
    """Espinha de proa: continua a linha da barbatana pelo convés até à roda. Impressa deitada."""
    x0, x1 = fin_range()
    return blade_xz(x0, x1, G.crest_z, lambda x: G.float_zt(x) - CREST["seat"], CREST["w"])


# ======================================================================== casco exterior (rev. C): linhas tensas
def float_section(x):
    """Secção na estação x: base plana, flanco que recolhe até ao vinco vivo, flanco acima do vinco com 6 mm de
    recolhimento, borda do convés arredondada e convés abaulado. 4 arestas: base, 2 flancos inferiores retos e um
    spline do vinco de bombordo ao de estibordo (o vinco fica vivo)."""
    hw, zb, zc, ze, zt = G.float_hw(x), G.float_zu(x), G.float_zc(x), G.float_ze(x), G.float_zt(x)
    k = min(1.0, hw / 70.0)                              # à proa tudo encolhe em proporção (sem quebras no loft)
    tuck = FL["tuck"] * k * min(1.0, (zc - zb) / (zc - FL["z_base"]))
    yb = hw - tuck
    tm = FL["tumble"] * k
    yd = hw - tm
    r = min(10.0 * k, zt - ze)
    half = [(hw, zc), (hw - tm * 0.55, zc + (ze - zc) * 0.55), (yd, ze), (yd - r * 0.45, ze + r * 0.55),
            (yd - r, ze + r * 0.85), (yd * 0.55, zt - (zt - ze) * 0.12), (yd * 0.22, zt - 0.4)]
    pts = half + [(0.0, zt)] + [(-y, z) for y, z in reversed(half)]
    upper = Edge.make_spline([Vector(x, y, z) for y, z in pts])
    return Wire([Edge.make_line(Vector(x, -yb, zb), Vector(x, yb, zb)),
                 Edge.make_line(Vector(x, yb, zb), Vector(x, hw, zc)), upper,
                 Edge.make_line(Vector(x, -hw, zc), Vector(x, -yb, zb))])


FLOAT_X = (-176.0, -172.0, -164.0, -150.0, -125.0, -95.0, -60.0, -10.0, 30.0, 70.0, 100.0, 125.0, 150.0, 175.0,
           200.0, 218.0, 228.0)
_FLOAT = {}


def float_solid():
    """Envelope do casco exterior (loft pelas secções; o painel de popa é a face plana da 1.ª secção)."""
    if "s" not in _FLOAT:
        loft_ = Solid.loft([float_section(x) for x in FLOAT_X], ruled=False)
        keep = [(-400.0, 0.0), (G.stem_x(0.0), 0.0), (G.stem_x(400.0), 400.0), (-400.0, 400.0)]
        cut = Solid.extrude(Face(Wire.make_polygon([Vector(x, -300, z) for x, z in keep], close=True)), Vector(0, 600, 0))
        _FLOAT["s"] = loft_ & cut                        # roda em cinzel
    return _FLOAT["s"]


def float_hole():
    return hull_loft(-FL["glue"], stations(FL["z_base"] - 4, H + 2, 6))


def balao(front):
    """Metade de proa ou de popa do casco exterior: abraça o topo do casco estanque (desliza ao longo de x a partir
    do corte em x = 0), poço da tampa, ranhura da espinha de proa. Colada ao casco e à outra metade."""
    b = float_solid() - float_hole() - hatch_prism(-FL["well"], H - 0.5, H + 120)   # poço da tampa
    b = b & (box(0, 400, -200, 200, 0, 500) if front else box(-400, 0, -200, 200, 0, 500))
    if front:
        x0, x1 = fin_range()
        b -= blade_xz(x0 - 0.3, x1 + 0.3, lambda x: G.float_zt(x) + 1.5, lambda x: G.float_zt(x) - CREST["seat"],
                      CREST["w"] + 0.3)
    return b


# ======================================================================== tubo de carbono e farol (na ponta da barbatana)
def mast():
    return mast_tube(MS["D"] / 2) - mast_tube(MS["d"] / 2, extra=1.0)


def beacon():
    x, z = MS["top"]
    return cyl(MS["beacon_D"] / 2, z, z + MS["beacon_h"], x, 0)


def beacon_lens():
    x, z0 = MS["top"]
    z = z0 + MS["beacon_h"]
    r = MS["lens_D"] / 2
    return cyl(r, z, z + MS["lens_h"] - 4, x, 0) + Pos(x, 0, z + MS["lens_h"] - 4) * Solid.make_cone(r, r - 4, 4)


def solar_laminates():
    gap = CREST["w"] / 2 + 3.5
    x_aft = CREST["le_root"] + 6.5
    rec = hatch_prism(TOP_INSET + CA["recess"] + 0.5, ZTOP - CA["recess_d"], ZTOP - 0.4)
    lam = None
    for sg in (1, -1):
        h = rec & box(x_aft, 300, *sorted((sg * gap, sg * 300)), ZTOP - 5, ZTOP)
        lam = h if lam is None else lam + h
    return lam


def eye_led():
    xe = CA["x_ends"][1] - 6.0
    return sum((cyl_x(CA["eye_d"] / 2 - 0.3, 75, xe, y, H + CA["eye_z"]) for y in EYE_Y[1:]),
               cyl_x(CA["eye_d"] / 2 - 0.3, 75, xe, EYE_Y[0], H + CA["eye_z"]))


# ======================================================================== esterno (placa sob o fundo + raiz da quilha)
def sternum():
    t = ST["t"]
    s = plan_prism(0.0, -t, 0, bulge(0.0))
    x_le, x_te = W["c_root"] * mm / 2, -W["c_root"] * mm / 2 * 0.97
    for sg in (1, -1):                                   # abas trapezoidais sob os reforços das asas
        tab = [(x_te, sg * 60), (x_le, sg * 60), (x_le - 8, sg * ST["tab_y"]), (x_te + 8, sg * ST["tab_y"])]
        s += prism(tab if sg > 0 else tab[::-1], -t, 0)
    for a in (45, 135, 225, 315):
        s -= cyl(11, -t - 1, 1, HU["pen_r"] * math.cos(math.radians(a)), HU["pen_r"] * math.sin(math.radians(a)))
    for a in (90, 210, 330):
        s -= cyl(M5 / 2, -t - 1, 1, HU["ins_r"] * math.cos(math.radians(a)), HU["ins_r"] * math.sin(math.radians(a)))
    for sg in (1, -1):                                   # canais dos cabos dos motores até ao passa-casco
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
    """Asa NACA amovível — geometria do P02.1 (as asas P02.1, P02.2 e P02.3 são intermutáveis)."""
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
    """Conduta impressa redonda: exterior Ø58, interior Ø50, entrada e saída chanfradas a 45°, 3 braços do estator
    que seguram o propulsor comprado."""
    L = DUCT_L
    ring = cyl_x(DU["R"], -L / 2, L / 2, 0, 0) - cyl_x(DUCT_RI, -L / 2 - 1, L / 2 + 1, 0, 0)
    lip = DU["lip"]
    for x0, sgn in ((L / 2, 1), (-L / 2, -1)):
        cone = Solid.make_cone(DUCT_RI, DUCT_RI + lip + 0.01, lip + 0.01)
        cone = (Pos(x0 - sgn * lip, 0, 0) * Rot(0, 90, 0) * cone) if sgn > 0 else (Pos(x0 + lip, 0, 0) * Rot(0, -90, 0) * cone)
        ring -= cone
    rm = T["motor_D"] / 2 * mm
    d = ring + cyl_x(rm + 2.0, 4, 18, 0, 0)
    for ang in (180.0, 60.0, -60.0):
        d += Rot(ang, 0, 0) * box(5, 17, rm, DUCT_RI + 0.5, -1.2, 1.2)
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
        p += Rot(120 * k, 0, 0) * (Pos(-20, 0, 0) * Rot(0, 25 * side, 0) * box(-4.5, 4.5, 5, rp, -0.7, 0.7))
    p = Pos(0, YT, ZW) * p
    return p if side > 0 else p.mirror(Plane.XZ)


def spar(side):
    y0, y1 = APO + 2.3, Y_TIP
    s = cyl_y(K["rod_D"] / 2 * mm, y0, y1, SPAR_X, ZW) - cyl_y(W["spar_ID"] / 2 * mm, y0 - 1, y1 + 1, SPAR_X, ZW)
    return s if side > 0 else s.mirror(Plane.XZ)


# ======================================================================== quilha, gaiola (os tentáculos), bolbo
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
    """Gaiola de sensores: pratos com janelas em favo, 4 montantes (o favo fica como marca de tecnologia)."""
    t = CG_["plate"]

    def plate(z0):
        pl = prism(cage_outline(), z0, z0 + t)
        for x, y in [(38, 14), (38, -14), (16, 22), (16, -22), (-8, 24), (-8, -24)]:
            pl -= prism([(x + px, y + py) for px, py in hexagon(CG_["cell"] / 2 * G.COS30)], z0 - 1, z0 + t + 1)
        for xr in K["rod_x"]:
            pl -= cyl(ROD / 2, z0 - 1, z0 + t + 1, xr * mm)
        return pl
    c = plate(CAGE_Z1 - t) + plate(CAGE_Z0)
    W2 = K["cage_W"] * mm / 2
    for x, y in ((KC / 2 - 30, W2 - 7), (KC / 2 - 30, -(W2 - 7)), (-(KC / 2 - 30), W2 - 7), (-(KC / 2 - 30), -(W2 - 7))):
        c += cyl(CG_["post_apo"], CAGE_Z0, CAGE_Z1, x, y)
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


_OGIVE_U = (0.0, 0.12, 0.3, 0.55, 0.8, 1.0)


def bulb_solid(L_mid, R, tip):
    """Torpedo de revolução em x à cota Z_BULB: ponta em ogiva → corpo cilíndrico → cauda em ogiva."""
    xo = BU["x_off"]

    def ring(x, r):
        return Wire.make_circle(r, Plane(origin=(x + xo, 0, Z_BULB), z_dir=(1, 0, 0)))

    def ogive(x_body, length, sgn):
        secs = []
        for u in _OGIVE_U:
            r = tip + (R - tip) * math.sqrt(max(0.0, 1 - (1 - u) ** 2))
            secs.append(ring(x_body + sgn * length * (1 - u), r))
        return Solid.loft(secs, ruled=False)
    body = cyl_x(R, xo - L_mid / 2, xo + L_mid / 2, 0, Z_BULB)
    return body + ogive(L_mid / 2, BU["nose"], 1) + ogive(-L_mid / 2, BU["tail"], -1)


def bulb_outer(L_mid):
    return bulb_solid(L_mid, BU["R"], BU["tip_R"])


def bulb_inner(L_mid):
    return bulb_solid(L_mid - 2 * BU["wall"], BU["R"] - BU["wall"], BU["tip_R"] - BU["wall"] / 2)


def bulb_shell(L_mid):
    """Bolbo de lastro IMPRESSO: casca ASA lisa em torpedo, cheia de granalha de aço + epóxi pela boca de
    enchimento; os 2 tubos da espinha entram em mangas de 20 mm embebidas no enchimento."""
    R = BU["R"]
    s = bulb_outer(L_mid) - bulb_inner(L_mid)
    for xr in K["rod_x"]:
        s += cyl(ROD / 2 + 2.0, Z_BULB + R - BU["sleeve"], Z_BULB + R - 1, xr * mm)
        s -= cyl(ROD / 2, Z_BULB + R - BU["sleeve"] + 2, Z_BULB + R + 1, xr * mm)
    s -= cyl(8.0, Z_BULB + R - BU["wall"] - 1, Z_BULB + R + 1, -45.0)     # boca de enchimento
    return s


def bulb_half(L_mid, front):
    """O bolbo imprime-se em 2 metades de pé sobre a face de corte (a ogiva só sobe e fecha: sem suportes);
    coladas topo a topo e depois cheias: o enchimento é o núcleo estrutural e a casca é cofragem + carenagem."""
    b = bulb_shell(L_mid)
    xo = BU["x_off"]
    return b & box(xo, 400, -100, 100, -500, 0) if front else b & box(-400, xo, -100, 100, -500, 0)


def bulb_fill(L_mid):
    inner = bulb_inner(L_mid)
    for xr in K["rod_x"]:
        inner -= cyl(ROD / 2 + 2.0, Z_BULB + BU["R"] - BU["sleeve"], Z_BULB + BU["R"], xr * mm)
    return inner


def bulb_L_for_mass(m_fill_kg):
    """Comprimento do corpo cilíndrico do bolbo para uma massa de enchimento (acerta-se pelo volume do sólido)."""
    A = math.pi * (BU["R"] - BU["wall"]) ** 2
    v_needed = m_fill_kg / BU["rho_fill"] * 1e9
    L = max((v_needed - (BU["nose"] + BU["tail"]) * A * 0.72) / A + 2 * BU["wall"], 40.0)
    for _ in range(3):
        L += (v_needed - bulb_fill(L).volume) / A
    return L


# ======================================================================== montagem
KEEL_TOP = -ST["t"] - 6


def build(L_mid=170.0):
    """Peças: nome → (sólido, cor CMF da libré de referência "caravela", fabrico)."""
    z_rod_bot = Z_BULB + BU["R"] - BU["sleeve"] + 2
    parts = {
        "casco_inferior": (hull_lower(), "grafite", "impresso maciço"),
        "casco_superior": (hull_upper(), "grafite", "impresso maciço"),
        "balao_proa": (balao(True), "branco", "impresso leve"),
        "balao_popa": (balao(False), "branco", "impresso leve"),
        "carapaca": (carapace(), "preto", "impresso"),
        "crista": (crest(), "sinal", "impresso maciço"),
        "crista_proa": (crest_fin(True), "sinal", "impresso maciço"),
        "laminados_solares": (solar_laminates(), "solar", "comprado"),
        "olho_LED": (eye_led(), "sinal", "comprado"),
        "esterno": (sternum(), "grafite", "impresso"),
        "asa_BB": (wing(+1), "branco", "impresso"),
        "asa_EB": (wing(-1), "branco", "impresso"),
        "longarina_CF_BB": (spar(+1), "carbono", "comprado"),
        "longarina_CF_EB": (spar(-1), "carbono", "comprado"),
        "conduta_BB": (duct(+1), "sinal", "impresso"),
        "conduta_EB": (duct(-1), "sinal", "impresso"),
        "propulsor_BB": (thruster(+1), "motor", "comprado"),
        "propulsor_EB": (thruster(-1), "motor", "comprado"),
        "helice_BB": (propeller(+1), "helice", "comprado"),
        "helice_EB": (propeller(-1), "helice", "comprado"),
        "quilha_segmento_superior": (keel_fairing(CAGE_Z1, KEEL_TOP), "grafite", "impresso"),
        "gaiola_sensores": (cage(), "grafite", "impresso"),
        "quilha_segmento_inferior": (keel_fairing(Z_BULB + BU["R"] - 2, CAGE_Z0), "grafite", "impresso"),
        "espinha_tubos_CF": (keel_rods(z_rod_bot), "carbono", "comprado"),
        "transdutor_envelope": (transducer(), "sensor", "comprado"),
        "sensores_envelope": (sensors(), "sensor", "comprado"),
        "bolbo_vante": (bulb_half(L_mid, True), "grafite", "impresso maciço"),
        "bolbo_re": (bulb_half(L_mid, False), "grafite", "impresso maciço"),
        "mastro_CF": (mast(), "carbono", "comprado"),
        "farol_LED": (beacon(), "grafite", "comprado"),
        "farol_lente": (beacon_lens(), "farol", "comprado"),
    }
    return parts


def apply_libre(parts, libre=None):
    """As mesmas peças com as cores de uma libré (G.LIBRES)."""
    over = G.LIBRES[libre or G.LIBRE]
    return {n: (s, over.get(n, col), fab) for n, (s, col, fab) in parts.items()}


EXPLODE = {
    "carapaca": (0, 0, 170), "crista": (0, 0, 220), "laminados_solares": (0, 0, 200), "olho_LED": (60, 0, 170),
    "balao_proa": (110, 0, 40), "balao_popa": (-110, 0, 40), "crista_proa": (150, 0, 110),
    "casco_superior": (0, 0, 70),
    "asa_BB": (0, 120, 0), "asa_EB": (0, -120, 0), "longarina_CF_BB": (0, 120, 0), "longarina_CF_EB": (0, -120, 0),
    "conduta_BB": (0, 200, 0), "conduta_EB": (0, -200, 0), "propulsor_BB": (0, 200, 0), "propulsor_EB": (0, -200, 0),
    "helice_BB": (-60, 200, 0), "helice_EB": (-60, -200, 0),
    "esterno": (0, 0, -70), "quilha_segmento_superior": (0, 0, -120), "espinha_tubos_CF": (0, 0, -160),
    "gaiola_sensores": (0, 0, -200), "transdutor_envelope": (0, 0, -200), "sensores_envelope": (0, 0, -200),
    "quilha_segmento_inferior": (0, 0, -240), "bolbo_vante": (40, 0, -290), "bolbo_re": (-40, 0, -290),
    "mastro_CF": (0, 0, 260),
    "farol_LED": (0, 0, 300), "farol_lente": (0, 0, 320),
}

PRINT_ORIENT = {  # (eixo, ângulo): camadas no plano de maior esforço, superfícies visíveis sem marcas de suporte
    "carapaca": ((1, 0, 0), 180),           # topo na mesa: o ombro (≥ 45°) e os rebaixos saem limpos
    "crista": ((1, 0, 0), 90),              # deitada sobre a face: lâmina de 10 mm sem suportes
    "crista_proa": ((1, 0, 0), 90),
    "esterno": ((1, 0, 0), 180),            # face de encosto ao fundo na mesa, raiz da quilha para cima
    "quilha_segmento_superior": ((1, 0, 0), 90), "quilha_segmento_inferior": ((1, 0, 0), 90),
    "conduta_BB": ((0, 1, 0), 90), "conduta_EB": ((0, 1, 0), 90),
    "asa_BB": ((1, 0, 0), 0), "asa_EB": ((1, 0, 0), 0),
    "bolbo_vante": ((0, 1, 0), -90),        # de pé sobre a face de corte: ogiva para cima, sem suportes
    "bolbo_re": ((0, 1, 0), 90),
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
    return Compound(children=ch, label="ORLA_P02_3_CARAVELA")


def print_pose(n, s):
    if n in PRINT_ORIENT:
        ax, ang = PRINT_ORIENT[n]
        s = s.rotate(Axis((0, 0, 0), ax), ang)
    bb = s.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * s


PLATES = {  # agrupamento por mesa de impressão (≥ 220 × 220 mm)
    "1_casco_inferior": ["casco_inferior"],
    "2_casco_superior": ["casco_superior"],
    "3_carapaca": ["carapaca"],
    "4_asas_condutas": ["asa_BB", "asa_EB", "conduta_BB", "conduta_EB"],
    "5_quilha_esterno": ["esterno", "quilha_segmento_superior", "quilha_segmento_inferior", "gaiola_sensores"],
    "6_bolbo": ["bolbo_vante", "bolbo_re"],
    "7_barbatana": ["crista", "crista_proa"],
    "8_balao_proa": ["balao_proa"],
    "9_balao_popa": ["balao_popa"],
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
        m.write(os.path.join(PRINT_DIR, f"CARAVELA_placa_{plate}.3mf"))
    return info


FACETED = ("carapaca", "esterno", "gaiola", "crista")   # só arestas vivas; nas superfícies curvas as linhas riscavam o render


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
        if n in ("olho_LED", "farol_lente"):          # luzes: ligeiramente emissivas no render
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
        import caravela_hidro as HY
        a.lastro = HY.solve()["m_fill"]
    L_mid = bulb_L_for_mass(a.lastro)
    base = build(L_mid)
    parts = apply_libre(base)                          # cores da libré de referência (G.LIBRE)
    for n, (s, _, _) in parts.items():
        if not s.is_valid:
            print("AVISO: sólido inválido:", n)
    os.makedirs(OUT, exist_ok=True)
    asm = assembly(parts)
    export_step(asm, os.path.join(OUT, "CARAVELA_conjunto.step"))
    export_gltf(asm, os.path.join(OUT, "CARAVELA_conjunto.glb"), binary=True, linear_deflection=0.05, angular_deflection=0.2)
    export_gltf(assembly(parts, EXPLODE), os.path.join(OUT, "CARAVELA_explodida.glb"), binary=True,
                linear_deflection=0.05, angular_deflection=0.2)
    write_cmf(parts, base)
    info = {} if a.sem_impressao else export_print(parts)
    bb = asm.bounding_box()
    print(f"Enchimento do bolbo {a.lastro:.3f} kg → corpo cilíndrico de {L_mid:.0f} mm")
    print(f"Caixa envolvente do conjunto: {bb.size.X:.0f} × {bb.size.Y:.0f} × {bb.size.Z:.0f} mm")
    lam = solar_laminates()
    print(f"Laminados solares: {lam.volume / (CA['recess_d'] - 0.4) / 100:.0f} cm² (2 strings)")
    print("| Peça | Fabrico | Volume (cm³) | Caixa na mesa (mm) |")
    print("|---|---|---:|---|")
    for n, d in info.items():
        print(f"| {n} | {d['fab']} | {d['vol']:.1f} | {d['bb'][0]:.0f} × {d['bb'][1]:.0f} × {d['bb'][2]:.0f} |")


if __name__ == "__main__":
    main()
