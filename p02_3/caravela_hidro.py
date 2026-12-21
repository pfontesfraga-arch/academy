#!/usr/bin/env python3
"""ORLA P02.3 CARAVELA — hidrostática calculada DIRETAMENTE do modelo CAD (build123d).

Cada peça é triangulada e voxelizada (raios verticais, teste de paridade): o volume, o CG, o volume deslocado e as
curvas GZ saem da geometria que vai para a impressora, não de uma descrição paralela. Mesmos critérios do P02.1
(p02_naval): água salgada 1025 kg/m³ (pior caso), linha de água de projeto ditada pela imersão dos propulsores,
peças impressas com enchimento alagável, equipamento interior como massas pontuais do P02.1.

Compara, com o MESMO código de equilíbrio, o P02.3 com o P02.1. Pré-dimensionamento: validar em tanque (E-P02.3-xx).
Uso: python p02_3/caravela_hidro.py [--md]
SPDX-License-Identifier: CERN-OHL-W-2.0
"""
import argparse
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "cad"))
import caravela_params as G  # noqa: E402
import caravela as CAD  # noqa: E402
import p02_naval as NV  # noqa: E402  (p02/ já está no caminho via caravela_params)

P = G.P
ENV = P.ENV
RHO, GRAV = ENV["rho_w"], ENV["g"]
MAT = G.MAT
OUT = []


def out(s=""):
    OUT.append(s)


# =============================================================== voxelização de sólidos (raios em z, paridade)
def voxelize(shape, h):
    """Pontos (m) no interior do sólido numa grelha de passo h (mm) e volume elementar (m³)."""
    verts, tris = shape.tessellate(0.05, 0.2)
    V = np.array([(v.X, v.Y, v.Z) for v in verts])
    Tr = np.array(tris, dtype=int)
    bb = shape.bounding_box()
    off = 0.37 * h                                         # desvio irracional: nenhum raio passa num vértice
    xs = np.arange(bb.min.X + off, bb.max.X, h)
    ys = np.arange(bb.min.Y + off, bb.max.Y, h)
    zs = np.arange(bb.min.Z + h / 2, bb.max.Z, h)
    nx, ny = len(xs), len(ys)
    cols, zhits = [], []
    A, B, C = V[Tr[:, 0]], V[Tr[:, 1]], V[Tr[:, 2]]
    for a, b, c in zip(A, B, C):
        x0, x1 = min(a[0], b[0], c[0]), max(a[0], b[0], c[0])
        y0, y1 = min(a[1], b[1], c[1]), max(a[1], b[1], c[1])
        i0, i1 = np.searchsorted(xs, x0), np.searchsorted(xs, x1, side="right")
        j0, j1 = np.searchsorted(ys, y0), np.searchsorted(ys, y1, side="right")
        if i1 <= i0 or j1 <= j0:
            continue
        X, Y = np.meshgrid(xs[i0:i1], ys[j0:j1], indexing="ij")
        d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-12:
            continue
        l1 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / d
        l2 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / d
        l3 = 1 - l1 - l2
        m = (l1 >= 0) & (l2 >= 0) & (l3 >= 0)
        if not m.any():
            continue
        z = l1 * a[2] + l2 * b[2] + l3 * c[2]
        I, J = np.meshgrid(np.arange(i0, i1), np.arange(j0, j1), indexing="ij")
        cols.append((I[m] * ny + J[m]))
        zhits.append(z[m])
    if not cols:
        return np.zeros((0, 3)), (h / 1000) ** 3
    col = np.concatenate(cols)
    zh = np.concatenate(zhits)
    span = (bb.max.Z - bb.min.Z) + 10
    key = col * span * 4 + (zh - bb.min.Z + 1)
    key.sort()
    start = np.searchsorted(key, np.arange(nx * ny) * span * 4)
    I, J, K = np.meshgrid(np.arange(nx), np.arange(ny), np.arange(len(zs)), indexing="ij")
    c_id = (I * ny + J).ravel()
    pk = c_id * span * 4 + (zs[K.ravel()] - bb.min.Z + 1)
    cnt = np.searchsorted(key, pk) - start[c_id]
    inside = (cnt % 2) == 1
    pts = np.stack([xs[I.ravel()[inside]], ys[J.ravel()[inside]], zs[K.ravel()[inside]]], axis=1) / 1000.0
    return pts, (h / 1000) ** 3


