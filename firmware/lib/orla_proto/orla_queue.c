/* SPDX-License-Identifier: Apache-2.0 */
#include "orla_queue.h"
#include <string.h>

void orla_queue_init(orla_queue_t *q, uint16_t first_seq)
{
    memset(q, 0, sizeof(*q));
    q->next_seq = first_seq;
}

uint16_t orla_queue_push(orla_queue_t *q, const uint8_t *data, uint8_t len)
{
    if (len > ORLA_MAX_PAYLOAD) len = ORLA_MAX_PAYLOAD;
    if (q->count == ORLA_QUEUE_CAP) {           /* cheia: descarta o mais antigo */
        q->head = (uint16_t)((q->head + 1u) % ORLA_QUEUE_CAP);
        q->count--;
        q->dropped++;
    }
    orla_qrec_t *r = &q->rec[(q->head + q->count) % ORLA_QUEUE_CAP];
    r->seq = q->next_seq++;
    r->len = len;
    r->tx_count = 0;
    r->acked = false;
    if (len) memcpy(r->data, data, len);
    q->count++;
    return r->seq;
}

size_t orla_queue_pending(orla_queue_t *q, orla_qrec_t **out, size_t max, uint8_t max_tx)
{
    size_t n = 0;
    for (uint16_t i = 0; i < q->count && n < max; i++) {
        orla_qrec_t *r = &q->rec[(q->head + i) % ORLA_QUEUE_CAP];
        if (!r->acked && r->tx_count < max_tx) out[n++] = r;
    }
    return n;
}

unsigned orla_queue_ack(orla_queue_t *q, uint16_t base_seq, uint16_t bitmap)
{
    unsigned marked = 0;
    for (uint16_t i = 0; i < q->count; i++) {
        orla_qrec_t *r = &q->rec[(q->head + i) % ORLA_QUEUE_CAP];
        if (r->acked) continue;
        uint16_t off = (uint16_t)(r->seq - base_seq);   /* aritmética modular: suporta wrap de seq */
        bool before = off >= 0x8000u;                   /* r->seq "antes" de base_seq */
        bool in_map = off >= 1u && off <= 16u && (bitmap & (1u << (off - 1u)));
        if (before || in_map) { r->acked = true; marked++; }
    }
    return marked;
}

unsigned orla_queue_compact(orla_queue_t *q, uint8_t max_tx)
{
    unsigned freed = 0;
    while (q->count && (q->rec[q->head].acked || q->rec[q->head].tx_count >= max_tx)) {
        if (!q->rec[q->head].acked) q->abandoned++;
        q->head = (uint16_t)((q->head + 1u) % ORLA_QUEUE_CAP);
        q->count--;
        freed++;
    }
    return freed;
}
