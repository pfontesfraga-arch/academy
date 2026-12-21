/*
 * HAL de PC para a prova de conceito software-in-the-loop.
 * Protocolo de linhas em stdin/stdout com o simulador (sim/poc_two_devices.py):
 *   entrada:  "T <unix>"          avança o relógio e corre orla_node_tick
 *             "R <unix> <hex>"    trama recebida pelo "modem"
 *             "S"                 pede estatísticas
 *   saída:    "X <hex>"           trama a emitir pelo "modem"
 *             "D"                 fim do processamento da linha (sincronização)
 * Uso: orla_node_host <id> <periodo_amostragem_s> <t_inicial>
 * SPDX-License-Identifier: Apache-2.0
 */
#include "orla_node.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void hal_send(void *ctx, const uint8_t *f, size_t len)
{
    (void)ctx;
    printf("X ");
    for (size_t i = 0; i < len; i++) printf("%02x", f[i]);
    printf("\n");
}

static void hal_sensors(void *ctx, uint32_t t, orla_meas_t *m)
{
    const orla_node_t *n = ctx;
    double day = (double)(t % 86400u) / 86400.0;
    m->t_unix = t;
    m->mask = (1u << ORLA_M_TEMP_WATER) | (1u << ORLA_M_PRESSURE) | (1u << ORLA_M_VBAT) | (1u << ORLA_M_STATUS) |
              (1u << ORLA_M_TEMP_INT) | (1u << ORLA_M_RH_INT) | (1u << ORLA_M_COND);
    m->temp_water_c100 = (int16_t)(1500 + 150 * sin(2 * 3.14159265 * day) + n->id * 10);
    m->pressure_mbar = (uint16_t)(1013 + 1005 * (10 + n->id * 5) / 10);   /* ~100.5 mbar/m em água salgada */
    m->cond_uScm = 52000;
    m->vbat_mv = (uint16_t)(3600 - n->n_samples / 100u);
    m->temp_int_c100 = 1800;
    m->rh_int_x100 = 3000;
}

static size_t unhex(const char *s, uint8_t *out, size_t max)
{
    size_t n = 0;
    while (s[0] && s[1] && n < max) {
        unsigned v;
        if (sscanf(s, "%2x", &v) != 1) break;
        out[n++] = (uint8_t)v;
        s += 2;
    }
    return n;
}

int main(int argc, char **argv)
{
    if (argc < 4) { fprintf(stderr, "uso: %s id periodo_s t0\n", argv[0]); return 2; }
    static orla_node_t node;
    orla_hal_t hal = { hal_send, hal_sensors, &node };
    orla_node_init(&node, (uint8_t)atoi(argv[1]), (uint32_t)atol(argv[2]), (uint32_t)strtoul(argv[3], NULL, 10), &hal);
    setvbuf(stdout, NULL, _IOLBF, 0);
    char line[512];
    while (fgets(line, sizeof line, stdin)) {
        if (line[0] == 'T') {
            orla_node_tick(&node, (uint32_t)strtoul(line + 2, NULL, 10));
        } else if (line[0] == 'R') {
            char *p = NULL;
            uint32_t t = (uint32_t)strtoul(line + 2, &p, 10);
            uint8_t buf[ORLA_MAX_FRAME];
            size_t len = unhex(p + 1, buf, sizeof buf);
            orla_node_rx(&node, t, buf, len);
        } else if (line[0] == 'S') {
            printf("STATS samples=%u frames=%u bytes=%u beacons=%u acked=%u queue=%u dropped=%u abandoned=%u airtime_ms=%u\n",
                   node.n_samples, node.n_frames_tx, node.n_bytes_tx, node.n_beacons, node.n_acked,
                   node.q.count, node.q.dropped, node.q.abandoned, node.airtime_ms);
        }
        printf("D\n");
    }
    return 0;
}
