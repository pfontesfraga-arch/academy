#!/usr/bin/env python3
"""ORLA P02.1 — Twin Wing Propulsion: cálculos de engenharia naval.

Hidrostática por amostragem volumétrica da geometria (mesmos parâmetros que o CAD), curvas GZ transversal e
longitudinal até 180°, resistência ao avanço e à deriva, impulso e binário diferencial, envergadura, esforços na
raiz das asas, energia e autonomia, impacto da propulsão nas medições.

Tudo é PRÉ-DIMENSIONAMENTO com hipóteses declaradas em p02_params.py; validar em tanque (docs P02.1 §ensaios).
Uso: python3 p02/p02_naval.py [--md] [--estudo]
"""
import argparse
import math

import numpy as np

import p02_params as P

E, B, R, T, W, K, PR = P.ENV, P.BODY, P.RING, P.THR, P.WING, P.KEEL, P.PRINT
RHO, G, NU = E["rho_w"], E["g"], E["nu"]
OUT = []


def out(s=""):
    OUT.append(s)


# =============================================================== geometria amostrada
class Part:
    """Nuvem de pontos com volume elementar; disp = fração do volume que desloca água; m = massa total."""

    def __init__(self, name, pts, dv, disp, mass=None, rho_mat=None, frac=1.0, color=None):
        self.name, self.pts, self.dv, self.disp = name, pts, dv, disp
        vol = len(pts) * dv
        self.volume = vol
        self.mass = mass if mass is not None else vol * frac * rho_mat

    @property
    def cg(self):
        return self.pts.mean(axis=0)


def box_grid(x0, x1, y0, y1, z0, z1, h):
    xs = np.arange(x0 + h / 2, x1, h)
    ys = np.arange(y0 + h / 2, y1, h)
    zs = np.arange(z0 + h / 2, z1, h)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
    return np.stack([X.ravel(), Y.ravel(), Z.ravel()], axis=1), h ** 3


def cyl_z(r_in, r_out, z0, z1, h):
    p, dv = box_grid(-r_out, r_out, -r_out, r_out, z0, z1, h)
    r = np.hypot(p[:, 0], p[:, 1])
    return p[(r <= r_out) & (r >= r_in)], dv


def cyl_x(r_in, r_out, x0, x1, yc, zc, h):
    p, dv = box_grid(x0, x1, yc - r_out, yc + r_out, zc - r_out, zc + r_out, h)
    r = np.hypot(p[:, 1] - yc, p[:, 2] - zc)
    return p[(r <= r_out) & (r >= r_in)], dv


def naca_vec(xi, tc):
    xi = np.clip(xi, 0, 1)
    return 5 * tc * (0.2969 * np.sqrt(xi) - 0.1260 * xi - 0.3516 * xi ** 2 + 0.2843 * xi ** 3 - 0.1036 * xi ** 4)


def wing_points(side, h):
    y0, y1 = P.R_BODY + R["t"], P.thruster_y()
    p, dv = box_grid(-W["c_root"] / 2, W["c_root"] / 2, y0, y1, W["z"] - 0.01, W["z"] + 0.01, h)
    c = np.array([P.chord(y) for y in p[:, 1]])
    xi = (p[:, 0] + c / 2) / c
    inside = (xi >= 0) & (xi <= 1) & (np.abs(p[:, 2] - W["z"]) <= naca_vec(xi, W["tc"]) * c)
    p = p[inside]
    p[:, 1] *= side
    return p, dv


def keel_points(h):
    zb = -K["H"]
    p, dv = box_grid(-K["c"] / 2, K["c"] / 2, -K["t"], K["t"], zb, -0.010, h)
    xi = (p[:, 0] + K["c"] / 2) / K["c"]
    inside = np.abs(p[:, 1]) <= naca_vec(xi, K["t"] / K["c"]) * K["c"]
    cz0, cz1 = K["cage_z"]
    inside &= ~((p[:, 2] > cz0) & (p[:, 2] < cz1))   # janela substituída pela gaiola aberta
    return p[inside], dv


def build(ballast_mass=1.0, h=0.004):
    parts = []
    rb, H = P.R_BODY, B["H"]
    # corpo estanque: volume deslocado = envelope exterior; massas a seguir
    p, dv = cyl_z(0, rb, 0, H, h)
    parts.append(Part("Corpo estanque (envelope)", p, dv, 1.0, mass=0.0))
    tube_m = math.pi * B["D"] * B["t"] * H * B["rho"]
    p, dv = cyl_z(rb - B["t"], rb, 0, H, h / 2)
    parts.append(Part("Tubo do corpo, ASA impresso maciço", p, dv, 0.0, mass=tube_m))
    p, dv = cyl_z(0, rb, 0, B["cap_bottom_t"], h / 2)
    parts.append(Part("Tampa inferior, ASA impresso maciço", p, dv, 0.0,
                      mass=math.pi * rb ** 2 * B["cap_bottom_t"] * B["cap_bottom_rho"] * 0.85))
    p, dv = cyl_z(0, B["cap_top_D"] / 2, H, H + B["cap_top_t"], h / 2)
    parts.append(Part("Tampa solar (ASA laranja + laminado)", p, dv, 1.0, mass=B["cap_top_mass"]))
    p, dv = cyl_z(rb, rb + R["t"], R["z0"], R["z0"] + R["h"], h / 2)
    parts.append(Part("Anel estrutural (ASA)", p, dv, PR["fill"], rho_mat=PR["rho_ASA"], frac=PR["fill"]))
    p, dv = cyl_z(0, R["spider_D"] / 2, -R["spider_t"], 0.0, h / 2)
    parts.append(Part("Aranha inferior do anel (ASA)", p, dv, 0.95, rho_mat=PR["rho_ASA"], frac=0.95 * PR["fill"]))
    yt = P.thruster_y()
    for s, lado in ((1, "BB"), (-1, "EB")):
        p, dv = wing_points(s, h / 2)
        parts.append(Part(f"Asa {lado} (ASA)", p, dv, PR["fill"], rho_mat=PR["rho_ASA"], frac=PR["fill"]))
        p, dv = cyl_x(T["duct_ID"] / 2, T["duct_OD"] / 2, -T["duct_L"] / 2, T["duct_L"] / 2, s * yt, W["z"], h / 4)
        parts.append(Part(f"Conduta {lado} (ASA)", p, dv, PR["fill"], rho_mat=PR["rho_ASA"], frac=PR["fill"]))
        p, dv = cyl_x(0, T["motor_D"] / 2, -T["motor_L"] / 2, T["motor_L"] / 2, s * yt, W["z"], h / 4)
        parts.append(Part(f"Propulsor {lado}", p, dv, 1.0, mass=T["mass"]))
    p, dv = keel_points(h / 4)
    parts.append(Part("Quilha (ASA)", p, dv, PR["fill"], rho_mat=PR["rho_ASA"], frac=PR["fill"]))
    rod_m = math.pi / 4 * (K["rod_D"] ** 2 - K["rod_d"] ** 2) * (K["H"] - R["spider_t"]) * 1550
    p = np.array([[sum(K["rod_x"]) / 2, 0.0, -(K["H"] + R["spider_t"]) / 2]])
    parts.append(Part("Espinha da quilha: 2 tubos CF Ø8/6", p, 0.0, 0.0, mass=2 * rod_m))
    cz0, cz1 = K["cage_z"]
    p, dv = box_grid(-K["c"] / 2, K["c"] / 2, -K["cage_W"] / 2, K["cage_W"] / 2, cz0, cz1, h / 2)
    sol = K["cage_solidity"]
    parts.append(Part("Gaiola de sensores (ASA, aberta)", p, dv, sol, rho_mat=PR["rho_ASA"], frac=sol * PR["fill"]))
    # bolbo de lastro: varão de aço Ø50, comprimento ajustado à massa
    L_b = ballast_mass / (K["rho_ballast"] * math.pi * (K["bulb_D"] / 2) ** 2)
    p, dv = cyl_x(0, K["bulb_D"] / 2, -L_b / 2, L_b / 2, 0, -K["H"], h / 4)
    parts.append(Part("Lastro: varão de aço Ø50", p, dv, 1.0, mass=ballast_mass))
    for n, m, z in P.EQUIP:
        parts.append(Part(n, np.array([[0.0, 0.0, z]]), 0.0, 0.0, mass=m))
    return parts


