"""ORLA P03 — Voo e Amaragem: modelo 3D de conceito (CadQuery), a partir de p03_params.py.

Saídas em p03/out: ORLA_P03_conceito.step / .glb. Modelo de conceito para proporções, massas e renders: as peças de
fabrico (STL) vêm depois de validar o conceito em voo e na água (ver docs/P03-voo-amaragem.md §11).
SPDX-License-Identifier: CERN-OHL-W-2.0
"""
import math
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import p03_params as P  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), "out")
mm = 1000.0
H, F, A, R = P.HULL, P.FLOAT, P.ARM, P.ROTOR
RB = H["D"] / 2 * mm
HH = H["H"] * mm
RM = P.motor_radius() * mm
ZA = A["z"] * mm
DP = R["D"] * mm
COL = {"branco": (0.93, 0.93, 0.92), "laranja": (1.0, 0.42, 0.05), "navy": (0.07, 0.12, 0.29),
       "carbono": (0.12, 0.12, 0.13), "solar": (0.08, 0.12, 0.32), "motor": (0.2, 0.2, 0.22), "sonda": (0.75, 0.78, 0.8)}
ANG = (45, 135, 225, 315)


def cyl(r, z0, z1, x=0.0, y=0.0):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(r).extrude(z1 - z0)


def tube_between(p0, p1, r):
    v = cq.Vector(*p1) - cq.Vector(*p0)
    return cq.Workplane(cq.Plane(origin=p0, xDir=v.cross(cq.Vector(0, 0, 1)) if abs(v.z) < v.Length * 0.99
                                 else cq.Vector(1, 0, 0), normal=v)).circle(r).extrude(v.Length)


def polar(r, a, z):
    return (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z)


def build():
    p = {}
    p["corpo"] = (cyl(RB, 0, HH).cut(cyl(RB - H["t"] * mm, 3, HH)), "branco")
    cap = cyl(88, HH, HH + 22).edges(">Z").fillet(4)
    p["tampa_solar"] = (cap.cut(cyl(77, HH + 20, HH + 23)), "laranja")
    p["celulas_solares"] = (cyl(76, HH + 20.2, HH + 21), "solar")
    txt = (cq.Workplane("YZ").workplane(offset=RB - 10).center(0, 140)
           .text("ORLA P03", 13, 12, halign="center", valign="center", kind="bold"))
    p["marcacao"] = (txt.intersect(cyl(RB + 0.4, 0, HH).cut(cyl(RB - 0.2, 0, HH))).rotate((0, 0, 0), (0, 0, 1), 20), "navy")
    # colar dos braços (impresso) e braços CF
    p["colar_bracos"] = (cyl(RB + 8, ZA - 18, ZA + 18).cut(cyl(RB, ZA - 18, ZA + 18)), "navy")
    arms = motors = props = floats = struts = None
    for a in ANG:
        arm = tube_between(polar(RB + 4, a, ZA), polar(RM + 20, a, ZA), 8)
        hinge = cq.Workplane("XY").box(40, 30, 30).translate((RB + 30, 0, ZA)).rotate((0, 0, 0), (0, 0, 1), a)
        mx, my, _ = polar(RM, a, 0)
        mot = cyl(25, ZA + 8, ZA + 43, mx, my).union(cyl(30, ZA - 8, ZA + 8, mx, my))
        blade = (cq.Workplane("XY").box(DP, 36, 4).edges("|Z").fillet(15)
                 .rotate((0, 0, 0), (0, 0, 1), a + 30).translate((mx, my, ZA + 50)))
        fl = cyl(F["D"] / 2 * mm, F["z_bot"] * mm, (F["z_bot"] + F["H"]) * mm, mx, my).edges("<Z").fillet(20)
        st = cyl(6, (F["z_bot"] + F["H"]) * mm, ZA - 8, mx, my)
        if a in (45, 315):     # flutuadores de vante: túnel do propulsor aquático segundo x
            zt = (F["z_bot"] + 0.040) * mm
            tun = cq.Workplane("YZ").workplane(offset=mx - 60).center(my, zt).circle(26).extrude(120)
            fl = fl.cut(tun)
            thr = cq.Workplane("YZ").workplane(offset=mx - 20).center(my, zt).circle(14).extrude(40)
            pr = cq.Workplane("YZ").workplane(offset=mx - 30).center(my, zt).rect(44, 8).extrude(3)
            p[f"propulsor_aquatico_{'BB' if my > 0 else 'EB'}"] = (thr, "motor")
            p[f"helice_aquatica_{'BB' if my > 0 else 'EB'}"] = (pr, "laranja")
        arms = arm.union(hinge) if arms is None else arms.union(arm).union(hinge)
        motors = mot if motors is None else motors.union(mot)
        props = blade if props is None else props.union(blade)
        floats = fl if floats is None else floats.union(fl)
        struts = st if struts is None else struts.union(st)
    p["bracos_CF"] = (arms, "carbono")
    p["motores_voo"] = (motors, "motor")
    p["helices_voo"] = (props, "laranja")
    p["flutuadores_pes"] = (floats, "navy")
    p["escoras_CF"] = (struts, "carbono")
    # tampa inferior com guincho e sonda recolhida
    p["tampa_inferior_guincho"] = (cyl(RB, -6, 3).cut(cyl(30, -6, 3)), "navy")
    probe = cyl(26, -120, -10).edges("<Z").chamfer(10).union(cyl(8, -10, -6))
    p["sonda"] = (probe, "sonda")
    p["ponta_sonda"] = (cyl(26.6, -95, -80), "laranja")
    return p


def main():
    parts = build()
    asm = cq.Assembly(name="ORLA_P03")
    for n, (s, c) in parts.items():
        if not s.val().isValid():
            print("AVISO: sólido inválido:", n)
        asm.add(s, name=n, color=cq.Color(*COL[c]))
    asm.save(os.path.join(OUT, "ORLA_P03_conceito.step"))
    asm.save(os.path.join(OUT, "ORLA_P03_conceito.glb"))
    bb = cq.Compound.makeCompound([s.val() for s, _ in parts.values()]).BoundingBox()
    print(f"Caixa envolvente: {bb.xlen:.0f} × {bb.ylen:.0f} × {bb.zlen:.0f} mm (z {bb.zmin:.0f} a {bb.zmax:.0f})")


if __name__ == "__main__":
    main()