def step_for(shape):
    bb = shape.bounding_box()
    return float(np.clip(min(bb.size.X, bb.size.Y, bb.size.Z) / 8, 0.8, 2.0))


def in_hull_envelope(p):
    """Teste analítico: ponto (m) dentro do casco em ovo estanque (meia-elipse de proa + meio círculo de popa, com o
    perfil de flutuador G.hull_scale)."""
    hu = G.HULL
    x, y, z = p[:, 0] * 1000, p[:, 1] * 1000, p[:, 2] * 1000
    sc = np.vectorize(G.hull_scale)(z)
    a = np.where(x >= 0, hu["bow"], hu["stern"]) * sc
    return ((x / a) ** 2 + (y / (hu["b"] * sc)) ** 2 <= 1) & (z >= 0) & (z <= hu["H"])


# =============================================================== modelo de massas e impulsão a partir do CAD
FILL = {  # fração de material: maciço (estanque) ou enchimento alagável [H, como P02.1]
    "casco_inferior": MAT["solid"], "casco_superior": MAT["solid"], "bolbo_lastro": MAT["solid"],
    "crista": MAT["solid"], "carapaca": MAT["fill"], "esterno": MAT["fill"],
    "bandeira_laranja": MAT["solid"], "bandeira_branca": MAT["solid"],
}
MASS_FIXED = {  # componentes comprados (kg) [H, classes do P02.1]
    "laminados_solares": 0.07, "olho_LED": 0.01, "farol_LED": 0.05, "farol_lente": 0.0,   # farol: classe [H]
    "propulsor_BB": P.THR["mass"], "propulsor_EB": P.THR["mass"], "helice_BB": 0.0, "helice_EB": 0.0,
}
SKIP = ("transdutor_envelope", "sensores_envelope")      # já estão nas massas pontuais do P02.1 (EQUIP)


class Cloud:
    def __init__(self, name, pts, dv, mass, disp_w, src="P02.1 / [H]"):
        self.name, self.pts, self.dv, self.mass, self.disp_w, self.src = name, pts, dv, mass, disp_w, src

    @property
    def cg(self):
        return self.pts.mean(axis=0)


def part_cloud(name, shape, fab):
    pts, dv = voxelize(shape, step_for(shape))
    vol = shape.volume / 1e9                    # volume exato do B-rep (m³); os pontos dão a distribuição
    src = "comprado, classe P02.1 [H]"
    if name in MASS_FIXED:
        mass = MASS_FIXED[name]
        disp = np.full(len(pts), vol / max(len(pts), 1)) if name.startswith("propulsor") else np.zeros(len(pts))
    elif name.startswith(("longarina", "espinha", "mastro")):
        mass = vol * MAT["rho_CF"]
        src = "CAD × CF 1550 kg/m³"
        disp = np.full(len(pts), vol / max(len(pts), 1))
    else:
        f = FILL.get(name, MAT["fill"])
        mass = vol * f * MAT["rho_ASA"]
        src = "CAD × ASA " + ("maciço" if f == 1.0 else f"enchimento {f:.0%}")
        disp = np.full(len(pts), vol * f / max(len(pts), 1))
        if name.startswith(("casco", "carapaca", "bolbo")):
            disp[:] = 0.0                        # dentro de um envelope estanque contado à parte
            if name == "casco_inferior":         # sapatas e reforços fora do envelope deslocam água
                outside = ~in_hull_envelope(pts)
                disp[outside] = vol / len(pts)
    return Cloud(name, pts, dv, mass, disp, src)


def envelope_cloud(name, shape):
    pts, dv = voxelize(shape, 2.5)
    return Cloud(name, pts, dv, 0.0, np.full(len(pts), shape.volume / 1e9 / len(pts)))


_CACHE = {}


def fixed_clouds():
    """Tudo menos o bolbo (que muda de comprimento com o lastro)."""
    if "fixed" in _CACHE:
        return _CACHE["fixed"]
    parts = CAD.build(170.0)
    clouds = []
    for n, (s, _, fab) in parts.items():
        if n in SKIP or n.startswith("bolbo"):
            continue
        clouds.append(part_cloud(n, s, fab))
    clouds.append(envelope_cloud("Envelope estanque do casco", CAD.hull_envelope()))
    clouds.append(envelope_cloud("Envelope da carapaça", CAD.carapace_envelope()))
    for n, m, z in P.EQUIP:
        clouds.append(Cloud(n, np.array([[0.0, 0.0, z]]), 0.0, m, np.zeros(1)))
    _CACHE["fixed"] = clouds
    return clouds


