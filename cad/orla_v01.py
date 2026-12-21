#!/usr/bin/env python3
"""Modelo CAD paramétrico ORLA V0.1 (CadQuery / OpenCascade). Gera STEP, STL e vistas SVG em cad/out/.
Abrir os STEP no FreeCAD (Ficheiro > Importar) para desenho técnico/TechDraw.
Uso: python cad/orla_v01.py   (requer: pip install cadquery)
SPDX-License-Identifier: CERN-OHL-W-2.0
"""
import math
import os

import cadquery as cq

from orla_params import P

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

R = P["od"] / 2
RI = R - P["tube_t"]
CLR = 0.1  # folga diametral bujão/tubo por lado


def tube():
    t = cq.Workplane("XY").circle(R).circle(RI).extrude(P["tube_len"])
    # 4 furos radiais M4 de retenção em cada extremidade (fora da zona vedada)
    for z in (P["retain_screw_z"], P["tube_len"] - P["retain_screw_z"]):
        for k in range(4):
            a = k * 90.0
            hole = (cq.Workplane("XY").workplane(offset=z).center(0, 0)
                    .transformed(rotate=(0, 90, a)).circle(2.25).extrude(R + 5))
            t = t.cut(hole)
    return t


def end_cap(top: bool):
    """Tampa: flange exterior + bujão com 2 ranhuras de O-ring radiais. Construída com a face interior da flange em z=0
    e o bujão em +z; a tampa superior é depois espelhada."""
    fh, ph = P["cap_flange_h"], P["cap_plug_h"]
    rp = RI - CLR
    cap = cq.Workplane("XY").circle(R).extrude(-fh)
    cap = cap.union(cq.Workplane("XY").circle(rp).extrude(ph))
    for gz in P["groove_z"]:
        groove = (cq.Workplane("XY").workplane(offset=gz - P["oring_groove_w"] / 2)
                  .circle(rp + 1).circle(rp - P["oring_groove_depth"]).extrude(P["oring_groove_w"]))
        cap = cap.cut(groove)
    # furos roscados M4 para retenção radial
    for k in range(4):
        hole = (cq.Workplane("XY").workplane(offset=P["retain_screw_z"])
                .transformed(rotate=(0, 90, k * 90.0)).circle(1.65).extrude(rp + 1))
        cap = cap.cut(hole)
    # aligeiramento interior (bolsa)
    cap = cap.cut(cq.Workplane("XY").workplane(offset=ph).circle(rp - 8).extrude(-(ph - 6)))
    # passa-cascos M10 (furos lisos Ø10.2 no modelo)
    if top:
        pts = [(0, 0), (25, 0)]           # transdutor + válvula de vácuo/ventilação
    else:
        pts = [(25 * math.cos(math.radians(a)), 25 * math.sin(math.radians(a))) for a in (0, 90, 180, 270)]
    cap = cap.cut(cq.Workplane("XY").workplane(offset=-fh).pushPoints(pts).circle(5.1).extrude(fh + ph))
    # furos de fixação dos módulos exteriores (6× M4 a Ø88)
    bolt = [(44 * math.cos(math.radians(a)), 44 * math.sin(math.radians(a))) for a in range(30, 360, 60)]
    cap = cap.cut(cq.Workplane("XY").workplane(offset=-fh).pushPoints(bolt).circle(1.65).extrude(fh - 2))
    return cap


def neck_cage():
    """Gargalo impresso (ASA/PETG): cone oco com janelas acusticamente transparentes."""
    h, r_top = P["neck_h"], P["neck_od_top"] / 2
    outer = cq.Solid.makeCone(R, r_top, h)
    inner = cq.Solid.makeCone(R - 3, r_top - 3, h - 3)
    cage = cq.Workplane("XY").add(outer).cut(cq.Workplane("XY").add(inner))
    for k in range(6):
        win = (cq.Workplane("XZ").workplane(offset=-R - 5).center(0, h * 0.45)
               .rect(14, h * 0.5).extrude(2 * R + 10).rotate((0, 0, 0), (0, 0, 1), k * 30))
        cage = cage.cut(win)
    bolt = [(44 * math.cos(math.radians(a)), 44 * math.sin(math.radians(a))) for a in range(30, 360, 60)]
    cage = cage.cut(cq.Workplane("XY").pushPoints(bolt).circle(2.2).extrude(6))
    return cage


def transducer():
    return cq.Workplane("XY").circle(P["transducer_d"] / 2).extrude(P["transducer_h"]).edges(">Z").fillet(6)


