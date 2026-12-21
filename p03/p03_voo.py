"""ORLA P03 — Voo e Amaragem: dimensionamento de pré-projeto.

Massa e configuração · potência de pairar e de cruzeiro · estudo hélice × bateria · flutuação e estabilidade na água
(trimarã de 4 flutuadores) · manutenção de posição na água (4 estratégias) · orçamento energético da missão
(descolar, voar, amarar, medir N dias, regressar com reserva) · raio de missão em função do vento e dos dias.

Modelos de pré-dimensionamento [H]: teoria da quantidade de movimento com figura de mérito, arrasto parasita
constante, propulsores aquáticos do P02.1. Nada aqui foi medido. Uso: python p03/p03_voo.py > p03/docs/resultados/p03_voo.md
SPDX-License-Identifier: CERN-OHL-W-2.0
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p03_params as P  # noqa: E402

E, R, F, A, H, M = P.ENV, P.ROTOR, P.FLOAT, P.ARM, P.HULL, P.MISSION
THR = P.P02.THR
RA, RW, G = E["rho_a"], E["rho_w"], E["g"]


def out(s=""):
    print(s)


# =============================================================== massa
def pack(p=None, cell=None):
    c = P.CELL[cell or P.PACK["cell"]]
    p = p or P.PACK["p"]
    n = P.PACK["s"] * p
    return dict(Wh=n * c["Ah"] * c["V"], usable=n * c["Ah"] * c["V"] * P.PACK["usable"], m=n * c["m"] * P.PACK["overhead"],
                V=P.PACK["s"] * c["V"], I_max=p * c["I_cont"], p=p, cell=cell or P.PACK["cell"])


def mass_items(D=None, p=None, cell=None):
    """Lista (item, kg, z) para a configuração com hélice D e bateria 6S p-P."""
    D = D or R["D"]
    m_mot, m_prop, m_esc = P.rotor_class(D)
    rm = P.motor_radius(D)
    hull_m = math.pi * H["D"] * H["H"] * H["t"] * H["rho"]
    zf = F["z_bot"] + F["H"] / 2
    it = [
        ("Corpo impresso Ø160 (parede 2,5 mm)", hull_m, H["H"] / 2),
        ("Tampa solar (P02.1, ≈ 2,5 Wp)", H["cap_top_m"], H["H"] + 0.01),
        ("Tampa inferior com poço do guincho", H["cap_bottom_m"], 0.008),
        (f"4 braços CF Ø16/14 × {rm - P.R_HULL:.2f} m + dobradiças", 4 * ((rm - P.R_HULL) * A["kg_m"] + A["joint_m"]), A["z"]),
        (f"4 motores de voo (classe {D / 0.0254:.0f}\")", 4 * m_mot, A["z"] + 0.03),
        ("4 hélices de voo", 4 * m_prop, A["z"] + 0.06),
        ("4 ESC de voo", 4 * m_esc, A["z"]),
        ("4 flutuadores-pés + escoras", 4 * (F["m_each"] + F["strut_m"]), zf),
    ]
    for name, m, z, _ in P.PAYLOAD:
        if m is not None:
            it.append((name, m, z))
    b = pack(p, cell)
    it.append((f"Bateria 6S{b['p']}P 21700 {b['cell']} ({b['Wh']:.0f} Wh)", b["m"], 0.06))
    rest = sum(m for _, m, _ in it)
    name, _, z, _ = P.PAYLOAD[-1]
    it.append((name, 0.08 * rest, z))
    return it


def mtom(D=None, p=None, cell=None):
    return sum(m for _, m, _ in mass_items(D, p, cell))


# =============================================================== voo
def disk_area(D=None):
    D = D or R["D"]
    return R["n"] * math.pi / 4 * D * D


def p_hover(m, D=None):
    T = m * G
    p_id = T ** 1.5 / math.sqrt(2 * RA * disk_area(D))
    return p_id / (R["FM"] * R["eta_me"])


def p_forward(m, V, D=None, CdA=None):
    """Potência elétrica de voo nivelado à velocidade do ar V (m/s)."""
    W = m * G
    Dpar = 0.5 * RA * (CdA or M["CdA_air"]) * V * V
    T = math.hypot(W, Dpar)
    A_ = disk_area(D)
    vh = math.sqrt(T / (2 * RA * A_))
    vi = vh
    for _ in range(60):                       # v_i = v_h² / sqrt(V² + v_i²) (Glauert)
        vi = vh * vh / math.sqrt(V * V + vi * vi)
    p_id_h = W ** 1.5 / math.sqrt(2 * RA * A_)
    vtip = math.sqrt(W / R["n"] / (R["CT"] * RA * A_ / R["n"]))
    mu = V / vtip
    p0 = p_id_h * (1 / R["FM"] - R["kappa"]) * (1 + 4.65 * mu * mu)  # perfil, cresce com μ² [H]
    return (R["kappa"] * T * vi + p0 + Dpar * V) / R["eta_me"] + 5.0   # + 5 W aviónica


def p_climb(m, vc, D=None):
    T = m * G
    vh = math.sqrt(T / (2 * RA * disk_area(D)))
    vi = -vc / 2 + math.sqrt((vc / 2) ** 2 + vh * vh)
    return (R["kappa"] * T * (vc + vi) + T ** 1.5 / math.sqrt(2 * RA * disk_area(D)) * (1 / R["FM"] - R["kappa"])) / R["eta_me"] + 5.0


def best_leg(m, w, D=None):
    """Velocidade do ar que minimiza Wh/km no solo com vento w ao longo da rota (+ = de cauda)."""
    best = None
    for i in range(30, int(R["V_max"] * 10) + 1):
        V = i / 10
        vg = V + w
        if vg < 1.0:
            continue
        e = p_forward(m, V, D) / vg / 3.6      # Wh/km
        if best is None or e < best[1]:
            best = (V, e, vg)
    return best


def e_takeoff(m, D=None, h=None):
    h = h or M["h_cruise"]
    return (p_climb(m, M["v_climb"], D) * h / M["v_climb"] + p_hover(m, D) * 5) / 3600


def e_landing(m, D=None, h=None):
    h = h or M["h_cruise"]
    return p_hover(m, D) * 0.95 * (h / M["v_desc"] + M["t_hover_land"]) / 3600


# =============================================================== água
def waterline(m):
    """Linha de água z (m) do trimarã: corpo + 4 flutuadores verticais."""
    v_need = m / RW
    Ah, Af = math.pi / 4 * H["D"] ** 2, math.pi / 4 * F["D"] ** 2

    def vol(z):
        return Ah * max(0.0, min(z, H["H"])) + F["n"] * Af * max(0.0, min(z - F["z_bot"], F["H"]))
    lo, hi = F["z_bot"], H["H"]
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if vol(mid) < v_need else (lo, mid)
    z = (lo + hi) / 2
    vh = Ah * max(0.0, z)
    vf = F["n"] * Af * max(0.0, z - F["z_bot"])
    kb = (vh * z / 2 + vf * (F["z_bot"] + z) / 2) / (vh + vf)
    return z, kb, vh + vf


def stability(m, items, D=None):
    z, kb, vol = waterline(m)
    kg = sum(mm * zz for _, mm, zz in items) / m
    yf = P.motor_radius(D) / math.sqrt(2)
    Af = math.pi / 4 * F["D"] ** 2
    I = math.pi * H["D"] ** 4 / 64 + F["n"] * (math.pi * F["D"] ** 4 / 64 + Af * yf * yf)
    gm = kb + I / vol - kg
    th_e = math.degrees(math.atan((z - F["z_bot"]) / yf))
    th_s = math.degrees(math.atan((F["z_bot"] + F["H"] - z) / yf))
    return dict(z=z, kb=kb, kg=kg, gm=gm, vol=vol, yf=yf, th_lin=min(th_e, th_s), th_e=th_e, th_s=th_s)


def wind_force(U):
    return 0.5 * RA * M["CdA_wind"] * U * U


def water_drag(v):
    return 0.5 * RW * M["CdA_water_drift"] * v * v


def thr_power(T_tot, v):
    """Potência elétrica dos 2 propulsores aquáticos P02.1 para impulso total T_tot à velocidade de avanço v."""
    Tn = T_tot / 2
    if Tn <= 0:
        return 0.0
    A_ = math.pi / 4 * THR["prop_D"] ** 2
    w = (-v + math.sqrt(v * v + 2 * Tn / (RW * A_))) / 2
    return 2 * max(Tn * (v + w) / (THR["eta_prop_loss"] * THR["eta_motor_esc"]), THR["P_min_run"])


def hold_options(U, c, m, D=None, r_out=25.0, r_in=10.0):
    """Energia/dia de manutenção de posição (Wh) com vento U e corrente c, por estratégia."""
    Fw = wind_force(U)
    v_lee = math.sqrt(Fw / (0.5 * RW * M["CdA_water_drift"]))
    vd = c + v_lee
    res = dict(F_wind=Fw, v_drift=vd)
    # (a) contínuo
    T = Fw + water_drag(c)
    res["contínuo"] = thr_power(T, c) * 24 if T <= 2 * THR["T_max"] else float("inf")
    # (b) deriva + correção (regresso à velocidade v_r em relação ao fundo)
    best = None
    for i in range(5, 101):
        vr = i / 100
        T = Fw + water_drag(vr + c)
        if T > 2 * THR["T_max"]:
            break
        p_on = thr_power(T, vr + c)
        frac = vd / (vd + vr)
        if best is None or p_on * frac < best[0]:
            best = (p_on * frac, vr, frac)
    res["deriva+correção"] = best[0] * 24 if best else float("inf")
    res["v_r"], res["frac"] = (best[1], best[2]) if best else (None, None)
    # (c) deriva + salto a voar (descola a 5 m, volta ao centro, amara)
    hops = 86400 * vd / (r_out - r_in + 1e-9) if vd > 0 else 0
    t_hop = 5 / M["v_climb"] + (r_out) / 5.0 + 5 / M["v_desc"] + 15
    e_hop = p_hover(m, D) * t_hop / 3600
    res["salto a voar"] = hops * e_hop
    res["e_hop"] = e_hop
    # (d) fundeada pela sonda (modo Fundo): segura se a força total ≤ atrito da sonda no fundo
    w_sub = 0.40 * G * (1 - RW / 2500)                        # [H] sonda 0,40 kg, densidade média 2500 kg/m³
    hold = 0.5 * w_sub                                        # [H] μ = 0,5 em fundo de lodo/areia
    res["fundeada (sonda no fundo)"] = 0.0 if Fw + water_drag(c) <= hold else float("inf")
    res["hold_N"] = hold
    return res


def solar_wh(month):
    return P.SOLAR["Wp"] * P.SOLAR["ghi"][month] * P.SOLAR["derate"]


# =============================================================== missão
def mission(d_km, w_air, days, U_water, c_water, month, D=None, p=None, cell=None, strategy="melhor"):
    m = mtom(D, p, cell)
    b = pack(p, cell)
    e_out_leg = best_leg(m, -w_air, D)       # ida contra o vento (pior caso de ordem)
    e_back_leg = best_leg(m, +w_air, D)
    ph = dict()
    ph["descolar e subir"] = e_takeoff(m, D)
    ph[f"ida {d_km:.1f} km (vento de frente {w_air:.0f} m/s)"] = d_km * e_out_leg[1]
    ph["descer, avaliar e amarar"] = e_landing(m, D)
    ho = hold_options(U_water, c_water, m, D)
    opts = {k: ho[k] for k in ("contínuo", "deriva+correção", "salto a voar", "fundeada (sonda no fundo)")}
    k_best = min(opts, key=opts.get) if strategy == "melhor" else strategy
    day = M["hotel_W"] * 24 + opts[k_best] - solar_wh(month)
    ph[f"{days:g} dia(s) na água ({k_best}, sol de {month})"] = max(0.0, day) * days
    ph["descolar da água e subir"] = e_takeoff(m, D)
    ph[f"regresso {d_km:.1f} km (vento de cauda)"] = d_km * e_back_leg[1]
    ph["descer e pousar na base"] = e_landing(m, D)
    reserve = M["reserve"] * b["usable"] + p_hover(m, D) * M["t_hover_reserve"] / 3600
    used = sum(ph.values())
    return dict(m=m, pack=b, phases=ph, reserve=reserve, used=used, margin=b["usable"] - used - reserve,
                strategy=k_best, legs=(e_out_leg, e_back_leg), day=day)


def max_radius(w_air, days, U_water, c_water, month, **kw):
    lo, hi = 0.0, 30.0
    if mission(0.0, w_air, days, U_water, c_water, month, **kw)["margin"] <= 0:
        return 0.0
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if mission(mid, w_air, days, U_water, c_water, month, **kw)["margin"] > 0 else (lo, mid)
    return lo


def arm_check(m=None, D=None):
    """Flexão na raiz do braço (encastrado na braçadeira do corpo): impulso máximo e pouso duro em 2 pés."""
    m = m or mtom(D)
    L = P.motor_radius(D) - P.R_HULL
    I = math.pi / 64 * (A["Do"] ** 4 - A["Di"] ** 4)
    c = A["Do"] / 2
    T_max = R["TW_min"] * m * E["g"] / R["n"]
    F_land = A["n_land"] * m * E["g"] / 2
    res = {}
    for k, F_ in (("impulso máximo (T/P 2)", T_max), (f"pouso duro {A['n_land']:.0f} g em 2 pés", F_land)):
        M_ = F_ * L
        s_ = M_ * c / I
        res[k] = dict(F=F_, M=M_, s=s_, SF=A["s_adm"] / s_, d=F_ * L ** 3 / (3 * A["E"] * I))
    return L, res


def pessimist():
    """Contexto com hipóteses pessimistas: FM 0,55, motor+ESC 0,75, arrasto ×1,5."""
    class _Ctx:
        def __enter__(self):
            self.old = (R["FM"], R["eta_me"], M["CdA_air"])
            R["FM"], R["eta_me"], M["CdA_air"] = 0.55, 0.75, M["CdA_air"] * 1.5

        def __exit__(self, *a):
            R["FM"], R["eta_me"], M["CdA_air"] = self.old
    return _Ctx()


# =============================================================== relatório
def report():
    D = R["D"]
    items = mass_items()
    m = mtom()
    b = pack()
    rm = P.motor_radius()
    ph_ = p_hover(m)
    out("# ORLA P03 — Voo e Amaragem: resultados do dimensionamento")
    out()
    out("> Gerado por `p03/p03_voo.py` a partir de `p03/p03_params.py`. Modelos de pré-dimensionamento [H]; "
        "nenhum valor foi medido. Massas por classe de componente [E], sem referências escolhidas.")
    out()
    out("## 1. Configuração e massa")
    out()
    out(f"* Quadricóptero em X, hélices de {D / 0.0254:.0f}\" (Ø{D * 1e3:.0f} mm); eixos dos motores a "
        f"r = {rm * 1e3:.0f} mm (entre motores opostos {2 * rm * 1e3:.0f} mm); **envergadura com hélices "
        f"{(2 * rm + D) * 1e3:.0f} mm**; braços dobram para transporte.")
    out(f"* Corpo: garrafa Ø{H['D'] * 1e3:.0f} × {H['H'] * 1e3:.0f} mm (interfaces das tampas do P02.1); 4 flutuadores "
        f"Ø{F['D'] * 1e3:.0f} × {F['H'] * 1e3:.0f} mm sob os motores, que são também os pés em terra.")
    out()
    out("| Item | kg | z (mm) |")
    out("|---|---:|---:|")
    for n, mm, zz in items:
        out(f"| {n} | {mm:.3f} | {zz * 1e3:.0f} |")
    out(f"| **Massa máxima à descolagem (MTOM)** | **{m:.2f}** | CG {sum(mm * zz for _, mm, zz in items) / m * 1e3:.0f} |")
    out()
    out("## 2. Voo: pairar, subir, cruzeiro")
    out()
    T_mot = R["TW_min"] * m * G / R["n"]
    out(f"* Pairar: **{ph_:.0f} W** ({ph_ / m:.0f} W/kg), {m * G / R['n']:.1f} N por motor; impulso máximo exigido "
        f"por motor (T/P ≥ {R['TW_min']:.0f}) **{T_mot:.1f} N ≈ {T_mot / G:.2f} kgf**.")
    out(f"* Bateria 6S{b['p']}P 21700 {b['cell']}: {b['Wh']:.0f} Wh nominais, **{b['usable']:.0f} Wh utilizáveis**, "
        f"{b['m']:.2f} kg. Corrente a pairar {ph_ / b['V']:.0f} A, com T/P {R['TW_min']:.0f} ≈ "
        f"{ph_ * R['TW_min'] ** 1.5 / b['V']:.0f} A; a bateria dá {b['I_max']:.0f} A contínuos → "
        f"**{'cumpre' if b['I_max'] >= ph_ * R['TW_min'] ** 1.5 / b['V'] else 'NÃO cumpre'}**.")
    out(f"* Autonomia a pairar até à reserva: {(b['usable'] * (1 - M['reserve'])) / ph_ * 60:.1f} min.")
    out()
    out("| Velocidade do ar (m/s) | Potência (W) | Wh/km sem vento |")
    out("|---:|---:|---:|")
    for V in (0, 4, 8, 10, 12, 14, 16, 20):
        p = ph_ if V == 0 else p_forward(m, V)
        out(f"| {V} | {p:.0f} | {'—' if V == 0 else f'{p / V / 3.6:.1f}'} |")
    V0, e0, _ = best_leg(m, 0)
    out()
    out(f"* **Velocidade de máximo alcance ≈ {V0:.1f} m/s → {e0:.1f} Wh/km**; descolar e subir a {M['h_cruise']:.0f} m: "
        f"{e_takeoff(m):.1f} Wh; descer, avaliar e amarar: {e_landing(m):.1f} Wh.")
    for w in (4, 8):
        a, bb = best_leg(m, -w), best_leg(m, w)
        out(f"* Vento de {w} m/s: de frente voar a {a[0]:.1f} m/s → {a[1]:.1f} Wh/km; de cauda a {bb[0]:.1f} m/s → {bb[1]:.1f} Wh/km.")
    r0 = max_radius(0, 0, 0, 0, 'junho')
    with pessimist():
        r0p = max_radius(0, 0, 0, 0, 'junho')
        php = p_hover(m)
    out(f"* Ida e volta sem vento e sem tempo na água, com reserva: **raio {r0:.1f} km**. Com hipóteses pessimistas "
        f"(FM 0,55, motor+ESC 0,75, arrasto ×1,5: pairar {php:.0f} W): **raio {r0p:.1f} km**. O valor real só se sabe "
        "medindo o consumo em voo (E-P03-03).")
    out()
    out("## 3. Estudo hélice × bateria (raio de missão sem vento, 1 dia na água com vento de 3 m/s, março)")
    out()
    out("| Hélice | Bateria | MTOM (kg) | Pairar (W) | Corrente máx. (A) / bateria (A) | Envergadura (mm) | Raio (km) |")
    out("|---|---|---:|---:|---|---:|---:|")
    for d_in in (13, 15, 18, 20):
        Dd = d_in * 0.0254
        for p in (1, 2, 3, 4):
            mm_ = mtom(Dd, p)
            pw = p_hover(mm_, Dd)
            bb = pack(p)
            imax = pw * R["TW_min"] ** 1.5 / bb["V"]
            ok = bb["I_max"] >= imax
            r = max_radius(0, 1, 3, 0, "março", D=Dd, p=p) if ok else 0
            out(f"| {d_in}\" | 6S{p}P | {mm_:.2f} | {pw:.0f} | {imax:.0f} / {bb['I_max']:.0f} {'' if ok else '✗'} | "
                f"{(2 * P.motor_radius(Dd) + Dd) * 1e3:.0f} | {r:.1f} |")
    out()
    out("Leitura: com células de alta potência são precisas **pelo menos 3 em paralelo** só para dar a corrente de "
        "manobra (✗ = a bateria não dá a corrente). Hélices maiores baixam a potência de pairar mas alargam a "
        "envergadura; a 4.ª fila de células dá ≈ +25 % de raio por +0,5 kg e passa a MTOM de 6 kg. Ponto de projeto: "
        "**18\" com 6S3P** (raio e envergadura dobrável equilibrados).")
    out()
    st = stability(m, items)
    out("## 4. Flutuação e estabilidade na água (sonda recolhida)")
    out()
    out(f"* Linha de água z = **{st['z'] * 1e3:.0f} mm** acima da base do corpo (flutuadores imersos "
        f"{(st['z'] - F['z_bot']) * 1e3:.0f} mm de {F['H'] * 1e3:.0f} mm); bordo livre do corpo {(H['H'] - st['z']) * 1e3:.0f} mm.")
    out(f"* KB {st['kb'] * 1e3:.0f} mm, KG {st['kg'] * 1e3:.0f} mm, **GM ≈ {st['gm'] * 1e3:.0f} mm** "
        f"(estabilidade de forma: flutuadores a ±{st['yf'] * 1e3:.0f} mm).")
    hw = math.degrees(math.asin(min(1, wind_force(8) * (M['z_wind'] + st['z'] / 2) / (m * G * st['gm']))))
    out(f"* Vento de 8 m/s: força {wind_force(8):.2f} N, adornamento ≈ {hw:.1f}°; o flutuador de barlavento sai da "
        f"água a ≈ {st['th_e']:.0f}° e o de sotavento submerge a ≈ {st['th_s']:.0f}° → margem até ao limite linear "
        f"{st['th_lin'] - hw:.0f}°.")
    zp = A["z"] + 0.07 - st["z"]
    out(f"* Hélices de voo a ≈ {zp * 1e3:.0f} mm da água ({zp / D:.2f} D): spray na descolagem; eletrónica e motores "
        "têm de tolerar água.")
    zt = F["z_bot"] + 0.040
    imm = st["z"] - zt
    hs = (imm - 1.5 * THR["prop_D"]) / 0.35
    out(f"* Propulsores aquáticos em túnel nos 2 flutuadores de vante, eixo a z = {zt * 1e3:.0f} mm → imersão "
        f"{imm * 1e3:.0f} mm; pela regra do P02.1 (R + D + 0,35·Hs) aguentam ondas até **Hs ≈ {max(hs, 0):.2f} m** sem "
        "ventilar.")
    out("* **Não se autoendireita**: invertida, a estabilidade de forma dos flutuadores também a segura. A defesa é não "
        "virar (GM alto, limites de vento e onda para amarar) e regressar antes do mau tempo — ver riscos.")
    out()
    out("## 5. Manter a posição na água (geocerca 10/25 m)")
    out()
    out("| Vento (m/s) | Força (N) | Deriva (cm/s) | Contínuo (Wh/dia) | Deriva+correção (Wh/dia) | Salto a voar (Wh/dia) | Fundeada pela sonda |")
    out("|---:|---:|---:|---:|---:|---:|---|")
    for U in (2, 3, 4, 6, 8):
        ho = hold_options(U, 0.0, m)

        def f(x):
            return "—" if x == float("inf") else f"{x:.0f}"
        out(f"| {U} | {ho['F_wind']:.2f} | {ho['v_drift'] * 100:.0f} | {f(ho['contínuo'])} | {f(ho['deriva+correção'])} | "
            f"{f(ho['salto a voar'])} | {'segura (0 Wh)' if ho['fundeada (sonda no fundo)'] == 0 else 'não segura'} |")
    ho = hold_options(3, 0, m)
    out()
    out(f"Sonda no fundo segura até {ho['hold_N']:.2f} N [H: sonda 0,40 kg, μ 0,5]. Um salto a voar custa "
        f"{ho['e_hop']:.1f} Wh. A área ao vento é ≈ 4× a do P02.1 (braços, motores, hélices) e a deriva é rápida: "
        "a operação de vários dias é para **vento fraco** ou **fundeada pela sonda** (albufeiras e lagoas com fundo "
        "ao alcance dos 25 m de linha).")
    out()
    out("## 6. Missão de referência")
    out()
    mi = mission(2.0, 5.0, 2, 3.0, 0.0, "março")
    out(f"Ponto a **2 km**, vento de 5 m/s ao longo da rota, **2 dias** na água com vento de 3 m/s, março; "
        f"bateria {mi['pack']['usable']:.0f} Wh utilizáveis.")
    out()
    out("| Fase | Wh |")
    out("|---|---:|")
    for k, v in mi["phases"].items():
        out(f"| {k} | {v:.1f} |")
    out(f"| Reserva intocável ({M['reserve']:.0%} + {M['t_hover_reserve']:.0f} s a pairar) | {mi['reserve']:.1f} |")
    out(f"| **Margem** | **{mi['margin']:+.1f}** |")
    out()
    out("### Raio máximo de missão (km), vento de 5 m/s no voo, março")
    out()
    out("| Dias na água | Fundeada pela sonda (vento ≤ 4 m/s) | Águas fundas, vento 2 m/s | Águas fundas, vento 4 m/s | Águas fundas, vento 6 m/s |")
    out("|---:|---:|---:|---:|---:|")
    for days in (0, 1, 2, 3, 5, 7):
        r = [max_radius(5, days, 3.0, 0.0, "março", strategy="fundeada (sonda no fundo)")]
        r += [max_radius(5, days, U, 0.0, "março", strategy="deriva+correção") for U in (2, 4, 6)]
        out(f"| {days} | {r[0]:.1f} | {r[1]:.1f} | {r[2]:.1f} | {r[3]:.1f} |")
    out()
    out(f"Fundeada pela sonda, o custo diário é só o consumo base ({M['hotel_W'] * 24:.0f} Wh/dia) contra "
        f"{solar_wh('dezembro'):.0f}–{solar_wh('junho'):.0f} Wh/dia de sol (dezembro–junho): a estadia é limitada pelo "
        "tempo (vento e ondas para descolar), não pela energia. Em águas fundas, manter a posição gasta a reserva de "
        "regresso em poucos dias: a missão é planeada ao contrário — o raio e a reserva fixam quantos dias pode ficar, "
        "e o regresso automático dispara antes de tocar na reserva.")
    out()
    out("## 7. Estrutura dos braços (tubo CF Ø16/14, encastrado no corpo)")
    out()
    L, res = arm_check()
    out(f"Braço livre {L * 1000:.0f} mm; E = {A['E'] / 1e9:.0f} GPa [D], tensão admissível {A['s_adm'] / 1e6:.0f} MPa [H].")
    out()
    out("| Caso | Força (N) | Momento na raiz (N·m) | Tensão (MPa) | SF | Flecha na ponta (mm) |")
    out("|---|---:|---:|---:|---:|---:|")
    for k, r in res.items():
        out(f"| {k} | {r['F']:.1f} | {r['M']:.1f} | {r['s'] / 1e6:.0f} | {r['SF']:.1f} | {r['d'] * 1000:.1f} |")
    out()
    Mland = max(r["M"] for r in res.values())
    out(f"O tubo não decide; decide a **dobradiça impressa**, que tem de passar {Mland:.0f} N·m no pouso duro com o "
        "trinco fechado (ensaio E-P03-02b antes de voar). Se não passar: dobradiça em alumínio maquinado ou braço fixo.")


if __name__ == "__main__":
    report()
