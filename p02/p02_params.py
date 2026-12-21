"""ORLA P02.1 — Twin Wing Propulsion: parâmetros de projeto (fonte única para cálculos e CAD).

Unidades SI (m, kg, N, W). Etiquetas: [C] cálculo, [D] datasheet/típico por confirmar, [H] hipótese, [E] estimativa.
Sistema de eixos: origem no eixo do corpo, z=0 na base do corpo cilíndrico, z para cima, x para vante
(direção do impulso positivo), y para bombordo.
SPDX-License-Identifier: CERN-OHL-W-2.0
"""
import math

# ------------------------------------------------------------------ ambiente de projeto
ENV = dict(
    rho_w=1025.0,        # água salgada (pior caso de flutuabilidade: doce é 1000)
    rho_w_fresh=1000.0,
    rho_a=1.225,
    nu=1.1e-6,           # viscosidade cinemática da água a ~15 °C
    g=9.81,
    hs=0.30,             # [H] altura significativa máxima de operação (águas protegidas)
    wind_op=8.0,         # [H] vento máximo de operação (m/s)
    v_transit=0.5,       # [H] velocidade de trânsito pretendida (m/s, em relação à água)
    v_hold_max=0.30,     # [H] corrente máxima para manter posição
)

# ------------------------------------------------------------------ corpo (câmara estanque)
BODY = dict(
    D=0.160,             # Ø160 (diâmetro do PVC-U normalizado, mantido para a alternativa de tubo comprado)
    t=0.0040,            # parede impressa maciça: 8 perímetros de 0,5 mm (= parede SN4 do PVC)
    H=0.300,             # altura do corpo cilíndrico (sem tampa)
    rho=1070.0,          # ASA maciço, 100 % [D] — corpo IMPRESSO (ADR-P02-08); era PVC-U 1400
    split_z=0.150,       # o tubo imprime-se em 2 segmentos (≤ 165 mm de altura cada) ...
    lap=0.015,           # ... unidos por junta de meia-espessura (2 + 2 mm) de 15 mm, colada a epóxi
    glue_gap=0.0001,     # folga radial por face para a cola
    cap_bottom_t=0.015,  # tampa inferior (bujão + flange), 2 O-rings
    cap_bottom_rho=1070.0,  # ASA maciço impresso (ADR-P02-08); era POM 1410
    cap_top_D=0.176,     # tampa circular laranja com painel solar (aba de 8 mm sobre o tubo)
    cap_top_t=0.022,
    cap_top_mass=0.45,   # tampa ASA (595 cm³ no CAD × 60 % × 1070 = 0,38 kg) + laminado solar ≈ 0,07 kg
)

# ------------------------------------------------------------------ anel estrutural exterior
RING = dict(h=0.050, t=0.008, z0=0.000,   # anel bipartido impresso, abraça a base do corpo
            spider_D=0.176, spider_t=0.010)   # aranha inferior (disco aberto) que recebe a quilha

# ------------------------------------------------------------------ propulsores (classe "microthruster" BLDC, conduta)
THR = dict(
    prop_D=0.046,        # hélice
    duct_ID=0.050, duct_OD=0.058, duct_L=0.060,
    motor_D=0.028, motor_L=0.040,
    mass=0.12,           # [H] motor + hélice (classe 2208–2212 em água / microthruster comercial)
    T_max=8.0,           # [H] impulso estático máximo por propulsor (N)
    P_max=45.0,          # [H] potência elétrica máxima por propulsor (W)
    eta_motor_esc=0.60,  # [H] eficiência motor+ESC em carga parcial
    eta_prop_loss=0.75,  # [H] fator de perdas da hélice/conduta face à teoria da quantidade de movimento
    v_zero=2.5,          # [H] velocidade de avanço a que o impulso se anula à rotação máxima (≈ n·passo)
    P_min_run=1.5,       # [H] potência elétrica mínima de um propulsor em rotação estável (ESC + motor sem sensores)
    gap_factor=1.0,      # folga mínima propulsor–anel = gap_factor × OD da conduta (interferência hidrodinâmica)
)

# ------------------------------------------------------------------ asas
WING = dict(
    c_root=0.100, c_tip=0.075,  # corda (redução progressiva); ponta ≥ 75 mm para alojar a longarina Ø8 com parede ≥ 1,5 mm
    tc=0.15,                    # NACA 0015 (espessura relativa) — passagem de cabos + rigidez
    tip_round=0.010,
    spar_OD=0.008, spar_ID=0.006,  # tubo de carbono pultrudido: longarina + conduta dos 3 fios do motor
    spar_x=0.0175,                 # longarina reta (x constante, bordo de ataque a vante): 32 % da corda na raiz, 27 % na ponta
    pad=0.016,                     # sapata NACA de 16 mm na braçadeira: aloja o encaixe de 22 mm da longarina (ver §6c)
    tongue=(-0.018, 0.005, 0.006), # lingueta da raiz: x0, x1, espessura (atrás da longarina)
    z=0.025,                    # plano médio das asas (meio do anel)
)