def sensor_head():
    """Guarda da cabeça de sensores (impressa), aparafusada à flange inferior."""
    h = P["head_h"]
    g = cq.Workplane("XY").circle(R).circle(R - 3).extrude(-h)
    g = g.union(cq.Workplane("XY").workplane(offset=-h).circle(R).circle(R - 12).extrude(3))
    for k in range(4):
        g = g.cut(cq.Workplane("XZ").workplane(offset=-R - 5).center(0, -h / 2)
                  .rect(30, h - 10).extrude(2 * R + 10).rotate((0, 0, 0), (0, 0, 1), 45 + k * 90))
    return g


def sensors_dummy():
    pts = [(25 * math.cos(math.radians(a)), 25 * math.sin(math.radians(a))) for a in (0, 90, 180, 270)]
    return cq.Workplane("XY").pushPoints(pts).circle(6).extrude(-25)


def battery_sled():
    """Berço impresso para 2 células D + disco de suporte da PCB."""
    n, bd, bh = P["batt_n"], P["batt_d"], P["batt_h"]
    sled = cq.Workplane("XY").circle(RI - 1).extrude(bh + 6)
    pts = [(-(bd / 2 + 1), 0), (bd / 2 + 1, 0)][:n]
    sled = sled.cut(cq.Workplane("XY").workplane(offset=3).pushPoints(pts).circle(bd / 2 + 0.5).extrude(bh + 3))
    sled = sled.cut(cq.Workplane("XY").pushPoints([(0, 35), (0, -35)]).circle(6).extrude(bh + 6))  # passagem de cabos
    cells = cq.Workplane("XY").workplane(offset=3).pushPoints(pts).circle(bd / 2).extrude(bh)
    return sled, cells


def pcb():
    return cq.Workplane("XY").circle(P["pcb_d"] / 2).extrude(P["pcb_t"])


def ballast_base():
    """ORLA Bottom: prato de lastro (aço/betão) com 3 pernas e berço anelar para a cabeça de sensores."""
    t, lh = P["ballast_plate_t"], P["ballast_leg_h"]
    plate = cq.Workplane("XY").circle(P["ballast_plate_d"] / 2).circle(25).extrude(t)
    legs = cq.Workplane("XY").workplane(offset=t).polarArray(70, 0, 360, 3).circle(8).extrude(lh)
    ring = cq.Workplane("XY").workplane(offset=t + lh).circle(R + 8).circle(R + 0.5).extrude(15)
    spokes = cq.Workplane("XY").workplane(offset=t + lh).polarArray(85, 0, 360, 3).rect(30, 16).extrude(15)
    return plate.union(legs).union(ring).union(spokes.cut(cq.Workplane("XY").workplane(offset=t + lh).circle(R + 0.5).extrude(15)))


def column_clamp():
    """ORLA Column: abraçadeira bipartida (impressa ou POM) com canal para cabo Ø10 e furo para manilha."""
    h = 30
    c = cq.Workplane("XY").circle(R + 8).circle(R + 0.3).extrude(h)
    lug = cq.Workplane("XY").center(R + 22, 0).rect(30, 24).extrude(h)
    c = c.union(lug).cut(cq.Workplane("XY").center(R + 28, 0).circle(5.5).extrude(h))
    c = c.cut(cq.Workplane("XY").rect(4, 2 * R + 40).extrude(h))   # corte de bipartição
    return c


def drift_collar():
    """ORLA Drift: colar de flutuação (espuma maquinada/moldada; o STL serve de molde/protótipo)."""
    return cq.Workplane("XY").circle(P["collar_od"] / 2).circle(R + 0.5).extrude(P["collar_h"]).edges().fillet(8)


def gnss_neck():
    """ORLA Drift: gargalo alternativo com cúpula radiotransparente para GNSS + LoRa + farol de recuperação."""
    base = cq.Workplane("XY").circle(R).circle(R - 3).extrude(20)
    dome = cq.Workplane("XY").workplane(offset=20).sphere(R - 1).cut(
        cq.Workplane("XY").workplane(offset=20).rect(300, 300).extrude(-200))
    dome = dome.cut(cq.Workplane("XY").workplane(offset=20).sphere(R - 4))
    return base.union(dome)


def export(shape, name, stl=False):
    cq.exporters.export(shape, os.path.join(OUT, f"{name}.step"))
    if stl:
        cq.exporters.export(shape, os.path.join(OUT, f"{name}.stl"), tolerance=0.05, angularTolerance=0.2)


def svg(shape, name, proj=(1, -1, 0.5)):
    # o exportador SVG do CadQuery apresenta +Z para baixo nesta projeção: roda 180° em X só para a vista
    shape = shape.rotate((0, 0, 0), (1, 0, 0), 180)
    cq.exporters.export(shape, os.path.join(OUT, f"{name}.svg"),
                        opt={"width": 700, "height": 900, "projectionDir": proj, "showHidden": False,
                             "strokeWidth": 0.4, "marginLeft": 40, "marginTop": 40})