def totals(parts):
    m = sum(p.mass for p in parts)
    cg = sum(p.mass * p.cg for p in parts) / m
    return m, cg


def disp_cloud(parts):
    pts = np.concatenate([p.pts for p in parts if p.disp > 0 and len(p.pts) > 1])
    w = np.concatenate([np.full(len(p.pts), p.dv * p.disp) for p in parts if p.disp > 0 and len(p.pts) > 1])
    return pts, w


def equilibrium(pts, w, vol_target, axis, ang):
    """Roda a nuvem de um ângulo (rad) em torno de x ('T') ou y ('L'); encontra a linha de água por bisseção."""
    c, s = math.cos(ang), math.sin(ang)
    q = pts.copy()
    if axis == "T":
        q[:, 1], q[:, 2] = pts[:, 1] * c - pts[:, 2] * s, pts[:, 1] * s + pts[:, 2] * c
    else:
        q[:, 0], q[:, 2] = pts[:, 0] * c + pts[:, 2] * s, -pts[:, 0] * s + pts[:, 2] * c
    lo, hi = q[:, 2].min(), q[:, 2].max()
    for _ in range(50):
        mid = (lo + hi) / 2
        if w[q[:, 2] < mid].sum() < vol_target:
            lo = mid
        else:
            hi = mid
    sub = q[:, 2] < hi
    cb = (q[sub] * w[sub, None]).sum(axis=0) / w[sub].sum()
    return hi, cb


def rot(v, axis, ang):
    c, s = math.cos(ang), math.sin(ang)
    x, y, z = v
    if axis == "T":
        return np.array([x, y * c - z * s, y * s + z * c])
    return np.array([x * c + z * s, y, -x * s + z * c])


def solve_ballast(z_wl_target, rho=RHO):
    """Massa de lastro tal que a linha de água fique em z_wl_target (corpo direito, água de densidade rho)."""
    mb = 1.0
    for _ in range(12):
        parts = build(mb)
        pts, w = disp_cloud(parts)
        vol = w[pts[:, 2] < z_wl_target].sum()
        m_other = sum(p.mass for p in parts) - mb
        mb_new = vol * rho - m_other
        if abs(mb_new - mb) < 1e-4:
            break
        mb = max(mb_new, 0.05)
    return mb, build(mb)


# =============================================================== resistência hidrodinâmica
def cf_flat(v, L):
    re = max(v * L / NU, 1.0)
    return 1.328 / math.sqrt(re) if re < 5e5 else 0.075 / (math.log10(re) - 2) ** 2


def drag_components(v, z_wl, direction="x"):
    """Lista (componente, N) para velocidade v através da água. direction x = avanço, y = deriva lateral."""
    q = 0.5 * RHO * v * v
    yt = P.thruster_y()
    span = yt - (P.R_BODY + R["t"])
    c_mean = (W["c_root"] + W["c_tip"]) / 2
    sub_body = z_wl - 0.0
    comps = []
    comps.append(("Corpo cilíndrico submerso (escoamento cruzado, Cd 1,0)", q * 1.0 * B["D"] * sub_body))
    comps.append(("Anel estrutural (Cd 1,0)", q * 1.0 * 2 * R["t"] * R["h"]))
    Swing = 2 * 2 * span * c_mean  # área molhada das duas asas (2 faces)
    if direction == "x":
        cdw = cf_flat(v, c_mean) * (1 + 2 * W["tc"] + 60 * W["tc"] ** 4)
        comps.append(("Asas (atrito + forma, de topo)", q * cdw * Swing))
        a_duct = math.pi / 4 * (T["duct_OD"] ** 2 - T["duct_ID"] ** 2)
        a_hub = math.pi / 4 * T["motor_D"] ** 2
        comps.append(("Condutas + cubos (hélices paradas)", 2 * q * (0.6 * a_duct + 0.8 * a_hub)))
        comps.append(("Quilha (de topo: atrito + espessura)", q * (cf_flat(v, K["c"]) * 2 * K["c"] * K["H"] * 1.2
                                                              + 0.3 * K["t"] * K["H"])))
        comps.append(("Gaiola de sensores (solidez 35 %, Cd 1,2)", q * 1.2 * 0.35 * K["cage_W"] * (K["cage_z"][1] - K["cage_z"][0])))
        comps.append(("Bolbo de lastro (fuselado, Cd 0,2)", q * 0.2 * math.pi / 4 * K["bulb_D"] ** 2))
        comps.append(("Sensores e transdutor (Cd 1,0)", q * 1.0 * 0.004))
    else:
        comps.append(("Asas (escoamento ao longo da envergadura: atrito)", q * cf_flat(v, span) * Swing))
        comps.append(("Condutas (de lado, Cd 1,0)", 2 * q * 1.0 * T["duct_OD"] * T["duct_L"]))
        comps.append(("Quilha (de través, placa Cd 1,2)", q * 1.2 * K["c"] * (K["H"] - (K["cage_z"][1] - K["cage_z"][0]))))
        comps.append(("Gaiola de sensores (de lado, solidez 35 %)", q * 1.2 * 0.35 * K["c"] * (K["cage_z"][1] - K["cage_z"][0])))
        comps.append(("Bolbo de lastro (de lado, Cd 1,0)", q * 1.0 * K["bulb_D"] * 0.10))
    return comps


def drag(v, z_wl, direction="x"):
    return sum(f for _, f in drag_components(v, z_wl, direction))


def cda(z_wl, direction):
    return drag(1.0, z_wl, direction) / (0.5 * RHO)


def windage(z_wl):
    """C_D·A aerodinâmico da parte emersa (m²)."""
    fb = B["H"] - z_wl
    return 0.8 * B["D"] * fb + 1.0 * B["cap_top_D"] * B["cap_top_t"] + 1.2 * 0.012 * 0.10  # + antena


# =============================================================== propulsão (teoria da quantidade de movimento)
A_DISK = math.pi / 4 * T["prop_D"] ** 2


