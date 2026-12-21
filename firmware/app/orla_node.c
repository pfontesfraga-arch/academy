/* SPDX-License-Identifier: Apache-2.0 */
#include "orla_node.h"
#include <string.h>

uint32_t orla_airtime_ms(size_t frame_len)
{
    return ORLA_PHY_PREAMBLE_MS + (uint32_t)(frame_len * 8u * 1000u / ORLA_PHY_BPS);
}

void orla_node_init(orla_node_t *n, uint8_t id, uint32_t sample_period_s, uint32_t t_now, const orla_hal_t *hal)
{
    memset(n, 0, sizeof(*n));
    n->id = id;
    n->sample_period_s = sample_period_s;
    n->next_sample = t_now;
    n->hal = *hal;
    orla_queue_init(&n->q, 0);
}

static void sample(orla_node_t *n, uint32_t t)
{
    orla_meas_t m;
    memset(&m, 0, sizeof m);
    n->hal.read_sensors(n->hal.ctx, t, &m);
    if (!n->synced) m.status |= ORLA_ST_CLOCK_UNSYNC;
    uint8_t buf[ORLA_MAX_PAYLOAD];
    int len = orla_meas_encode(&m, buf, sizeof buf);
    if (len > 0) {
        /* no hardware: escrever primeiro no log da flash NOR, depois na fila */
        orla_queue_push(&n->q, buf, (uint8_t)len);
        n->n_samples++;
    }
}

/* Envia, por ordem, registos pendentes com seq consecutivos agrupados em tramas, dentro do orçamento de tempo do slot. */
static void transmit_slot(orla_node_t *n)
{
    orla_qrec_t *pend[ORLA_QUEUE_CAP];
    size_t np = orla_queue_pending(&n->q, pend, ORLA_QUEUE_CAP, ORLA_MAX_TX);
    uint32_t budget_ms = (uint32_t)n->slot_ds * 100u - ORLA_PROP_GUARD_MS;
    uint32_t used_ms = 0;
    size_t i = 0;
    while (i < np) {
        orla_frame_t f;
        memset(&f, 0, sizeof f);
        f.type = ORLA_T_DATA;
        f.src = n->id;
        f.dst = ORLA_ADDR_GATEWAY;
        f.seq = pend[i]->seq;
        size_t j = i;
        while (j < np && f.len + pend[j]->len <= ORLA_MAX_PAYLOAD &&
               (j == i || pend[j]->seq == (uint16_t)(pend[j - 1]->seq + 1u))) {
            memcpy(&f.payload[f.len], pend[j]->data, pend[j]->len);
            f.len = (uint8_t)(f.len + pend[j]->len);
            if (pend[j]->tx_count) f.flags |= ORLA_F_RETX;
            j++;
        }
        uint8_t raw[ORLA_MAX_FRAME];
        int len = orla_frame_encode(&f, raw, sizeof raw);
        if (len <= 0) break;
        uint32_t at = orla_airtime_ms((size_t)len);
        if (used_ms + at > budget_ms) break;          /* não cabe no slot: fica para o próximo ciclo */
        n->hal.send(n->hal.ctx, raw, (size_t)len);
        used_ms += at;
        n->n_frames_tx++;
        n->n_bytes_tx += (uint32_t)len;
        for (size_t k = i; k < j; k++) pend[k]->tx_count++;
        i = j;
    }
    n->airtime_ms += used_ms;
}

void orla_node_tick(orla_node_t *n, uint32_t t)
{
    while (t >= n->next_sample) {
        sample(n, n->next_sample);
        n->next_sample += n->sample_period_s;
    }
    if (!n->synced || n->cycle_s == 0 || n->id == 0) return;
    /* "volante": extrapola o superciclo a partir do último beacon mesmo que se percam beacons */
    uint32_t cyc = n->beacon_t + ((t - n->beacon_t) / n->cycle_s) * n->cycle_s;
    uint32_t slot_start = cyc + ORLA_BEACON_WINDOW_S + (uint32_t)(n->id - 1u) * n->slot_ds / 10u;
    uint32_t slot_end = slot_start + n->slot_ds / 10u;
    /* só transmite se ouviu o beacon deste superciclo: sem ligação não gasta energia nem tentativas */
    bool link_up = n->last_beacon_rx >= cyc;
    if (t >= slot_start && t < slot_end && n->last_tx_cycle != cyc && link_up) {
        n->last_tx_cycle = cyc;
        transmit_slot(n);
    }
}

void orla_node_rx(orla_node_t *n, uint32_t t, const uint8_t *raw, size_t len)
{
    orla_frame_t f;
    if (orla_frame_decode(raw, len, &f) != ORLA_OK) return;
    if (f.type != ORLA_T_BEACON || f.src != ORLA_ADDR_GATEWAY) return;
    orla_beacon_t b;
    if (orla_beacon_decode(f.payload, f.len, &b) != ORLA_OK) return;
    n->synced = true;
    n->beacon_t = b.gw_time;
    n->cycle_s = b.cycle_s;
    n->slot_ds = b.slot_ds;
    n->last_beacon_rx = t;
    n->n_beacons++;
    for (unsigned i = 0; i < b.n_acks; i++)
        if (b.acks[i].node == n->id)
            n->n_acked += orla_queue_ack(&n->q, b.acks[i].base_seq, b.acks[i].bitmap);
    orla_queue_compact(&n->q, ORLA_MAX_TX);
}
