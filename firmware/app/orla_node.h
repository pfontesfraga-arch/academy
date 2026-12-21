/*
 * Lógica de aplicação do nó ORLA (independente do hardware).
 * O HAL fornece: tempo atual, leitura de sensores, envio de trama. Ver host_main.c (PoC no PC)
 * e docs/05-poc-acustica.md. SPDX-License-Identifier: Apache-2.0
 */
#ifndef ORLA_NODE_H
#define ORLA_NODE_H
#include "orla_proto.h"
#include "orla_queue.h"

#define ORLA_BEACON_WINDOW_S 3u     /* janela reservada ao beacon no início do superciclo  */
#define ORLA_PROP_GUARD_MS   700u   /* propagação até ~1 km + margem                        */
#define ORLA_PHY_BPS         200u   /* [H] débito útil da PHY                                */
#define ORLA_PHY_PREAMBLE_MS 250u   /* [H]                                                   */
#define ORLA_MAX_TX          8u     /* tentativas máximas por registo antes de desistir (fica na flash) */

typedef struct {
    void (*send)(void *ctx, const uint8_t *frame, size_t len);
    void (*read_sensors)(void *ctx, uint32_t t, orla_meas_t *m);
    void *ctx;
} orla_hal_t;

typedef struct {
    uint8_t  id;
    uint32_t sample_period_s;
    uint32_t next_sample;
    bool     synced;
    uint32_t beacon_t;        /* início do superciclo do último beacon recebido */
    uint16_t cycle_s;
    uint8_t  slot_ds;
    uint32_t last_tx_cycle;   /* início do superciclo em que já transmitiu */
    uint32_t last_beacon_rx;  /* instante (local) do último beacon recebido */
    uint16_t tx_seq;
    orla_queue_t q;
    /* estatísticas */
    uint32_t n_samples, n_frames_tx, n_bytes_tx, n_beacons, n_acked, airtime_ms;
    orla_hal_t hal;
} orla_node_t;

void orla_node_init(orla_node_t *n, uint8_t id, uint32_t sample_period_s, uint32_t t_now, const orla_hal_t *hal);
/* Chamar periodicamente (no hardware: ao acordar por alarme RTC). */
void orla_node_tick(orla_node_t *n, uint32_t t_now);
/* Chamar quando o modem entrega uma trama recebida. */
void orla_node_rx(orla_node_t *n, uint32_t t_now, const uint8_t *raw, size_t len);
uint32_t orla_airtime_ms(size_t frame_len);
#endif
