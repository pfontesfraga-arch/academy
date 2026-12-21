/* SPDX-License-Identifier: Apache-2.0 */
#include "orla_nav.h"
#include <math.h>

#define PI_F 3.14159265358979f

void orla_nav_default_cfg(orla_nav_cfg_t *c)
{
    c->r_in = 10.0f;
    c->r_out = 25.0f;
    c->r_hard = 40.0f;
    c->u_cruise = 0.16f;        /* ≈ velocidade económica (≈ 0,27–0,30 m/s) — calibrar em ensaio */
    /* Ganhos pelo modelo I·ψ'' = 2,31·r_cmd (I ≈ 0,036 kg·m²): ωn ≈ 1,8 rad/s, ζ ≈ 0,8 */
    c->k_heading = 0.05f;
    c->k_rate = 0.045f;
    c->r_max = 0.15f;           /* autoridade de guinada largamente excedentária: limitar (docs P02.1 §5) */
    c->turn_in_place = 1.0f;    /* ≈ 57° */
    c->deadband = 0.03f;
    c->slew_per_s = 2.0f;
    c->settle_s = 60.0f;
    c->batt_reserve = 0.30f;
}

float orla_wrap_pi(float a)
{
    while (a > PI_F) a -= 2.0f * PI_F;
    while (a < -PI_F) a += 2.0f * PI_F;
    return a;
}

static float clampf(float v, float lo, float hi) { return v < lo ? lo : (v > hi ? hi : v); }

void orla_nav_mix(float u, float r, float *left, float *right)
{
    float l = u - r, rr = u + r;
    float m = fmaxf(fabsf(l), fabsf(rr));
    if (m > 1.0f) {                      /* reduz o avanço primeiro, preservando o diferencial */
        float excess = m - 1.0f;
        if (u > 0) u = fmaxf(u - excess, 0.0f); else u = fminf(u + excess, 0.0f);
        l = clampf(u - r, -1.0f, 1.0f);
        rr = clampf(u + r, -1.0f, 1.0f);
    }
    *left = l;
    *right = rr;
}

void orla_nav_init(orla_nav_t *n, const orla_nav_cfg_t *c, float hx, float hy)
{
    n->cfg = *c;
    n->mode = NAV_IDLE;
    n->ax = n->hx = hx;
    n->ay = n->hy = hy;
    n->left = n->right = 0.0f;
    n->quiet_req = false;
    n->acq_ready = false;
    n->off_time = 0.0f;
    n->on_time_total = 0.0f;
    n->quiet_overrides = 0;
    n->override_active = false;
}

void orla_nav_goto_area(orla_nav_t *n, float x, float y) { n->ax = x; n->ay = y; n->mode = NAV_TRANSIT; }
void orla_nav_return_home(orla_nav_t *n) { if (n->mode != NAV_SAFE) n->mode = NAV_RETURN_HOME; }
void orla_nav_request_quiet(orla_nav_t *n, bool on) { n->quiet_req = on; }

static void guide(const orla_nav_t *n, float dx, float dy, float heading, float rate, float *u, float *r)
{
    float err = orla_wrap_pi(atan2f(dy, dx) - heading);
    float rc = clampf(n->cfg.k_heading * err - n->cfg.k_rate * rate, -n->cfg.r_max, n->cfg.r_max);
    if (fabsf(err) > n->cfg.turn_in_place) {
        *u = 0.0f;                        /* roda no lugar por impulso diferencial */
        *r = rc;
    } else {
        *u = n->cfg.u_cruise * cosf(err); /* avança mais quando alinhado */
        *r = rc;
    }
}

static float slew(float cur, float target, float max_step)
{
    float d = clampf(target - cur, -max_step, max_step);
    return cur + d;
}

void orla_nav_step(orla_nav_t *n, float dt, float x, float y, float heading, float rate, float batt, bool fault)
{
    float u = 0.0f, r = 0.0f;
    if (fault) n->mode = NAV_SAFE;
    if (n->mode != NAV_SAFE && n->mode != NAV_IDLE && n->mode != NAV_RETURN_HOME && batt < n->cfg.batt_reserve)
        n->mode = NAV_RETURN_HOME;

    float dax = n->ax - x, day = n->ay - y, da = sqrtf(dax * dax + day * day);
    float dhx = n->hx - x, dhy = n->hy - y, dh = sqrtf(dhx * dhx + dhy * dhy);

    switch (n->mode) {
    case NAV_TRANSIT:
        if (da < n->cfg.r_in) n->mode = NAV_DRIFT;
        else guide(n, dax, day, heading, rate, &u, &r);
        break;
    case NAV_DRIFT:
        if (da > n->cfg.r_out && (!n->quiet_req || da > n->cfg.r_hard)) {
            if (n->quiet_req) { n->quiet_overrides++; n->override_active = true; }
            n->mode = NAV_CORRECT;
        }
        break;
    case NAV_CORRECT:
        if (da < n->cfg.r_in) { n->mode = NAV_DRIFT; n->override_active = false; }
        else if (n->quiet_req && !n->override_active) n->mode = NAV_DRIFT;   /* janela silenciosa tem prioridade */
        else guide(n, dax, day, heading, rate, &u, &r);
        break;
    case NAV_RETURN_HOME:
        if (dh < n->cfg.r_in) n->mode = NAV_IDLE;
        else guide(n, dhx, dhy, heading, rate, &u, &r);
        break;
    case NAV_IDLE:
    case NAV_SAFE:
    default:
        break;
    }

    float tl, tr;
    orla_nav_mix(u, r, &tl, &tr);
    if (fabsf(tl) < n->cfg.deadband) tl = 0.0f;
    if (fabsf(tr) < n->cfg.deadband) tr = 0.0f;
    if (n->mode == NAV_SAFE) { n->left = n->right = 0.0f; }      /* corte imediato, sem rampa */
    else {
        float st = n->cfg.slew_per_s * dt;
        n->left = slew(n->left, tl, st);
        n->right = slew(n->right, tr, st);
        if (fabsf(n->left) < 1e-4f) n->left = 0.0f;
        if (fabsf(n->right) < 1e-4f) n->right = 0.0f;
    }

    bool motors_on = (n->left != 0.0f) || (n->right != 0.0f);
    if (motors_on) { n->off_time = 0.0f; n->on_time_total += dt; }
    else n->off_time += dt;
    n->acq_ready = n->quiet_req && !motors_on && n->off_time >= n->cfg.settle_s;
}