# ------------------------------------------------------------------ quilha + sensores + lastro
KEEL = dict(
    H=0.300,          # profundidade abaixo da base do corpo até ao eixo do bolbo
    c=0.120,          # corda da quilha
    t=0.016,          # espessura (NACA 0013 aprox.) — aloja a espinha Ø8 com parede ≥ 2 mm
    rod_D=0.008, rod_d=0.006,      # espinha estrutural: 2 tubos de carbono Ø8/6 (o mesmo stock das asas)
    rod_x=(0.030, -0.015),         # posições x dos tubos (bordo de ataque a vante): 25 % e 62,5 % da corda
    cage_z=(-0.200, -0.090),   # janela da gaiola de sensores (estrutura aberta)
    cage_W=0.070,              # largura da gaiola (y)
    cage_solidity=0.086,       # volume da gaiola no CAD / volume da caixa envolvente (79 / 924 cm³)
    bulb_D=0.050, bulb_L=0.160,  # bolbo de lastro (fuselado); massa resolvida pelo equilíbrio
    rho_ballast=7850.0,          # aço (sem chumbo)
)

# ------------------------------------------------------------------ impressão 3D
PRINT = dict(rho_ASA=1070.0, rho_PETG=1270.0, fill=0.60,   # fração de material efetiva (perímetros + enchimento) [H]
             solid=("corpo_", "tampa_inferior"))           # peças estanques impressas maciças (100 %)

# ------------------------------------------------------------------ massas internas e equipamentos [H] (kg, z do CG)
EQUIP = [
    ("Bateria 3S2P 18650 + BMS + suporte", 0.34, 0.045),
    ("Eletrónica V0.1 + GNSS + LTE-M/LoRa + IMU + MPPT", 0.20, 0.120),
    ("2× ESC bidirecional", 0.06, 0.090),
    ("Cablagem, conectores IP68, dessecante", 0.15, 0.080),
    ("Fixações inox A4", 0.08, 0.020),
    ("Transdutor acústico (comunicação ORLA-AP), na gaiola", 0.15, -0.172),
    ("Sensores (P, T, condutividade) na gaiola", 0.15, -0.120),
]

# ------------------------------------------------------------------ energia
ENERGY = dict(
    batt_Wh=6 * 3.6 * 3.5,  # 3S2P, 3,5 Ah/célula [D]
    batt_usable=0.80 * 0.90,  # profundidade de descarga 80 % × temperatura/envelhecimento 0,9 [H]
    solar_eff_area=0.20 * 0.52,  # eficiência das células [H] × fração do disco coberta (52 %: 52 células cortadas
                                 # 15,6 mm no rebaixo Ø153 da tampa Ø176 — medido no CAD; era 65 % na 1.ª estimativa)
    solar_derate=0.75,     # temperatura, sujidade, salpicos, MPPT, inclinação por ondas [H]
    hotel_W=0.20,          # [H] MCU, sensores, GNSS em ciclo, IMU, LTE-M/LoRa em ciclo, ESC desligados
    # irradiação global horizontal média diária (kWh/m²/dia), Portugal continental centro [E, confirmar com PVGIS]
    ghi={"dezembro": 2.0, "março": 4.3, "junho": 7.5, "média anual": 4.7},
)

R_BODY = BODY["D"] / 2


def thruster_y():
    """Posição lateral do eixo do propulsor = raio exterior do anel + folga + raio da conduta."""
    r_ring_out = R_BODY + RING["t"]
    return r_ring_out + THR["gap_factor"] * THR["duct_OD"] + THR["duct_OD"] / 2


def chord(y):
    """Corda ao longo da envergadura (linear da raiz ao propulsor)."""
    y0, y1 = R_BODY + RING["t"], thruster_y()
    s = min(max((y - y0) / (y1 - y0), 0.0), 1.0)
    return WING["c_root"] + (WING["c_tip"] - WING["c_root"]) * s


def naca_half_thickness(xi, tc):
    """Semiespessura NACA 00xx (bordo de fuga fechado) em fração da corda."""
    return 5 * tc * (0.2969 * math.sqrt(max(xi, 0)) - 0.1260 * xi - 0.3516 * xi ** 2 + 0.2843 * xi ** 3 - 0.1036 * xi ** 4)
