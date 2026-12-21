"""ORLA P03 — Voo e Amaragem: parâmetros de projeto (fonte única para cálculos e CAD).

Plataforma anfíbia: descola de terra, voa até ao ponto, amara, mede e mantém a posição na água com os propulsores
aquáticos do P02.1, e regressa a voar quando é chamada ou quando a energia chega à reserva de regresso.

Unidades SI. Etiquetas: [C] cálculo, [D] valor típico de catálogo/norma por confirmar, [H] hipótese, [E] estimativa.
Eixos: origem no eixo do corpo, z = 0 na base do corpo, z para cima, x para vante, y para bombordo.
SPDX-License-Identifier: CERN-OHL-W-2.0
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "p02"))
import p02_params as P02  # noqa: E402  (propulsores aquáticos, ambiente e energia solar reutilizados)

ENV = dict(rho_a=1.225, rho_w=1025.0, rho_w_fresh=1000.0, g=9.81)

# ------------------------------------------------------------------ rotores de voo (quadricóptero em X)
ROTOR = dict(
    n=4,
    D=0.457,            # hélice de 18" (estudo de 13–20" em p03_voo.py)
    FM=0.65,            # [H] figura de mérito em pairar (hélices de multirrotor grandes: 0,6–0,7)
    eta_me=0.80,        # [H] eficiência motor + ESC
    kappa=1.15,         # [H] fator de potência induzida (escoamento não uniforme)
    CT=0.010,           # [H] coeficiente de impulso (definição de rotor) → velocidade de ponta da pá
    V_max=15.0,         # [H] velocidade do ar máxima de cruzeiro (inclinação, controlo, segurança)
    TW_min=2.0,         # [H] razão impulso/peso mínima para controlo e rajadas
    clear_hull=0.02,    # folga ponta da pá ↔ corpo
    clear_tip=1.10,     # distância entre eixos de motores vizinhos ≥ 1,10 · D
)
# massa por motor e por hélice, por classe de diâmetro [E: ordem de grandeza de catálogo, sem referência escolhida]
ROTOR_CLASS = {  # D (pol.): (motor kg, hélice kg, ESC kg)
    13: (0.085, 0.018, 0.025),
    15: (0.110, 0.025, 0.030),
    18: (0.150, 0.035, 0.035),
    20: (0.190, 0.045, 0.040),
}

# ------------------------------------------------------------------ bateria única 6S (voo + operação na água)
CELL = {  # células 21700 [D: valores típicos por classe; confirmar na seleção]
    "alta energia": dict(Ah=5.0, V=3.6, I_cont=10.0, m=0.070),
    "alta potência": dict(Ah=4.0, V=3.6, I_cont=30.0, m=0.070),
}
PACK = dict(s=6, overhead=1.15, usable=0.85, cell="alta potência", p=3)   # BMS, ligações, caixa; 85 % utilizável [H]

# ------------------------------------------------------------------ corpo e flutuação (trimarã de 4 flutuadores)
HULL = dict(
    D=0.160, H=0.260,   # garrafa Ø160 (interfaces de tampa do P02.1), mais curta
    t=0.0025,           # parede impressa maciça (mais fina que o P02.1: corpo mais leve; validar estanquidade)
    rho=1070.0,
    cap_bottom_m=0.17,  # tampa inferior impressa (60 %) com o poço do guincho
    cap_top_m=0.30,     # tampa solar laranja Ø176 (P02.1) com laminado ≈ 2,5 Wp
)
FLOAT = dict(
    n=4, D=0.100, H=0.260,   # flutuadores verticais sob os motores; servem também de pés em terra
    z_bot=-0.150,            # base do flutuador 150 mm abaixo da base do corpo (pés; sonda recolhida fica no ar)
    m_each=0.100,            # [E] casca impressa 1,2 mm + espuma de célula fechada
    strut_m=0.030,           # [E] escora CF por flutuador
)
ARM = dict(z=0.200, kg_m=0.075, joint_m=0.035,   # tubo CF Ø16/14 (≈ 73 g/m [D]); dobradiça impressa por braço
           Do=0.016, Di=0.014,
           E=70e9,          # [D] tubo CF enrolado, módulo em flexão (valor típico a confirmar com o fornecedor)
           s_adm=300e6,     # [H] tensão admissível em flexão do tubo CF (fração prudente da rotura típica)
           n_land=3.0)      # [H] fator de carga num pouso/amaragem duro, carga em 2 pés

# ------------------------------------------------------------------ carga útil e sistemas (kg, z do CG)
PAYLOAD = [
    ("Controlador de voo + GNSS + telemetria", 0.10, 0.18, "E"),
    ("Eletrónica ORLA (V0.1) + modem acústico + LoRa/LTE-M + MPPT", 0.15, 0.12, "E"),
    ("2 propulsores aquáticos P02.1 em túnel (motor + hélice + ESC)", 2 * (P02.THR["mass"] + 0.03), -0.05, "H"),
    ("Guincho + 25 m de linha Dyneema Ø1", 0.25, 0.05, "E"),
    ("Sonda: T/P/C + transdutor acústico + lastro da sonda", 0.40, 0.02, "E"),
    ("Cablagem, conectores, fixações (8 % do resto)", None, 0.12, "H"),
]

# ------------------------------------------------------------------ missão e regras
MISSION = dict(
    h_cruise=40.0,       # [H] altitude de cruzeiro (limite da categoria aberta: 120 m [D])
    v_climb=2.0, v_desc=1.5,
    t_hover_land=20.0,   # avaliação do ponto de amaragem / pouso
    t_hover_reserve=60.0,
    reserve=0.20,        # [H] 20 % da energia utilizável nunca é usada (e 60 s de pairar)
    wind_flight_max=8.0,  # [H] vento máximo para descolar/amarar
    hotel_W=0.25,        # [H] consumo base na água (P02.1: 0,20 W) + controlador de voo em sono
    CdA_air=0.070,       # [H] área de arrasto em voo (corpo de lado + flutuadores + braços + motores, inclinados)
    CdA_wind=0.060,      # [H] área ao vento na água (corpo emerso, braços, motores, hélices paradas)
    z_wind=0.20,         # [H] centro da área ao vento acima da linha de água (m)
    CdA_water_drift=0.045,  # [H] área de arrasto na água em deriva (corpo + 4 flutuadores + sonda recolhida)
    Hs_land=0.20,        # [H] altura significativa máxima para amarar/descolar da água
)
SOLAR = dict(Wp=2.5, ghi=P02.ENERGY["ghi"], derate=P02.ENERGY["solar_derate"])

R_HULL = HULL["D"] / 2


def rotor_class(D=None):
    d_in = round((D or ROTOR["D"]) / 0.0254)
    return ROTOR_CLASS[min(ROTOR_CLASS, key=lambda k: abs(k - d_in))]


def motor_radius(D=None):
    """Raio dos eixos dos motores: hélices vizinhas sem sobreposição e ponta da pá fora do corpo."""
    D = D or ROTOR["D"]
    return max(ROTOR["clear_tip"] * D / math.sqrt(2), D / 2 + R_HULL + ROTOR["clear_hull"])