def p_elec_for_thrust(Tn, v):
    """Potência elétrica por propulsor para impulso Tn à velocidade de avanço v."""
    if Tn <= 0:
        return 0.0
    w = (-v + math.sqrt(v * v + 2 * Tn / (RHO * A_DISK))) / 2   # velocidade induzida no disco
    p_ideal = Tn * (v + w)
    return max(p_ideal / (T["eta_prop_loss"] * T["eta_motor_esc"]), T["P_min_run"])


def thrust_at_power(Pe, v):
    lo, hi = 0.0, 60.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if p_elec_for_thrust(mid, v) < Pe:
            lo = mid
        else:
            hi = mid
    return lo


def max_speed(z_wl):
    lo, hi = 0.0, 3.0
    for _ in range(60):
        v = (lo + hi) / 2
        t_av = 2 * min(thrust_at_power(T["P_max"], v), T["T_max"])
        if t_av > drag(v, z_wl):
            lo = v
        else:
            hi = v
    return lo


def p_transit(v, z_wl):
    """Potência elétrica total para navegar a v (dois propulsores)."""
    return 2 * p_elec_for_thrust(drag(v, z_wl) / 2, v)


def k_yaw_coef(z_wl):
    """Coeficiente de amortecimento de guinada K (m^5): Q = 0,5·ρ·K·ω·|ω| [E]."""
    yt = P.thruster_y()
    k = (1.2 * K["H"] * 2 * (K["c"] / 2) ** 4 / 4 * 0.6        # quilha (0,6: janela da gaiola mais aberta)
         + 2 * 0.6 * math.pi / 4 * (T["duct_OD"] ** 2 - T["duct_ID"] ** 2) * yt ** 3
         + 2 * 0.8 * math.pi / 4 * T["motor_D"] ** 2 * yt ** 3
         + 1.0 * B["D"] * z_wl * (B["D"] / 2) ** 3 * 0.1)      # corpo (atrito, 10 % de placa equivalente) [H]
    k += (1.2 * 0.35 * K["cage_W"] * (K["cage_z"][1] - K["cage_z"][0]) * (K["c"] / 2) ** 3 / 4
          + 1.0 * K["bulb_D"] * 2 * (0.076) ** 4 / 4)          # gaiola e bolbo de lado
    return k


def design():
    """Ponto de projeto: linha de água, lastro, massa, CG e inércias."""
    yt = P.thruster_y()
    d_min = T["prop_D"] / 2 + T["prop_D"] + 0.5 * E["hs"] * 0.7 + (yt + T["duct_OD"] / 2) * math.sin(math.radians(10))
    z_wl = W["z"] + d_min
    mb, parts = solve_ballast(z_wl)
    m, cg = totals(parts)
    i_zz = sum(p.mass * ((p.pts[:, 0]) ** 2 + (p.pts[:, 1]) ** 2).mean() for p in parts if p.mass > 0)
    return dict(yt=yt, d_min=d_min, z_wl=z_wl, mb=mb, parts=parts, m=m, cg=cg, i_zz=i_zz)


# =============================================================== estrutura da raiz da asa
def naca_section(c, tc, hole_d=0.0, hole_x=0.30, n=400):
    """Propriedades da secção maciça NACA (área, I em torno do eixo da corda e em torno do eixo vertical)."""
    xi = np.linspace(0, 1, n)
    yt = naca_vec(xi, tc) * c
    x = xi * c
    dx = x[1] - x[0]
    A = np.sum(2 * yt) * dx
    xc = np.sum(2 * yt * x) * dx / A
    I_chord = np.sum(2 * yt ** 3 / 3) * dx              # flexão vertical (eixo fraco)
    I_vert = np.sum(2 * yt * (x - xc) ** 2) * dx        # flexão no plano horizontal (impulso)
    if hole_d:
        ah = math.pi / 4 * hole_d ** 2
        A -= ah
        I_chord -= math.pi * hole_d ** 4 / 64
        I_vert -= math.pi * hole_d ** 4 / 64 + ah * (hole_x * c - xc) ** 2
    return A, I_chord, I_vert, yt.max(), max(xc, c - xc)


# =============================================================== relatório
def corpo_impresso(z_wl, m):
    """Verificação do corpo estanque impresso (tubo em 2 segmentos + tampa inferior) — ADR-P02-08."""
    out("### 6d. Corpo e tampa inferior impressos (ADR-P02-08)")
    out()
    r, t, D = B["D"] / 2, B["t"], B["D"]
    rm = r - t / 2
    h_op = z_wl                    # base do corpo abaixo da linha de água, flutuação direita
    h_des = 1.0                    # [H] coluna de projeto: ondas, virar e endireitar, manuseamento
    E_wet, nu = 1.2e9, 0.35        # [D] ASA ≈ 2 GPa seco; [H] −40 % para água, temperatura e fluência
    sig_lim = 40e6 * 0.6 / 3       # mesmo critério das asas (8 MPa)
    p_cr = 2 * E_wet / (1 - nu ** 2) * (t / D) ** 3   # encurvadura de tubo longo sob pressão exterior
    out("| Verificação | Valor | Limite / margem |")
    out("|---|---:|---|")
    for name, h in (("operação (base a %.0f mm)" % (h_op * 1e3), h_op), ("projeto (coluna 1,0 m)", h_des)):
        p = RHO * G * h
        out(f"| Pressão exterior, {name} | {p / 1e3:.1f} kPa | encurvadura {p_cr / 1e3:.0f} kPa → SF {p_cr / p:.0f} |")
        out(f"| Tensão circunferencial, {name} | {p * r / t / 1e6:.2f} MPa | {sig_lim / 1e6:.0f} MPa |")
    # flexão do corpo acima da braçadeira: arrasto lateral do corpo a 0,5 m/s distribuído entre z = 0,05 e a LA
    f_body = 0.5 * RHO * 0.5 ** 2 * 1.0 * D * (z_wl - R["h"])   # Cd 1,0, como em drag_components
    M = f_body * (z_wl - R["h"]) / 2
    Zs = math.pi * rm ** 2 * t
    out(f"| Flexão do corpo acima da braçadeira (0,5 m/s) | {M / Zs / 1e6:.3f} MPa entre camadas | {sig_lim / 2e6:.0f} MPa (½ entre camadas) |")
    lap_A = 2 * math.pi * rm * B["lap"]
    F_lift = 2 * m * G                      # [H] levantar pela tampa solar com fator dinâmico 2
    out(f"| Junta colada (levantar {m:.1f} kg pela tampa, ×2) | {F_lift / lap_A / 1e3:.0f} kPa de corte | "
        f"epóxi em ASA ≥ 2 MPa [H] |")
    out()
    out(f"Os esforços no corpo são muito baixos: a carga das asas e da quilha passa pelas braçadeiras e pela aranha, não pelo "
        f"tubo. O que decide o corpo impresso é a **estanquidade**, não a resistência: parede maciça de {t * 1e3:.0f} mm "
        "(8 perímetros de 0,5 mm, sem enchimento), camada 0,2 mm, fluxo ligeiramente acima do nominal, interior revestido "
        "a epóxi; zonas dos O-rings lixadas (as linhas de camada ficam paralelas ao O-ring e não abrem caminho axial); "
        "face dos passa-cascos impressa contra a mesa. Validar com vácuo + 24 h em água (E-P02-03). "
        f"Com ASA ({B['rho']:.0f} kg/m³) em vez de PVC-U (1400) o corpo fica mais leve e o lastro sobe para manter a "
        "imersão dos propulsores (ver §2). **Só para a plataforma de superfície P02**: a garrafa V0.1 a 50 m não pode usar "
        "um corpo impresso.")


