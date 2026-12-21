#!/usr/bin/env python3
"""ORLA P02.1 — simulação de manutenção de posição (3 graus de liberdade: avanço, deriva, guinada).

Usa o controlador de navegação REAL em C (firmware/lib/orla_nav, via ctypes) e o modelo hidrodinâmico de
p02_naval.py (C_D·A em avanço/lateral, área ao vento, propulsores por teoria da quantidade de movimento com
potência mínima de rotação). Ambiente: corrente de superfície com componente média + flutuação de Ornstein-Uhlenbeck,
vento com rajadas. Janelas silenciosas de 3 min a cada 15 min (aquisição + slot acústico ORLA-AP).

É um modelo simplificado [E]: sem ondas, sem efeito de esteira entre propulsores, sem erro de GNSS/bússola
(acrescentar ruído de posição de 2 m e de rumo de 3° com --ruido). Uso: make -C firmware navlib && python3 p02/p02_station_keeping.py
"""
import argparse
import ctypes as C
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import p02_naval as NV  # noqa: E402
import p02_params as P  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "firmware", "build", "liborla_nav.so")


class Cfg(C.Structure):
    _fields_ = [(n, C.c_float) for n in ("r_in", "r_out", "r_hard", "u_cruise", "k_heading", "k_rate", "r_max",
                                         "turn_in_place", "deadband", "slew_per_s", "settle_s", "batt_reserve")]


class Nav(C.Structure):
    _fields_ = [("cfg", Cfg), ("mode", C.c_int), ("ax", C.c_float), ("ay", C.c_float), ("hx", C.c_float),
                ("hy", C.c_float), ("left", C.c_float), ("right", C.c_float), ("quiet_req", C.c_bool),
                ("acq_ready", C.c_bool), ("off_time", C.c_float), ("on_time_total", C.c_float),
                ("quiet_overrides", C.c_uint32), ("override_active", C.c_bool)]


def run(scen, hours, seed, noise):  # noqa: C901
    lib = C.CDLL(LIB)
    lib.orla_nav_step.argtypes = [C.POINTER(Nav)] + [C.c_float] * 6 + [C.c_bool]
    lib.orla_nav_goto_area.argtypes = [C.POINTER(Nav), C.c_float, C.c_float]
    lib.orla_nav_request_quiet.argtypes = [C.POINTER(Nav), C.c_bool]
    cfg = Cfg()
    lib.orla_nav_default_cfg(C.byref(cfg))
    cfg.r_in, cfg.r_out, cfg.r_hard = scen.get("geofence", (10.0, 25.0, 40.0))
    nav = Nav()
    lib.orla_nav_init(C.byref(nav), C.byref(cfg), C.c_float(0), C.c_float(0))
    lib.orla_nav_goto_area(C.byref(nav), 0.0, 0.0)

    d = DESIGN
    z_wl, m, yt = d["z_wl"], d["m"], d["yt"]
    rho = P.ENV["rho_w"]
    cdx, cdy = NV.cda(z_wl, "x"), NV.cda(z_wl, "y")
    kyaw = NV.k_yaw_coef(z_wl)
    wa = NV.windage(z_wl)
    mx, my, izz = 1.2 * m, 1.5 * m, 1.5 * d["i_zz"]
    T = P.THR
    rng = random.Random(seed)
    x = y = 0.0
    psi = rng.uniform(-math.pi, math.pi)
    u = v = r = 0.0
    cu_m, cv_m = scen["current"]
    cu, cv = cu_m, cv_m
    gust = 0.0
    wdir = scen["wind_dir"]
    ready_time = 0.0
    dt, tau_c = 0.1, 1800.0
    e_prop = 0.0
    t = 0.0
    max_d = 0.0
    windows = ready = 0
    in_window = False
    got_this = False
    n_steps = int(hours * 3600 / dt)
    for _ in range(n_steps):
        # ambiente: corrente OU, rajadas OU
        s = scen["current_sigma"]
        cu += (-(cu - cu_m) / tau_c) * dt + s * math.sqrt(2 * dt / tau_c) * rng.gauss(0, 1)
        cv += (-(cv - cv_m) / tau_c) * dt + s * math.sqrt(2 * dt / tau_c) * rng.gauss(0, 1)
        gust += (-gust / 20.0) * dt + 0.25 * scen["wind"] * math.sqrt(2 * dt / 20.0) * rng.gauss(0, 1)
        W = max(scen["wind"] + gust, 0.0)
        wdir += scen.get("wind_dir_sigma", 0.0) * math.sqrt(dt) * rng.gauss(0, 1)
        fw = 0.5 * 1.225 * wa * W * W
        fwx, fwy = fw * math.cos(wdir), fw * math.sin(wdir)
        if "tide_period" in scen:                       # corrente alternada (maré/seiche), média nula
            ph = 2 * math.pi * t / scen["tide_period"]
            cu, cv = scen["tide_amp"] * math.cos(ph), 0.0
        # janelas silenciosas: 3 min em cada 15 min
        phase = t % 900.0
        want = phase < 180.0
        if want and not in_window:
            windows += 1
            got_this = False
            ready_time = 0.0
        in_window = want
        lib.orla_nav_request_quiet(C.byref(nav), want)
        # controlador (com ruído de sensores opcional)
        xm = x + (rng.gauss(0, 2.0) if noise else 0.0)
        ym = y + (rng.gauss(0, 2.0) if noise else 0.0)
        pm = psi + (rng.gauss(0, math.radians(3)) if noise else 0.0)
        rm = r + (rng.gauss(0, math.radians(0.5)) if noise else 0.0)
        lib.orla_nav_step(C.byref(nav), dt, xm, ym, pm, rm, 1.0, False)
        ready_time = ready_time + dt if nav.acq_ready else 0.0
        if ready_time >= 60.0 and not got_this:       # janela cumprida: ≥ 60 s de medição após assentamento
            ready += 1
            got_this = True
        # propulsores
        def thrust(cmd, va):
            """Impulso com perda por avanço local do propulsor (va no sentido do impulso)."""
            if cmd == 0:
                return 0.0
            tmax = T["T_max"] if cmd > 0 else 0.65 * T["T_max"]
            adv = va if cmd > 0 else -va
            return cmd * tmax * min(max(1 - adv / T["v_zero"], 0.0), 1.3)
        va_l, va_r = u + r * yt, u - r * yt          # esquerdo a bombordo (+y), direito a estibordo
        tl, tr = thrust(nav.left, va_l), thrust(nav.right, va_r)
        for tt, va in ((tl, va_l), (tr, va_r)):
            if tt != 0:
                e_prop += NV.p_elec_for_thrust(abs(tt), max(abs(va), 0.0)) * dt
        # dinâmica no referencial do corpo (velocidades relativas à água)
        c, sn = math.cos(psi), math.sin(psi)
        fwu, fwv = fwx * c + fwy * sn, -fwx * sn + fwy * c
        # integração semi-implícita do arrasto quadrático (estável com passos de 0,1 s)
        u = (u + ((tl + tr + fwu) / mx + v * r) * dt) / (1 + dt * 0.5 * rho * cdx * abs(u) / mx)
        v = (v + (fwv / my - u * r) * dt) / (1 + dt * 0.5 * rho * cdy * abs(v) / my)
        r = (r + (tr - tl) * yt / izz * dt) / (1 + dt * 0.5 * rho * kyaw * abs(r) / izz)
        psi = (psi + r * dt + math.pi) % (2 * math.pi) - math.pi
        x += (u * c - v * sn + cu) * dt
        y += (u * sn + v * c + cv) * dt
        t += dt
        max_d = max(max_d, math.hypot(x, y)) if t > 600 else max_d
    days = hours / 24
    return dict(on=nav.on_time_total / t, e_day=e_prop / 3600 / days, max_d=max_d, windows=windows, ready=ready,
                overrides=nav.quiet_overrides, mean_drift=math.hypot(cu_m, cv_m))