def main():
    L, fh, ph = P["tube_len"], P["cap_flange_h"], P["cap_plug_h"]
    parts = {}
    parts["tubo_casco"] = tube()
    parts["tampa_inferior"] = end_cap(top=False)
    parts["tampa_superior"] = end_cap(top=True).mirror("XY").translate((0, 0, L))
    parts["gargalo_acustico"] = neck_cage().translate((0, 0, L + fh))
    parts["transdutor_envelope"] = transducer().translate((0, 0, L + fh + 4))
    parts["cabeca_sensores"] = sensor_head().translate((0, 0, -fh))
    parts["sensores_envelope"] = sensors_dummy().translate((0, 0, -fh))
    sled, cells = battery_sled()
    parts["berco_baterias"] = sled.translate((0, 0, ph + 2))
    parts["celulas_D"] = cells.translate((0, 0, ph + 2))
    parts["pcb_principal"] = pcb().translate((0, 0, ph + 2 + P["batt_h"] + 20))
    # peças isoladas (na origem) para fabrico
    printed = {"gargalo_acustico": neck_cage(), "cabeca_sensores": sensor_head(), "berco_baterias": sled,
               "abracadeira_column": column_clamp(), "colar_drift": drift_collar(), "gargalo_gnss_drift": gnss_neck()}
    machined = {"tubo_casco": tube(), "tampa_inferior": end_cap(False), "tampa_superior": end_cap(True),
                "base_lastro_bottom": ballast_base()}
    for n, s in printed.items():
        export(s, n, stl=True)
    for n, s in machined.items():
        export(s, n)

    asm = cq.Assembly(name="ORLA_V0_1_core")
    colors = {"tubo_casco": (0.75, 0.75, 0.8, 0.5), "gargalo_acustico": (0.1, 0.4, 0.7, 1),
              "cabeca_sensores": (0.1, 0.4, 0.7, 1), "celulas_D": (0.9, 0.6, 0.1, 1), "pcb_principal": (0.1, 0.6, 0.2, 1)}
    for n, s in parts.items():
        asm.add(s, name=n, color=cq.Color(*colors.get(n, (0.6, 0.6, 0.6, 1))))
    asm.save(os.path.join(OUT, "ORLA_V0_1_nucleo.step"))

    core = None
    for s in parts.values():
        core = s if core is None else core.union(s)

    # modos operacionais
    z_bottom = -fh - P["head_h"]
    bottom = core.union(ballast_base().translate((0, 0, z_bottom - P["ballast_plate_t"] - P["ballast_leg_h"] - 15 + 15)))
    export(bottom, "ORLA_Bottom_conjunto")
    column = core.union(column_clamp().translate((0, 0, 30))).union(column_clamp().translate((0, 0, L - 60)))
    export(column, "ORLA_Column_conjunto")
    drift_core = None
    for n, s in parts.items():
        if n in ("gargalo_acustico", "transdutor_envelope"):
            continue
        drift_core = s if drift_core is None else drift_core.union(s)
    drift = drift_core.union(drift_collar().translate((0, 0, L - P["collar_h"]))).union(gnss_neck().translate((0, 0, L + fh)))
    export(drift, "ORLA_Drift_conjunto")

    # vistas
    svg(core, "vista_isometrica_nucleo")
    half = core.cut(cq.Workplane("XY").center(0, 150).rect(400, 300).extrude(400).translate((0, 0, -100)))  # remove y>0
    export(half, "vista_corte_nucleo")   # desenho cotado 2D: cad/drawing_v01.py
    exploded = None
    offs = {"cabeca_sensores": -80, "sensores_envelope": -80, "tampa_inferior": -40, "berco_baterias": 0, "celulas_D": 0,
            "pcb_principal": 0, "tubo_casco": 0, "tampa_superior": 40, "gargalo_acustico": 90, "transdutor_envelope": 70}
    for n, s in parts.items():
        s2 = s.translate((0, 0, offs.get(n, 0)))
        if n in ("berco_baterias", "celulas_D", "pcb_principal"):
            s2 = s2.translate((160, 0, 0))   # interior retirado lateralmente
        exploded = s2 if exploded is None else exploded.union(s2)
    svg(exploded, "vista_explodida", proj=(1, -1, 0.3))
    for n, s in (("Bottom", bottom), ("Column", column), ("Drift", drift)):
        svg(s, f"vista_{n}")

    bb = core.val().BoundingBox()
    print(f"Envelope do núcleo: Ø{bb.xlen:.1f} × {bb.zlen:.1f} mm (z {bb.zmin:.1f} … {bb.zmax:.1f})")
    print(f"Volume sólido do casco+tampas: {(parts['tubo_casco'].val().Volume() + parts['tampa_inferior'].val().Volume() + parts['tampa_superior'].val().Volume()) / 1e3:.1f} cm³")
    print("Ficheiros:", ", ".join(sorted(os.listdir(OUT))))


if __name__ == "__main__":
    main()