def bulb_clouds(m_fill):
    L = CAD.bulb_L_for_mass(m_fill)
    shell = CAD.bulb_shell(L)
    fill = CAD.bulb_fill(L)
    outer = CAD.bulb_outer(L)
    pts_f, dv = voxelize(fill, 2.0)
    m_fill_geo = fill.volume / 1e9 * G.BULB["rho_fill"]
    c_shell = part_cloud("bolbo_lastro", shell, "impresso maciço")  # 2 metades impressas
    c_fill = Cloud("Enchimento do bolbo: granalha de aço + epóxi", pts_f, dv, m_fill_geo, np.zeros(len(pts_f)),
                   f"CAD × {G.BULB['rho_fill']:.0f} kg/m³ [H]")
    c_env = envelope_cloud("Envelope do bolbo", outer)
    return [c_shell, c_fill, c_env], L


def disp_arrays(clouds):
    pts = np.concatenate([c.pts for c in clouds if c.disp_w.sum() > 0])
    w = np.concatenate([c.disp_w for c in clouds if c.disp_w.sum() > 0])
    return pts, w


def totals(clouds):
    m = sum(c.mass for c in clouds)
    cg = sum(c.mass * c.cg for c in clouds if c.mass > 0) / m
    return m, cg


def solve(z_wl=None):
    """Enchimento do bolbo tal que a linha de água fique na cota de projeto do P02.1."""
    if "solve" in _CACHE:
        return _CACHE["solve"]
    ref = NV.design()
    z_wl = z_wl or ref["z_wl"]
    fixed = fixed_clouds()
    m_fill = 2.5
    for _ in range(8):
        bc, L = bulb_clouds(m_fill)
        clouds = fixed + bc
        pts, w = disp_arrays(clouds)
        vol = w[pts[:, 2] < z_wl].sum()
        m_other = sum(c.mass for c in clouds) - bc[1].mass
        new = vol * RHO - m_other
        if abs(new - m_fill) < 2e-3:
            m_fill = new
            break
        m_fill = new
    bc, L = bulb_clouds(m_fill)
    clouds = fixed + bc
    res = dict(z_wl=z_wl, m_fill=m_fill, L=L, clouds=clouds, ref=ref)
    _CACHE["solve"] = res
    return res


# =============================================================== estabilidade (mesmo código para P02.1 e P02.3)
ANGLES = (0, 5, 10, 20, 30, 45, 60, 90, 120, 150, 170, 175)


def stability(pts, w, m, cg):
    vol = m / RHO
    _, cb = NV.equilibrium(pts, w, vol, "T", 0.0)
    gz = {}
    for ang in ANGLES:
        row = []
        for ax in ("T", "L"):
            a = math.radians(ang)
            _, cbr = NV.equilibrium(pts, w, vol, ax, a)
            g_r = NV.rot(cg, ax, a)
            row.append((g_r[1] - cbr[1]) if ax == "T" else (cbr[0] - g_r[0]))
        gz[ang] = row
    gm = gz[5][0] / math.sin(math.radians(5))
    return dict(cb=cb, gz=gz, gm=gm, vol=vol)


def p021_reference(ref):
    pts, w = NV.disp_cloud(ref["parts"])
    return stability(pts, w, ref["m"], ref["cg"])


def windage(z_wl):
    """Área lateral (vento de través) acima da linha de água, mm²: casco com bojo + tampa + crista [C, aprox.]."""
    hu, ca, cr = G.HULL, G.CARAPACE, G.CREST
    zs = np.linspace(z_wl, hu["H"], 60)
    hull = np.trapezoid([(hu["bow"] + hu["stern"]) * CAD.bulge(z) for z in zs], zs)
    cap = (hu["bow"] + hu["stern"] + 2 * ca["lip"]) * ca["t"] - 2 * CAD.TOP_INSET * ca["shoulder"] * 0.71 / 2
    xs = np.linspace(G.MAST["x"], cr["x_front"], 60)
    crest = np.trapezoid([CAD.crest_h(x) for x in xs], xs) + 2 * cr["boss_r"] * cr["boss_h"] / 2
    return hull + cap + crest