SCEN = {
    "Albufeira, vento fraco (corrente 1 cm/s, vento 3 m/s)": dict(current=(0.01, 0.0), current_sigma=0.01, wind=3.0, wind_dir=1.2),
    "Lagoa costeira (corrente 3 cm/s ± 3, vento 5 m/s)": dict(current=(0.02, 0.02), current_sigma=0.03, wind=5.0, wind_dir=2.0),
    "Albufeira ventosa (vento 8 m/s)": dict(current=(0.0, 0.0), current_sigma=0.01, wind=8.0, wind_dir=0.5),
    "Rio lento (corrente 10 cm/s)": dict(current=(0.10, 0.0), current_sigma=0.02, wind=3.0, wind_dir=3.0),
    "Lagoa com maré (±5 cm/s alternada, vento 3 m/s variável), geocerca 25 m": dict(
        current=(0.0, 0.0), current_sigma=0.0, tide_amp=0.05, tide_period=12.42 * 3600, wind=3.0, wind_dir=0.0,
        wind_dir_sigma=0.01),
    "Idem, geocerca alargada r_out 150 m": dict(
        current=(0.0, 0.0), current_sigma=0.0, tide_amp=0.05, tide_period=12.42 * 3600, wind=3.0, wind_dir=0.0,
        wind_dir_sigma=0.01, geofence=(60.0, 150.0, 200.0)),
}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--horas", type=float, default=24)
    ap.add_argument("--ruido", action="store_true")
    a = ap.parse_args()
    if not os.path.exists(LIB):
        sys.exit("compilar primeiro: make -C firmware navlib")
    DESIGN = NV.design()
    hotel = P.ENERGY["hotel_W"] * 24
    print(f"Simulação de {a.horas:.0f} h por cenário, controlador C real (geocerca r_in 10 m / r_out 25 m / r_hard 40 m), "
          f"janelas silenciosas 3 min/15 min, assentamento 60 s{', ruído GNSS 2 m e rumo 3°' if a.ruido else ''}.\n")
    print("| Cenário | Motores ligados | Propulsão (Wh/dia) | Total c/ consumo base (Wh/dia) | Afastamento máx. (m) | Janelas silenciosas cumpridas (≥ 60 s) | Interrupções por r_hard |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for name, sc in SCEN.items():
        res = run(sc, a.horas, 7, a.ruido)
        print(f"| {name} | {res['on']:.0%} | {res['e_day']:.1f} | {res['e_day'] + hotel:.1f} | {res['max_d']:.0f} | "
              f"{res['ready']}/{res['windows']} | {res['overrides']} |")
