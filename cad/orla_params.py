"""Parâmetros geométricos e de materiais ORLA V0.1 (fonte única para CAD e cálculos).
Unidades: mm, kg, MPa. Valores de materiais = típicos de literatura/norma, a confirmar com certificado do fornecedor.
SPDX-License-Identifier: CERN-OHL-W-2.0
"""
P = dict(
    # envelope global (objetivo do caderno de encargos: Ø100 × 350)
    od=100.0,
    total_h=350.0,
    # casco de pressão (tubo)
    tube_t=4.0,            # espessura de parede
    tube_len=240.0,
    # tampas (tampa = flange exterior + bujão que entra no tubo com 2 O-rings radiais)
    cap_flange_h=10.0,
    cap_plug_h=24.0,       # bujão: parafusos radiais de retenção a 4 mm + 2 ranhuras de O-ring
    retain_screw_z=4.0,
    groove_z=(10.5, 17.5), # posições (desde a face interior da flange) das ranhuras
    oring_cs=3.53,         # secção do O-ring (série AS568-2xx / ISO 3601), a confirmar no projeto de detalhe
    oring_groove_depth=2.8,
    oring_groove_w=4.8,
    # módulos exteriores
    neck_h=55.0,           # gargalo (gaiola do transdutor)
    neck_od_top=60.0,
    transducer_d=40.0,     # [H] transdutor a selecionar; envelope reservado
    transducer_h=35.0,
    head_h=35.0,           # cabeça de sensores (guarda)
    # interior
    batt_d=33.0, batt_h=61.5, batt_n=2,   # [D] células D Li-SOCl2 (dimensões a confirmar)
    pcb_d=84.0, pcb_t=1.6,
    # acessórios
    ballast_plate_d=220.0, ballast_plate_t=20.0, ballast_leg_h=120.0,
    collar_od=200.0, collar_h=60.0,       # colar de flutuação (Drift)
)

MAT = {
    # nome: (densidade kg/m³, E MPa, nu, tensão de cedência / resistência MPa)
    "Al 6061-T6": (2700, 68900, 0.33, 276),
    "PMMA (acrílico extrudido/fundido)": (1190, 3000, 0.37, 70),
    "PVC-U": (1400, 3000, 0.38, 50),
    "POM-C (acetal)": (1410, 2800, 0.35, 65),
    "Aço inox 316L": (8000, 193000, 0.30, 170),
}

RHO_SEA, RHO_FRESH, G = 1025.0, 1000.0, 9.81