def windage_mast():
    """Área ao vento do mastro, do farol e da bandeira (mm²): (bandeira alinhada com o vento, bandeira de través).
    A bandeira roda livre no mastro: alinha-se com o vento e só a manga fica de frente [H, como um cata-vento]."""
    M = G.MAST
    mast = M["D"] * (M["h"] - G.CREST["boss_h"])
    lamp = M["beacon_D"] * M["beacon_h"] + M["lens_D"] * M["lens_h"]
    sleeve = 2 * M["sleeve_apo"] / G.COS30 * M["flag_h"]
    return mast + lamp + sleeve, mast + lamp + sleeve + M["flag_w"] * M["flag_h"] / 2   # vela latina: triângulo


def report():
    s = solve()
    ref, clouds, z_wl = s["ref"], s["clouds"], s["z_wl"]
    m, cg = totals(clouds)
    pts, w = disp_arrays(clouds)
    st = stability(pts, w, m, cg)
    sr = p021_reference(ref)
    zw = z_wl * 1000
    out("# ORLA P02.3 CARAVELA — hidrostática a partir do CAD")
    out()
    out("> Gerado por `p02_3/caravela_hidro.py`: cada peça do modelo build123d é triangulada e voxelizada; massas, CG, "
        "volume deslocado e GZ saem da geometria de fabrico. Mesmos critérios e o mesmo código de equilíbrio do P02.1 "
        "(`p02_naval.equilibrium`). Água salgada 1025 kg/m³. Pré-dimensionamento [C] com hipóteses [H] declaradas.")
    out()
    out("## 1. Ponto de projeto (herdado do P02.1)")
    out()
    out(f"* Linha de água de projeto z = **{zw:.0f} mm** (a mesma do P02.1): a imersão dos propulsores, que a fixa, não "
        "muda — os propulsores, as asas e o plano das asas estão nas mesmas cotas.")
    out(f"* Enchimento do bolbo resolvido pelo equilíbrio: **{s['m_fill']:.2f} kg** de granalha de aço + epóxi "
        f"(ρ {G.BULB['rho_fill']:.0f} kg/m³ [H]) → bolbo em torpedo Ø{2 * G.BULB['R']:.0f} mm, corpo de **{s['L']:.0f} mm** "
        f"+ pontas {G.BULB['nose']:.0f}/{G.BULB['tail']:.0f} mm.")
    out()
    out("## 2. Massas (do CAD) e centros")
    out()
    out("| Peça | Massa (kg) | z CG (mm) | Origem |")
    out("|---|---:|---:|---|")
    for c in clouds:
        if c.mass > 0:
            out(f"| {c.name} | {c.mass:.3f} | {c.cg[2] * 1e3:.0f} | {c.src} |")
    out(f"| **Total** | **{m:.2f}** | **{cg[2] * 1e3:.0f}** | |")
    out()
    gm_f = st["cb"][2] - cg[2]
    out(f"* Deslocamento {m:.2f} kg ({st['vol'] * 1e3:.2f} L); CG z = {cg[2] * 1e3:.0f} mm; CB z = {st['cb'][2] * 1e3:.0f} mm "
        f"(CG {gm_f * 1e3:.0f} mm abaixo do CB).")
    out(f"* **GM ≈ {st['gm'] * 1e3:.0f} mm** (da inclinação da curva GZ a 5°).")
    out()
    out("## 3. Estabilidade e autorrecuperação (P02.3 vs P02.1, mesmo código)")
    out()
    out("| Ângulo (°) | GZ transv. P02.3 (mm) | GZ transv. P02.1 (mm) | GZ long. P02.3 (mm) | GZ long. P02.1 (mm) |")
    out("|---:|---:|---:|---:|---:|")
    for a in ANGLES:
        out(f"| {a} | {st['gz'][a][0] * 1e3:+.1f} | {sr['gz'][a][0] * 1e3:+.1f} | {st['gz'][a][1] * 1e3:+.1f} | "
            f"{sr['gz'][a][1] * 1e3:+.1f} |")
    ok = all(v[0] > 0 and v[1] > 0 for a, v in st["gz"].items() if 0 < a < 180)
    out()
    out(f"* GZ positivo de 5° a 175° nos dois eixos: **{'sim — autorrecupera de qualquer ângulo' if ok else 'NÃO — rever'}**.")
    gzmax = max((v[0], a) for a, v in st["gz"].items())
    gzmax_r = max((v[0], a) for a, v in sr["gz"].items())
    out()
    out("## 4. Comparação com o P02.1")
    out()
    printed = [c for c in clouds if c.src.startswith("CAD × ASA")]   # o bolbo conta 2 (imprime-se em 2 metades)
    m_print = sum(c.mass for c in printed)
    w_new = windage(zw)
    w_old = 160 * (300 - zw) + 176 * 22
    wm = windage_mast()
    rows = [
        ("Linha de água / imersão dos propulsores", f"{zw:.0f} mm", f"{zw:.0f} mm", "igual (critério de projeto)"),
        ("Deslocamento", f"{ref['m']:.2f} kg", f"{m:.2f} kg", f"{(m / ref['m'] - 1) * 100:+.0f} %"),
        ("Lastro", f"{ref['mb']:.2f} kg (varão de aço comprado)", f"{s['m_fill']:.2f} kg (granalha no bolbo impresso)", ""),
        ("GM", f"{sr['gm'] * 1e3:.0f} mm", f"{st['gm'] * 1e3:.0f} mm", f"{(st['gm'] / sr['gm'] - 1) * 100:+.0f} %"),
        ("GZ máximo", f"{gzmax_r[0] * 1e3:.0f} mm a {gzmax_r[1]}°", f"{gzmax[0] * 1e3:.0f} mm a {gzmax[1]}°", ""),
        ("Área ao vento de través (acima da LA)", f"{w_old / 100:.0f} cm²", f"{w_new / 100:.0f} cm²",
         f"{(w_new / w_old - 1) * 100:+.0f} % [C, aprox.]"),
        ("+ crista, mastro, farol e bandeira alinhada com o vento", "—", f"{(w_new + wm[0]) / 100:.0f} cm²",
         f"{((w_new + wm[0]) / w_old - 1) * 100:+.0f} % [C, aprox.]"),
        ("+ bandeira de través (pior caso, presa)", "—", f"{(w_new + wm[1]) / 100:.0f} cm²",
         f"{((w_new + wm[1]) / w_old - 1) * 100:+.0f} % [C, aprox.]"),
        ("Peças impressas (ASA)", "16 peças, ≈ 2,19 kg (BOM P02.1)", f"{len(printed) + 1} peças, {m_print:.2f} kg", ""),
        ("Vedações (O-rings) do corpo", "4 (2 tampas)", "2 (só a carapaça)", "o fundo passa a ser integral"),
        ("Comprimento do lastro (com pontas)", "≈ 251 mm (varão 171 + cones 34/46)",
         f"{s['L'] + G.BULB['nose'] + G.BULB['tail']:.0f} mm", "granalha é menos densa que o aço maciço"),
    ]
    out("| Grandeza | P02.1 | P02.3 CARAVELA | Diferença |")
    out("|---|---|---|---|")
    for r in rows:
        out("| " + " | ".join(r) + " |")
    out()
    # ---- parede curva sob pressão (membrana)
    out("## 5. Estrutura da parede curva do casco")
    out()
    hu = G.HULL
    R_max = hu["bow"] ** 2 / hu["b"] * hu["s_wl"] / 1000             # maior raio de curvatura da planta (flancos de proa)
    t = hu["wall"] / 1000
    sig_lim = 8e6                                 # mesmo critério do P02.1
    out(f"A parede é curva em todo o contorno (meia-elipse {hu['bow']:.0f} × {hu['b']:.0f} mm + meio círculo Ø{2 * hu['stern']:.0f} no topo, "
        f"{hu['s_bot']:.0%} no fundo e {hu['s_wl']:.0%} à linha de água): "
        f"trabalha à compressão de membrana, como o tubo do P02.1. Maior raio de curvatura R = {R_max * 1e3:.0f} mm "
        f"(flancos de proa), espessura {t * 1e3:.0f} mm; tensão de anel σ = p·R/t:")
    out()
    out("| Caso | Pressão (kPa) | Tensão de anel (MPa) | SF (8 MPa) |")
    out("|---|---:|---:|---:|")
    for name, hcol in ((f"operação (base a {zw:.0f} mm)", z_wl), ("projeto (coluna de 1 m)", 1.0)):
        p = RHO * GRAV * hcol
        sig = p * R_max / t
        out(f"| {name} | {p / 1e3:.1f} | {sig / 1e6:.2f} | {sig_lim / sig:.0f} |")
    out()
    out("Sem facetas planas não há flexão de placa: a tensão cai para uma fração da do hexágono do P02.2. A estanquidade "
        "continua a ser o risco principal (R-P02-11, ensaio E-P02-03), sobretudo na junta colada a meia altura.")
    return st, sr, m, s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", action="store_true")
    ap.parse_args()
    report()
    print("\n".join(OUT))


if __name__ == "__main__":
    main()
