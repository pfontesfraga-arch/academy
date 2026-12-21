/*
 * ORLA P02.1 — navegação autónoma de baixo consumo com impulso diferencial (dois propulsores, sem leme).
 * Modos: TRANSIT (vai para a área), DRIFT (motores desligados dentro da geocerca), CORRECT (regressa ao centro
 * quando sai do raio exterior), RETURN_HOME (recolha), IDLE, SAFE. Janelas silenciosas para medições/acústica.
 * Convenções: coordenadas locais em metros (x, y), rumo em rad no mesmo referencial de atan2(y, x);
 * comandos de propulsor em [-1, 1] (negativo = marcha-atrás); propulsor direito = estibordo.
 * SPDX-License-Identifier: Apache-2.0
 */
#ifndef ORLA_NAV_H
#define ORLA_NAV_H
#include <stdbool.h>
#include <stdint.h>

typedef enum { NAV_IDLE = 0, NAV_TRANSIT, NAV_DRIFT, NAV_CORRECT, NAV_RETURN_HOME, NAV_SAFE } orla_nav_mode_t;

typedef struct {
    float r_in;            /* raio interior: termina a correção (m) */
    float r_out;           /* raio exterior: inicia a correção (m) */
    float r_hard;          /* limite que se sobrepõe à janela silenciosa (m) */
    float u_cruise;        /* comando de avanço em trânsito/correção [0..1] */
    float k_heading;       /* ganho proporcional de rumo (comando por rad) */
    float k_rate;          /* ganho de amortecimento por taxa de guinada do giroscópio (comando por rad/s) */
    float r_max;           /* comando diferencial máximo [0..1] */
    float turn_in_place;   /* erro de rumo acima do qual roda no lugar (rad) */
    float deadband;        /* |comando| abaixo do qual o propulsor fica parado */
    float slew_per_s;      /* variação máxima do comando por segundo */
    float settle_s;        /* tempo com motores parados antes de medir (s) */
    float batt_reserve;    /* fração de bateria que obriga a regressar ao ponto de recolha */
} orla_nav_cfg_t;

typedef struct {
    orla_nav_cfg_t cfg;
    orla_nav_mode_t mode;
    float ax, ay;          /* centro da área de trabalho */
    float hx, hy;          /* ponto de recolha */
    float left, right;     /* comandos atuais */
    bool quiet_req;        /* pedido de janela silenciosa (aquisição) */
    bool acq_ready;        /* motores parados há ≥ settle_s: pode medir */
    float off_time;        /* tempo contínuo com motores parados (s) */
    float on_time_total;   /* estatística: tempo com motores ligados (s) */
    uint32_t quiet_overrides; /* vezes que o limite r_hard interrompeu uma janela silenciosa */
    bool override_active;  /* correção forçada por r_hard em curso: ignora a janela até r_in (histerese) */
} orla_nav_t;

void orla_nav_default_cfg(orla_nav_cfg_t *c);
void orla_nav_init(orla_nav_t *n, const orla_nav_cfg_t *c, float home_x, float home_y);
void orla_nav_goto_area(orla_nav_t *n, float x, float y);   /* inicia TRANSIT */
void orla_nav_return_home(orla_nav_t *n);
void orla_nav_request_quiet(orla_nav_t *n, bool on);
/* Um passo do controlador. dt em s; posição e rumo estimados (GNSS + IMU); yaw_rate do giroscópio (rad/s);
 * batt em [0..1]; fault => SAFE. O termo de taxa é obrigatório: o amortecimento natural de guinada é quase nulo. */
void orla_nav_step(orla_nav_t *n, float dt, float x, float y, float heading, float yaw_rate, float batt, bool fault);
/* Misturador: avanço u e diferencial r -> (esquerdo, direito), com saturação que preserva o diferencial. */
void orla_nav_mix(float u, float r, float *left, float *right);
float orla_wrap_pi(float a);
#endif