def report(md, study):
    yt = P.thruster_y()
    y_root = P.R_BODY + R["t"]
    d_min = T["prop_D"] / 2 + T["prop_D"] + 0.5 * E["hs"] * 0.7 + (yt + T["duct_OD"] / 2) * math.sin(math.radians(10))
    z_wl = W["z"] + d_min
    mb, parts = solve_ballast(z_wl)
    m, cg = totals(parts)
    pts, w = disp_cloud(parts)
    vol = m / RHO

    out("## 1. Arquitetura dimensional (resultado do dimensionamento)")
    out()
    out(f"* Corpo: tubo impresso em ASA maciço Ø{B['D'] * 1e3:.0f} × {B['t'] * 1e3:.1f} mm, altura {B['H'] * 1e3:.0f} mm, em 2 segmentos "
        f"colados; tampa inferior impressa; tampa solar Ø{B['cap_top_D'] * 1e3:.0f} mm.")
    out(f"* Eixo dos propulsores a y = ±{yt * 1e3:.0f} mm → **distância entre eixos {2 * yt * 1e3:.0f} mm**, "
        f"envergadura total (exterior das condutas) **{2 * (yt + T['duct_OD'] / 2) * 1e3:.0f} mm**.")
    out(f"* Asas NACA 00{int(W['tc'] * 100)}: corda {W['c_root'] * 1e3:.0f} → {W['c_tip'] * 1e3:.0f} mm, espessura máx. "
        f"{W['tc'] * W['c_root'] * 1e3:.1f} → {W['tc'] * W['c_tip'] * 1e3:.1f} mm, vão livre por asa {(yt - y_root) * 1e3:.0f} mm, "
        f"longarina-conduta de carbono Ø{W['spar_OD'] * 1e3:.0f}/{W['spar_ID'] * 1e3:.0f} mm.")
    out(f"* Quilha: {K['H'] * 1e3:.0f} mm abaixo da base do corpo, corda {K['c'] * 1e3:.0f} mm, espessura {K['t'] * 1e3:.0f} mm; "
        f"gaiola de sensores entre z = {K['cage_z'][0] * 1e3:.0f} e {K['cage_z'][1] * 1e3:.0f} mm.")
    out(f"* **Imersão mínima do eixo dos propulsores** = R_hélice + 1·D_hélice + 0,5·Hs·0,7 (resposta relativa [H]) + "
        f"subida da ponta a 10° de balanço = {d_min * 1e3:.0f} mm → linha de água de projeto a z = {z_wl * 1e3:.0f} mm.")
    out(f"* Lastro resolvido pelo equilíbrio: **{mb:.2f} kg** de aço (varão Ø{K['bulb_D'] * 1e3:.0f} × "
        f"{mb / (K['rho_ballast'] * math.pi * (K['bulb_D'] / 2) ** 2) * 1e3:.0f} mm).")
    out()
    out("## 2. Massas, centro de gravidade e centro de impulsão (água salgada, corpo direito)")
    out()
    out("| Componente | Massa (kg) | z CG (mm) |")
    out("|---|---:|---:|")
    for p in parts:
        if p.mass > 0:
            out(f"| {p.name} | {p.mass:.3f} | {p.cg[2] * 1e3:.0f} |")
    out(f"| **Total** | **{m:.2f}** | **{cg[2] * 1e3:.0f}** |")
    _, cb = equilibrium(pts, w, vol, "T", 0.0)
    awp = math.pi * P.R_BODY ** 2
    bm = (math.pi * B["D"] ** 4 / 64) / vol
    gm = cb[2] + bm - cg[2]
    fb = B["H"] - z_wl
    v_total = w.sum()
    reserve = (v_total - vol) / vol
    out()
    out(f"* Deslocamento: {m:.2f} kg ({vol * 1e3:.2f} L). CG z = {cg[2] * 1e3:.0f} mm; **CB z = {cb[2] * 1e3:.0f} mm**; "
        f"CG {(cb[2] - cg[2]) * 1e3:.0f} mm abaixo do CB.")
    out(f"* BM = I/∇ = {bm * 1e3:.1f} mm (plano de água pequeno: a estabilidade vem do lastro baixo, como numa boia spar).")
    out(f"* **GM transversal = GM longitudinal ≈ {gm * 1e3:.0f} mm** (plano de água circular; asas e quilha não cortam a superfície).")
    out(f"* Bordo livre {fb * 1e3:.0f} mm + tampa {B['cap_top_t'] * 1e3:.0f} mm; reserva de flutuabilidade "
        f"{reserve:.0%} do deslocamento (volume estanque total {v_total * 1e3:.2f} L).")
    out(f"* Em água doce (ρ 1000) a linha de água sobe "
        f"{(equilibrium(pts, w, m / E['rho_w_fresh'], 'T', 0.0)[0] - z_wl) * 1e3:.0f} mm → imersão dos propulsores maior (lado seguro).")
    out()
    # ---- GZ
    out("## 3. Estabilidade transversal e longitudinal, autorrecuperação")
    out()
    out("| Ângulo (°) | GZ transversal (mm) | GZ longitudinal (mm) | Momento de endireitamento T (N·m) |")
    out("|---:|---:|---:|---:|")
    gzs = {}
    for ang in (0, 5, 10, 20, 30, 45, 60, 90, 120, 150, 170, 175):
        row = []
        for ax in ("T", "L"):
            a = math.radians(ang)
            _, cbr = equilibrium(pts, w, vol, ax, a)
            g_r = rot(cg, ax, a)
            gz = (g_r[1] - cbr[1]) if ax == "T" else (cbr[0] - g_r[0])
            row.append(gz)
        gzs[ang] = row
        out(f"| {ang} | {row[0] * 1e3:+.1f} | {row[1] * 1e3:+.1f} | {row[0] * m * G:+.2f} |")
    ok_t = all(v[0] > 0 for a, v in gzs.items() if 0 < a < 180)
    ok_l = all(v[1] > 0 for a, v in gzs.items() if 0 < a < 180)
    out()
    out(f"* GZ positivo de 0° a 175° — transversal: **{'sim' if ok_t else 'NÃO'}**; longitudinal: **{'sim' if ok_l else 'NÃO'}** → "
        f"{'a plataforma **autorrecupera de qualquer ângulo** (a posição invertida é equilíbrio instável).' if ok_t and ok_l else 'REVER lastro.'}")
    i_xx = sum(p.mass * ((p.pts[:, 1] - cg[1]) ** 2 + (p.pts[:, 2] - cg[2]) ** 2).mean() for p in parts if p.mass > 0)
    i_zz = sum(p.mass * ((p.pts[:, 0]) ** 2 + (p.pts[:, 1]) ** 2).mean() for p in parts if p.mass > 0)
    t_roll = 2 * math.pi * math.sqrt(i_xx * 1.3 / (m * G * gm))
    a33 = 2 * RHO * math.pi * (((W["c_root"] + W["c_tip"]) / 2) / 2) ** 2 * (yt - y_root) + RHO * math.pi / 4 * 0.06 ** 2 * 0.07
    t_heave = 2 * math.pi * math.sqrt((m + a33) / (RHO * G * awp))
    out(f"* Lastro mínimo só por estabilidade seria muito menor: o lastro de {mb:.2f} kg é ditado pelo **calado** necessário à "
        "imersão dos propulsores; a sua posição na ponta da quilha transforma esse peso obrigatório em estabilidade.")
    out(f"* Período natural de balanço ≈ {t_roll:.1f} s (I_xx = {i_xx:.3f} kg·m², +30 % inércia adicionada [H]); "
        f"de arfagem vertical ≈ {t_heave:.2f} s (massa adicionada das asas ≈ {a33:.2f} kg). Ondulação curta em águas "
        f"protegidas tem T ≈ 1–2 s: ambos os períodos estão nessa gama (**risco de ressonância**); as asas e o anel funcionam como "
        "placas de amortecimento de arfagem e a quilha amortece o balanço — confirmar a resposta em tanque de ondas (E-P02-05).")
    # vento / trim
    U = E["wind_op"]
    f_wind = 0.5 * E["rho_a"] * windage(z_wl) * U ** 2
    z_wind = z_wl + (B["H"] + B["cap_top_t"] - z_wl) / 2
    z_lat = (z_wl * B["D"] * z_wl / 2 + K["c"] * K["H"] * (-K["H"] / 2)) / (z_wl * B["D"] + K["c"] * K["H"])
    heel = math.degrees(f_wind * (z_wind - z_lat) / (m * G * gm))
    out(f"* Vento de {U:.0f} m/s: força {f_wind:.2f} N, adornamento estático ≈ {heel:.1f}°.")
    v_tr = E["v_transit"]
    d_tr = drag(v_tr, z_wl)
    z_drag = z_lat
    trim = math.degrees(d_tr * (z_drag - W["z"]) / (m * G * gm))
    out(f"* Trânsito a {v_tr} m/s: impulso {d_tr:.2f} N aplicado a z = {W['z'] * 1e3:.0f} mm, centro de resistência a "
        f"z ≈ {z_drag * 1e3:.0f} mm → caimento ≈ {trim:+.1f}° (proa {'para cima' if trim > 0 else 'para baixo'}).")
    out()
    # ---- resistência
    out("## 4. Resistência ao avanço e à deriva")
    out()
    out("| Componente | Avanço a 0,5 m/s (N) | Deriva lateral a 0,2 m/s (N) |")
    out("|---|---:|---:|")
    cx = drag_components(0.5, z_wl, "x")
    cy = drag_components(0.2, z_wl, "y")
    names = [n for n, _ in cx] + [n for n, _ in cy if n not in [a for a, _ in cx]]
    dx, dy = dict(cx), dict(cy)
    for n in names:
        out(f"| {n} | {dx.get(n, float('nan')):.3f} | {dy.get(n, float('nan')):.3f} |".replace("nan", "—"))
    out(f"| **Total** | **{sum(dx.values()):.2f}** | **{sum(dy.values()):.2f}** |")
    out()
    cdx, cdy = cda(z_wl, "x"), cda(z_wl, "y")
    out(f"* C_D·A: avanço {cdx * 1e4:.0f} cm², lateral {cdy * 1e4:.0f} cm² (a quilha dá {cdy / cdx:.1f}× mais resistência "
        "lateral → estabilidade de rumo e menor abatimento).")
    wa = windage(z_wl)
    out("* **Deriva provocada pelo vento** (equilíbrio arrasto aerodinâmico = arrasto hidrodinâmico; corrente nula):")
    out()
    out("| Vento (m/s) | Deriva de proa ao vento (cm/s) | Deriva de través (cm/s) | Coeficiente de abatimento |")
    out("|---:|---:|---:|---:|")
    for U in (2, 4, 6, 8):
        fa = 0.5 * E["rho_a"] * wa * U ** 2
        vx = math.sqrt(fa / (0.5 * RHO * cdx))
        vy = math.sqrt(fa / (0.5 * RHO * cdy))
        out(f"| {U} | {vx * 100:.1f} | {vy * 100:.1f} | {vy / U:.2%}–{vx / U:.2%} |")
    out()
    out("Em águas paradas a deriva é dominada pelo vento (≈ 1,4–1,8 % da velocidade do vento, conforme a orientação); em rios "
        "e lagoas com corrente, a plataforma deriva com a corrente de superfície.")
    out()
    # ---- propulsão
    out("## 5. Propulsão, binário diferencial e envergadura")
    out()
    vmax = max_speed(z_wl)
    out(f"* Velocidade máxima (2 × {T['P_max']:.0f} W, limite {T['T_max']:.0f} N/propulsor): **{vmax:.2f} m/s**.")
    for v in (0.2, 0.3, 0.5):
        pt = p_transit(v, z_wl)
        out(f"* Navegar a {v} m/s: resistência {drag(v, z_wl):.2f} N, potência elétrica {pt:.1f} W, "
            f"energia {pt / v / 3.6:.2f} Wh/km.")
    t_rev = 0.65 * T["T_max"]
    tau = (T["T_max"] + t_rev) * yt
    k_yaw = k_yaw_coef(z_wl)

    def yaw_rate(tf, tr):
        """Rotação em regime: binário com perda de impulso por avanço (T·(1 − ω·y/v0)) = amortecimento 0,5ρKω²."""
        lo, hi = 0.0, T["v_zero"] / yt
        for _ in range(60):
            om = (lo + hi) / 2
            drive = (tf + tr) * (1 - om * yt / T["v_zero"]) * yt
            if drive > 0.5 * RHO * k_yaw * om ** 2:
                lo = om
            else:
                hi = om
        return lo

    i_zz_eff = i_zz * 1.5
    om_max = yaw_rate(T["T_max"], t_rev)
    out(f"* **Binário de rotação por impulso diferencial**: τ = (T_vante + T_ré)·y = ({T['T_max']:.0f} + {t_rev:.1f}) N × "
        f"{yt:.3f} m = **{tau:.2f} N·m** (marcha-atrás a 65 % [H]).")
    out("* Binário por diferencial de impulso: " + ", ".join(f"ΔT {dt} N → {dt * yt:.2f} N·m" for dt in (0.1, 0.5, 1, 2, 4)) + ".")
    out(f"* Inércia de guinada I_zz ≈ {i_zz:.3f} kg·m² (+50 % de inércia adicionada [H]); amortecimento de guinada muito baixo "
        f"(corpo quase axissimétrico, quilha curta). Limite teórico de rotação com binário máximo ≈ {math.degrees(om_max):.0f}°/s "
        "(limitado pela perda de impulso das hélices em avanço) — **a autoridade de guinada é largamente excedentária**.")
    w_cmd = math.radians(30)
    dt_need = (i_zz_eff * w_cmd / 1.0 + 0.5 * RHO * k_yaw * w_cmd ** 2) / yt
    out(f"* Consequência para o controlo: atingir 30°/s em 1 s exige apenas ΔT ≈ {dt_need:.2f} N "
        f"({dt_need / T['T_max']:.1%} do impulso máximo). O controlador limita a taxa de guinada a 30°/s e precisa de **resolução "
        "fina de impulso a baixa rotação** — ponto fraco dos ESC sem sensores (arranque e rotação mínima): usar ESC com controlo "
        "a baixa rotação (ou sensores de Hall) e corrigir rumo preferencialmente com diferencial sobre um avanço comum.")
    out()
    if study:
        out("### Estudo da envergadura (folga propulsor–anel em múltiplos do OD da conduta)")
        out()
        out("| Folga (×OD) | y eixo (mm) | Envergadura total (mm) | Binário máx. (N·m) | Rotação (°/s) | M raiz manuseamento (N·m) | Arrasto asas a 0,5 m/s (N) | Subida da ponta a 10° (mm) |")
        out("|---:|---:|---:|---:|---:|---:|---:|---:|")
        g0 = T["gap_factor"]
        for gf in (0.25, 0.5, 1.0, 1.5, 2.0, 3.0):
            T["gap_factor"] = gf
            y = P.thruster_y()
            tq = (T["T_max"] + t_rev) * y
            kk = k_yaw - 2 * (0.6 * math.pi / 4 * (T["duct_OD"] ** 2 - T["duct_ID"] ** 2) + 0.8 * math.pi / 4 * T["motor_D"] ** 2) * (yt ** 3 - y ** 3)
            om = math.degrees(math.sqrt(tq / (0.5 * RHO * kk)))
            mroot = 1.5 * m * G * (y - y_root)
            wd = next(f for n, f in drag_components(0.5, z_wl, "x") if n.startswith("Asas"))
            out(f"| {gf} | {y * 1e3:.0f} | {2 * (y + T['duct_OD'] / 2) * 1e3:.0f} | {tq:.2f} | {om:.0f} | {mroot:.1f} | {wd:.3f} | "
                f"{(y + T['duct_OD'] / 2) * math.sin(math.radians(10)) * 1e3:.0f} |")
        T["gap_factor"] = g0
        out()
        out("Critério adotado: folga ≥ 1,0 × OD (escoamento de entrada/saída da conduta não obstruído pelo corpo e afastamento "
            "da esteira do corpo). Abaixo de 0,5 × OD a interferência é provável; acima de 1,5 × OD o binário cresce pouco face "
            "ao momento na raiz, à imersão necessária e ao volume de transporte. **Envergadura ideal: folga 1,0 × OD.**")
        out()
    # ---- estrutura
    out("## 6. Esforços estruturais na raiz das asas")
    out()
    arm = yt - y_root
    E_asa, E_cf = 2.0e9 * PR["fill"] ** 0.5, 70e9   # [H] FDM ASA ~2 GPa (enchimento parcial reduz), tubo CF ~70 GPa
    A, Ic, Iv, tmax, xmax = naca_section(W["c_root"], W["tc"], hole_d=W["spar_OD"],
                                         hole_x=0.5 - W["spar_x"] / W["c_root"])
    I_cf = math.pi * (W["spar_OD"] ** 4 - W["spar_ID"] ** 4) / 64
    share_cf = E_cf * I_cf / (E_cf * I_cf + E_asa * Ic)
    cases = [
        ("C1 Impulso máximo (horizontal)", T["T_max"] * arm, "H"),
        ("C2 Peso do propulsor na água + arfagem (vertical)", (T["mass"] * G * 0.7 + 0.5 * RHO * 0.5 ** 2 * 1.2 * W["c_tip"] * arm) * arm, "V"),
        ("C3 Manuseamento: plataforma levantada por uma ponta, ×1,5 (vertical)", 1.5 * m * G * arm, "V"),
        ("C4 Choque lateral na conduta 50 N (horizontal)", 50 * arm, "H"),
    ]
    out(f"Secção da raiz: NACA 00{int(W['tc'] * 100)}, corda {W['c_root'] * 1e3:.0f} mm, furo Ø{W['spar_OD'] * 1e3:.0f} para a longarina. "
        f"I (flexão vertical) = {Ic * 1e12:.0f} mm⁴; I (flexão horizontal) = {Iv * 1e12:.0f} mm⁴. Braço = {arm * 1e3:.0f} mm.")
    out()
    out("| Caso | Momento (N·m) | σ só ASA impresso (MPa) | σ ASA com longarina CF (MPa) | σ no tubo CF (MPa) |")
    out("|---|---:|---:|---:|---:|")
    sig_lim = 40 * 0.6 / 3
    worst = 0
    for name, M, d in cases:
        if d == "V":
            s_only = M * tmax / Ic
            s_asa = M * (1 - share_cf) * tmax / Ic
            s_cf = M * share_cf * (W["spar_OD"] / 2) / I_cf
        else:
            s_only = M * xmax / Iv
            s_asa = s_only * 0.95
            s_cf = 0.0
        worst = max(worst, s_only)
        out(f"| {name} | {M:.2f} | {s_only / 1e6:.1f} | {s_asa / 1e6:.1f} | {s_cf / 1e6:.0f} |")
    out()
    out(f"Tensão admissível de projeto para ASA/PETG impresso na água: 40 MPa (tração no plano das camadas [D]) × 0,6 "
        f"(água, UV, fluência) / SF 3 ≈ **{sig_lim:.0f} MPa**. Pior caso sem reforço: {worst / 1e6:.1f} MPa → "
        f"{'cumpre' if worst / 1e6 < sig_lim else 'NÃO cumpre'}. A longarina de carbono absorve {share_cf:.0%} da flexão vertical; "
        "mantém-se como **reforço recomendado** (choques, fluência, rigidez) e conduta de cabos. Imprimir as asas deitadas "
        "(camadas no plano corda-envergadura) e com ≥ 4 perímetros.")
    defl = 1.5 * m * G * arm ** 3 / (3 * (E_asa * Ic + E_cf * I_cf))
    out(f"* Flecha da ponta no caso C3: {defl * 1e3:.1f} mm.")
    _, _, _, t_tip, _ = naca_section(W["c_tip"], W["tc"])
    out(f"* Espessura da ponta {t_tip * 2e3:.1f} mm para longarina Ø{W['spar_OD'] * 1e3:.0f} → parede mínima "
        f"{(t_tip * 2 - W['spar_OD']) / 2 * 1e3:.1f} mm (por isso a corda da ponta foi fixada em {W['c_tip'] * 1e3:.0f} mm).")
    # ---- ligação amovível asa ↔ braçadeira
    out()
    out("### 6c. Ligação amovível asa ↔ braçadeira (caso C3)")
    out()
    tx0, tx1, tt = W["tongue"]
    b_t = tx1 - tx0
    I_t = b_t * tt ** 3 / 12
    L_s = W["pad"] + R["t"] - 0.002                    # encaixe da longarina na sapata + parede do anel
    M3 = 1.5 * m * G * arm
    sh_sp = E_cf * I_cf / (E_cf * I_cf + E_asa * I_t)
    s_sp = M3 * sh_sp * (W["spar_OD"] / 2) / I_cf
    s_t = M3 * (1 - sh_sp) * (tt / 2) / I_t
    F_b = M3 * sh_sp / (2 / 3 * L_s)
    p_b = 2 * F_b / (W["spar_OD"] * L_s)
    s_t_only = M3 * (tt / 2) / I_t
    out(f"A lingueta sozinha ({b_t * 1e3:.0f} × {tt * 1e3:.0f} mm) teria σ = {s_t_only / 1e6:.0f} MPa no caso C3 → **não serve como "
        f"ligação estrutural**. Solução adotada: a longarina CF Ø{W['spar_OD'] * 1e3:.0f}/{W['spar_ID'] * 1e3:.0f} sai da raiz e "
        f"encaixa {L_s * 1e3:.0f} mm na sapata da braçadeira (sapata de {W['pad'] * 1e3:.0f} mm em perfil NACA); a lingueta só "
        "impede a rotação em torno da longarina e recebe os 2 parafusos M5 verticais.")
    out()
    out("| Grandeza (caso C3) | Valor | Limite |")
    out("|---|---:|---|")
    out(f"| Fração do momento na longarina | {sh_sp:.0%} | — |")
    out(f"| σ na longarina CF | {s_sp / 1e6:.0f} MPa | > 600 MPa flexão [D] → SF > {600e6 / s_sp:.1f} |")
    out(f"| σ na lingueta | {s_t / 1e6:.1f} MPa | 8 MPa |")
    out(f"| Pressão de contacto da longarina no encaixe (pico, distribuição triangular) | {p_b / 1e6:.1f} MPa | 8 MPa (ASA, água, SF 3) |")
    out(f"| Corte nos 2 M5 (retenção axial e torção) | < {T['T_max'] * arm / 0.011 / 2:.0f} N | M5 A4-70 ≫ 1 kN |")
    out()
    out("A ligação é também o **fusível mecânico**: numa pancada acima do projeto cede a asa impressa (peça barata) e não o "
        "corpo estanque. Regra de manuseamento: levantar pela pega da tampa ou pelo corpo, nunca pelas condutas.")
    out()
    # ---- quilha
    out("### 6b. Quilha: raiz na aranha (flexão lateral, eixo fraco)")
    out()
    mb_ = [q for q in parts if q.name.startswith("Lastro")][0].mass
    vb = mb_ / K["rho_ballast"]
    w_wet = (mb_ - RHO * vb) * G
    Lk = K["H"]
    Ak, Ik, Ivk, tk, _ = naca_section(K["c"], K["t"] / K["c"])
    I_rod = math.pi * (K["rod_D"] ** 4 - K["rod_d"] ** 4) / 64          # tubos sobre a linha neutra (corda)
    share_rod = 2 * E_cf * I_rod / (2 * E_cf * I_rod + E_asa * Ik)
    kcases = [
        ("K1 Deitada a 90° na água, ×2 dinâmico", 2 * w_wet * Lk),
        ("K2 Manuseamento: deitada fora de água, ×1,5", 1.5 * mb_ * G * Lk),
        ("K3 Encalhe/choque lateral 50 N no bolbo", 50 * Lk),
        ("K4 Arrasto lateral a 0,5 m/s (deriva rápida)", 0.5 * RHO * 0.25 * (1.2 * K["t"] * Lk + 1.0 * K["bulb_D"] * K["bulb_L"]) * Lk * 0.6),
    ]
    out(f"Secção da quilha NACA 00{round(K['t'] / K['c'] * 100)} corda {K['c'] * 1e3:.0f} mm: I = {Ik * 1e12:.0f} mm⁴ (impresso) "
        f"+ 2 tubos CF Ø{K['rod_D'] * 1e3:.0f}/{K['rod_d'] * 1e3:.0f} (I = {I_rod * 1e12:.0f} mm⁴ cada). Os tubos levam "
        f"{share_rod:.0%} da flexão. Peso submerso do lastro {w_wet:.1f} N; braço {Lk * 1e3:.0f} mm.")
    out()
    out("| Caso | Momento (N·m) | σ só impresso (MPa) | σ impresso c/ espinha (MPa) | σ nos tubos CF (MPa) | Flecha (mm) |")
    out("|---|---:|---:|---:|---:|---:|")
    k_worst = 0
    for name, M in kcases:
        s0 = M * tk / Ik
        s1 = M * (1 - share_rod) * tk / Ik
        sr = M * share_rod / 2 * (K["rod_D"] / 2) / I_rod
        f = M * Lk ** 2 / (2 * (E_asa * Ik + 2 * E_cf * I_rod))
        k_worst = max(k_worst, s1)
        out(f"| {name} | {M:.2f} | {s0 / 1e6:.1f} | {s1 / 1e6:.1f} | {sr / 1e6:.0f} | {f * 1e3:.1f} |")
    out()
    out(f"Uma quilha maciça impressa numa só peça ficaria abaixo de {sig_lim:.0f} MPa, mas (a) 300 mm não cabem na maioria das "
        "mesas de impressão (≤ 256 mm), (b) impressa na vertical a flexão atua entre camadas (≈ metade da resistência) e (c) a "
        f"flecha seria {1 / (1 - share_rod):.1f}× maior. **Decisão: espinha de 2 tubos CF Ø8/6** (resistência à flexão > 600 MPa [D]) que leva toda a "
        "carga nas juntas; a carenagem é feita em segmentos enfiados nos tubos (impressão deitada, sem suportes) e fica a "
        f"≤ {k_worst / 1e6:.1f} MPa nas zonas contínuas. Os tubos entram 20 mm em furos cegos do lastro, "
        "colados com epóxi; lastro pintado/epoxi para isolar o contacto carbono–aço em água salgada (corrosão galvânica).")
    out()
    corpo_impresso(z_wl, m)
    out()
    # ---- energia
    out("## 7. Energia e autonomia")
    out()
    en = P.ENERGY
    a_cap = math.pi / 4 * B["cap_top_D"] ** 2
    wp = a_cap * en["solar_eff_area"] * 1000
    usable = en["batt_Wh"] * en["batt_usable"]
    hotel_day = en["hotel_W"] * 24
    out(f"* Painel integrado na tampa Ø{B['cap_top_D'] * 1e3:.0f} mm: {a_cap * 1e4:.0f} cm² × {en['solar_eff_area']:.0%} → "
        f"**{wp:.1f} Wp** [E]. Bateria 3S2P: {en['batt_Wh']:.0f} Wh nominais, {usable:.0f} Wh utilizáveis.")
    out(f"* Consumo base (sem propulsão): {en['hotel_W']} W → {hotel_day:.1f} Wh/dia; autonomia só com bateria "
        f"{usable / hotel_day:.0f} dias. Alcance só com bateria: {usable / (p_transit(0.3, z_wl) / 0.3 / 3.6):.0f} km a 0,3 m/s, "
        f"{usable / (p_transit(0.5, z_wl) / 0.5 / 3.6):.0f} km a 0,5 m/s.")
    out()
    out("| Mês | Energia solar (Wh/dia) | Excedente para propulsão (Wh/dia) | Deriva média sustentável só com sol (cm/s) | Trânsito possível (km/dia, 0,3 m/s) |")
    out("|---|---:|---:|---:|---:|")

    def v_return(vd):
        """Velocidade de regresso que minimiza a energia por metro, P(v)/v, com v ≥ 1,5·v_deriva."""
        cands = [v for v in np.arange(0.10, 0.80, 0.01) if v >= 1.5 * vd]
        return min(cands, key=lambda v: p_transit(v, z_wl) / v)

    def p_hold_avg(vd):
        vr = v_return(vd)
        return p_transit(vr, z_wl) * vd / vr


    for mes, ghi in en["ghi"].items():
        e_sol = a_cap * en["solar_eff_area"] * ghi * 1000 * en["solar_derate"]
        sur = e_sol - hotel_day
        lo, hi = 0.0, 0.5
        for _ in range(40):
            mid = (lo + hi) / 2
            if p_hold_avg(mid) * 24 < sur:
                lo = mid
            else:
                hi = mid
        km = max(sur, 0) / (p_transit(0.3, z_wl) / 0.3 / 3.6)
        out(f"| {mes} | {e_sol:.1f} | {sur:+.1f} | {lo * 100:.1f} | {km:.1f} |")
    out()
    v_eco = min(np.arange(0.10, 0.80, 0.01), key=lambda v: p_transit(v, z_wl) / v)
    out(f"* **Velocidade económica** (mínimo de energia por km, com o mínimo de potência de rotação dos ESC): "
        f"{v_eco:.2f} m/s → {p_transit(v_eco, z_wl) / v_eco / 3.6:.2f} Wh/km.")
    out()
    out("### Estudo do diâmetro da tampa solar")
    out()
    out("| Tampa Ø (mm) | Wp [E] | Dezembro (Wh/dia) | Excedente dez. (Wh/dia) | Excedente médio anual (Wh/dia) | Deriva a 6 m/s de vento (cm/s) | Δ massa tampa (kg) |")
    out("|---:|---:|---:|---:|---:|---:|---:|")
    for dcap in (0.176, 0.220, 0.260):
        ac = math.pi / 4 * dcap ** 2
        e_dec = ac * en["solar_eff_area"] * en["ghi"]["dezembro"] * 1000 * en["solar_derate"]
        e_avg = ac * en["solar_eff_area"] * en["ghi"]["média anual"] * 1000 * en["solar_derate"]
        wa2 = windage(z_wl) + 1.0 * (dcap - B["cap_top_D"]) * B["cap_top_t"]
        vx = math.sqrt(0.5 * E["rho_a"] * wa2 * 36 / (0.5 * RHO * cdx))
        dm = 0.30 * (ac / a_cap - 1)
        out(f"| {dcap * 1e3:.0f} | {ac * en['solar_eff_area'] * 1000:.1f} | {e_dec:.1f} | {e_dec - hotel_day:+.1f} | "
            f"{e_avg - hotel_day:+.1f} | {vx * 100:.1f} | {dm:+.2f} |")
    out()
    out("Decisão provisória P02.1 (ADR-P02-03): protótipo com tampa Ø176 (compacta, menor área ao vento), adequado a ensaios e "
        "missões de dias; consumo base de inverno a reduzir para ≤ 0,12 W. A simulação de manutenção de posição "
        "(p02_station_keeping.py) dá 18–37 Wh/dia com vento de 3–8 m/s: operação contínua só com sol exigiria ≈ 5–10 Wp "
        "(tampa Ø250–360 com 52 % de cobertura de células) — **diâmetro definitivo decidido depois de medir o consumo real em água**.")
    out()
    out("**Manutenção de posição por deriva + correção** (geocerca: sai do raio exterior → volta ao centro à velocidade "
        "v_r que minimiza P(v)/v, com v_r ≥ 1,5·v_deriva → desliga). Fração de tempo com motores = v_deriva / v_r; potência média = P(v_r)·v_deriva/v_r.")
    out()
    out("| Deriva média (cm/s) | v_r (m/s) | Motores ligados | Potência média propulsão (W) | Energia/dia (Wh) | Dias só com bateria (sem sol) | Manter posição contínuo (W) |")
    out("|---:|---:|---:|---:|---:|---:|---:|")
    for vd in (0.01, 0.02, 0.05, 0.10, 0.20, 0.30):
        vr = v_return(vd)
        pa = p_hold_avg(vd)
        out(f"| {vd * 100:.0f} | {vr:.2f} | {vd / vr:.0%} | {pa:.2f} | {pa * 24:.0f} | {usable / (pa * 24 + hotel_day):.1f} | {p_transit(vd, z_wl):.2f} |")
    out()
    out("Leitura: (1) só com o sol, a plataforma sustenta derivas médias de ≈ 1 cm/s em março e ≈ 3–4 cm/s em junho (albufeiras e "
        "lagoas abrigadas com vento muito fraco); acima disso gasta a bateria e precisa de períodos de deriva livre ou de recolha; "
        "(2) com correntes persistentes ≥ 10 cm/s a autonomia cai para ≈ 1 dia — operar fundeada ou aceitar a deriva; "
        "(3) devido à potência mínima de rotação dos ESC, **derivar e corrigir é mais económico do que manter posição contínua** "
        "até ≈ 20–30 cm/s, e garante as janelas silenciosas de medição. Em dezembro o balanço é negativo mesmo sem propulsão: "
        "operação de inverno só com consumo base reduzido (≤ 0,12 W) ou tampa ≥ Ø220.")
    out()
    # ---- impacto nas medições
    out("## 8. Impacto da propulsão nas medições ambientais")
    out()
    t_hold = drag(0.1, z_wl) / 2
    vj_hold = math.sqrt(2 * max(t_hold, 0.05) / (RHO * A_DISK))
    vj_max = math.sqrt(2 * T["T_max"] / (RHO * A_DISK))
    sep = math.hypot(yt, W["z"] - (K["cage_z"][0] + K["cage_z"][1]) / 2)
    x_06 = 6.2 * T["prop_D"] * vj_max / 0.05   # distância a que o jato decai para 5 cm/s (jato redondo turbulento)
    m_dot = RHO * A_DISK * vj_hold
    out(f"* Velocidade do jato: {vj_hold:.2f} m/s em correção típica, {vj_max:.1f} m/s a impulso máximo; decai abaixo de 5 cm/s "
        f"a ≈ {x_06:.1f} m a ré (jato redondo turbulento, u ≈ 6,2·D·u₀/x).")
    out(f"* Distância eixo do propulsor → centro da gaiola de sensores: {sep * 1e3:.0f} mm, **fora do cone do jato** (semiabertura "
        "≈ 12°) em marcha a vante e a ré; a entrada da conduta aspira de ≈ 1 D à volta da conduta.")
    out(f"* Aquecimento da água pelo motor: ΔT ≈ {10 / (m_dot * 4186) * 1e3:.2f} mK a 10 W dissipados — desprezável.")
    out("* Riscos reais: (a) mistura e ressuspensão de sedimento em fundos < 1,5 m; (b) ruído elétrico do ESC (PWM 16–48 kHz e "
        "harmónicos) na banda acústica 50–75 kHz e nas medições de condutividade; (c) bolhas/ventilação com ondulação.")
    out("* Mitigação no firmware: **janela silenciosa** — motores e ESC com alimentação cortada → espera de assentamento "
        "(60 s [H], a validar) → medições e janela acústica ORLA-AP → reativação. Inibição da propulsão se a profundidade "
        "local < 1,5 m (quando houver batimetria/sonda) e PWM do ESC fora da banda acústica.")
    print("\n".join(OUT))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", action="store_true")
    ap.add_argument("--estudo", action="store_true", help="inclui estudo de envergadura")
    a = ap.parse_args()
    report(a.md, a.estudo)
