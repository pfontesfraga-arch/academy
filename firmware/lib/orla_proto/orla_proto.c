/* SPDX-License-Identifier: Apache-2.0 */
#include "orla_proto.h"
#include <string.h>

/* ---------------- utilitários big-endian ---------------- */
static void put_u16(uint8_t *p, uint16_t v) { p[0] = (uint8_t)(v >> 8); p[1] = (uint8_t)v; }
static uint16_t get_u16(const uint8_t *p) { return (uint16_t)(((uint16_t)p[0] << 8) | p[1]); }
static void put_u32(uint8_t *p, uint32_t v) { put_u16(p, (uint16_t)(v >> 16)); put_u16(p + 2, (uint16_t)v); }
static uint32_t get_u32(const uint8_t *p) { return ((uint32_t)get_u16(p) << 16) | get_u16(p + 2); }

uint16_t orla_crc16(const uint8_t *data, size_t len)
{
    uint16_t crc = 0xFFFFu;
    for (size_t i = 0; i < len; i++) {
        crc = (uint16_t)(crc ^ (uint16_t)((unsigned)data[i] << 8));
        for (int b = 0; b < 8; b++) {
            unsigned c = crc;
            c = (c & 0x8000u) ? ((c << 1) ^ 0x1021u) : (c << 1);
            crc = (uint16_t)(c & 0xFFFFu);
        }
    }
    return crc;
}

int orla_frame_encode(const orla_frame_t *f, uint8_t *out, size_t out_size)
{
    if (!f || !out) return ORLA_E_ARG;
    if (f->type == 0 || f->type > 15 || f->flags > 3) return ORLA_E_ARG;
    if (f->len > ORLA_MAX_PAYLOAD) return ORLA_E_LEN;
    size_t total = ORLA_HDR_LEN + f->len + ORLA_CRC_LEN;
    if (out_size < total) return ORLA_E_SPACE;
    out[0] = (uint8_t)((ORLA_PROTO_VERSION << 6) | ((f->type & 0x0Fu) << 2) | (f->flags & 0x03u));
    out[1] = f->src;
    out[2] = f->dst;
    put_u16(&out[3], f->seq);
    out[5] = f->len;
    if (f->len) memcpy(&out[ORLA_HDR_LEN], f->payload, f->len);
    put_u16(&out[ORLA_HDR_LEN + f->len], orla_crc16(out, ORLA_HDR_LEN + f->len));
    return (int)total;
}

int orla_frame_decode(const uint8_t *in, size_t in_len, orla_frame_t *f)
{
    if (!in || !f) return ORLA_E_ARG;
    if (in_len < ORLA_HDR_LEN + ORLA_CRC_LEN) return ORLA_E_SHORT;
    uint8_t len = in[5];
    if (len > ORLA_MAX_PAYLOAD) return ORLA_E_LEN;
    if (in_len != (size_t)ORLA_HDR_LEN + len + ORLA_CRC_LEN) return ORLA_E_LEN;
    if (orla_crc16(in, ORLA_HDR_LEN + len) != get_u16(&in[ORLA_HDR_LEN + len])) return ORLA_E_CRC;
    if ((in[0] >> 6) != ORLA_PROTO_VERSION) return ORLA_E_VERSION;
    uint8_t type = (uint8_t)((in[0] >> 2) & 0x0Fu);
    if (type < ORLA_T_BEACON || type > ORLA_T_ACK) return ORLA_E_TYPE;
    f->type = type;
    f->flags = in[0] & 0x03u;
    f->src = in[1];
    f->dst = in[2];
    f->seq = get_u16(&in[3]);
    f->len = len;
    if (len) memcpy(f->payload, &in[ORLA_HDR_LEN], len);
    return ORLA_OK;
}

/* ---------------- payload DATA ---------------- */
/* nº de palavras de 16 bits por campo (todos os campos exceto ACCEL têm 1) */
static unsigned field_words(unsigned i) { return (i == ORLA_M_ACCEL) ? 3u : 1u; }

static void meas_get_words(const orla_meas_t *m, unsigned i, uint16_t w[3])
{
    switch (i) {
    case ORLA_M_TEMP_WATER: w[0] = (uint16_t)m->temp_water_c100; break;
    case ORLA_M_PRESSURE:   w[0] = m->pressure_mbar; break;
    case ORLA_M_COND:       w[0] = m->cond_uScm; break;
    case ORLA_M_PH:         w[0] = m->ph_x1000; break;
    case ORLA_M_DO:         w[0] = m->do_mgl_x100; break;
    case ORLA_M_TURB:       w[0] = m->turb_ntu_x10; break;
    case ORLA_M_LIGHT:      w[0] = m->light_log; break;
    case ORLA_M_ACCEL:      for (int k = 0; k < 3; k++) w[k] = (uint16_t)m->accel_mg[k]; break;
    case ORLA_M_VBAT:       w[0] = m->vbat_mv; break;
    case ORLA_M_STATUS:     w[0] = m->status; break;
    case ORLA_M_TEMP_INT:   w[0] = (uint16_t)m->temp_int_c100; break;
    case ORLA_M_RH_INT:     w[0] = m->rh_int_x100; break;
    default: break;
    }
}

static void meas_set_words(orla_meas_t *m, unsigned i, const uint16_t w[3])
{
    switch (i) {
    case ORLA_M_TEMP_WATER: m->temp_water_c100 = (int16_t)w[0]; break;
    case ORLA_M_PRESSURE:   m->pressure_mbar = w[0]; break;
    case ORLA_M_COND:       m->cond_uScm = w[0]; break;
    case ORLA_M_PH:         m->ph_x1000 = w[0]; break;
    case ORLA_M_DO:         m->do_mgl_x100 = w[0]; break;
    case ORLA_M_TURB:       m->turb_ntu_x10 = w[0]; break;
    case ORLA_M_LIGHT:      m->light_log = w[0]; break;
    case ORLA_M_ACCEL:      for (int k = 0; k < 3; k++) m->accel_mg[k] = (int16_t)w[k]; break;
    case ORLA_M_VBAT:       m->vbat_mv = w[0]; break;
    case ORLA_M_STATUS:     m->status = w[0]; break;
    case ORLA_M_TEMP_INT:   m->temp_int_c100 = (int16_t)w[0]; break;
    case ORLA_M_RH_INT:     m->rh_int_x100 = w[0]; break;
    default: break;
    }
}

int orla_meas_encode(const orla_meas_t *m, uint8_t *out, size_t out_size)
{
    if (!m || !out) return ORLA_E_ARG;
    if (m->mask >> ORLA_M_COUNT) return ORLA_E_ARG;  /* bits reservados */
    size_t need = 6;
    for (unsigned i = 0; i < ORLA_M_COUNT; i++)
        if (m->mask & (1u << i)) need += 2u * field_words(i);
    if (need > out_size || need > ORLA_MAX_PAYLOAD) return ORLA_E_SPACE;
    put_u32(out, m->t_unix);
    put_u16(out + 4, m->mask);
    size_t p = 6;
    for (unsigned i = 0; i < ORLA_M_COUNT; i++) {
        if (!(m->mask & (1u << i))) continue;
        uint16_t w[3] = {0, 0, 0};
        meas_get_words(m, i, w);
        for (unsigned k = 0; k < field_words(i); k++) { put_u16(out + p, w[k]); p += 2; }
    }
    return (int)p;
}

int orla_meas_decode(const uint8_t *in, size_t len, orla_meas_t *m)
{
    size_t used = 0;
    int r = orla_meas_decode_one(in, len, m, &used);
    if (r != ORLA_OK) return r;
    return (used == len) ? ORLA_OK : ORLA_E_LEN;
}

int orla_meas_decode_one(const uint8_t *in, size_t len, orla_meas_t *m, size_t *consumed)
{
    if (!in || !m || !consumed) return ORLA_E_ARG;
    if (len < 6) return ORLA_E_SHORT;
    memset(m, 0, sizeof(*m));
    m->t_unix = get_u32(in);
    m->mask = get_u16(in + 4);
    if (m->mask >> ORLA_M_COUNT) return ORLA_E_ARG;
    size_t p = 6;
    for (unsigned i = 0; i < ORLA_M_COUNT; i++) {
        if (!(m->mask & (1u << i))) continue;
        unsigned n = field_words(i);
        if (p + 2u * n > len) return ORLA_E_SHORT;
        uint16_t w[3] = {0, 0, 0};
        for (unsigned k = 0; k < n; k++) { w[k] = get_u16(in + p); p += 2; }
        meas_set_words(m, i, w);
    }
    *consumed = p;
    return ORLA_OK;
}

/* ---------------- payload BEACON ---------------- */
int orla_beacon_encode(const orla_beacon_t *b, uint8_t *out, size_t out_size)
{
    if (!b || !out) return ORLA_E_ARG;
    if (b->n_acks > ORLA_BEACON_MAX_ACKS) return ORLA_E_ARG;
    size_t need = 11u + 5u * b->n_acks;
    if (need > out_size || need > ORLA_MAX_PAYLOAD) return ORLA_E_SPACE;
    put_u32(out, b->gw_time);
    put_u16(out + 4, b->cycle_s);
    out[6] = b->slot_ds;
    out[7] = b->n_slots;
    out[8] = b->join_slots;
    out[9] = 0; /* reservado */
    out[10] = b->n_acks;
    size_t p = 11;
    for (unsigned i = 0; i < b->n_acks; i++) {
        out[p] = b->acks[i].node;
        put_u16(out + p + 1, b->acks[i].base_seq);
        put_u16(out + p + 3, b->acks[i].bitmap);
        p += 5;
    }
    return (int)p;
}

int orla_beacon_decode(const uint8_t *in, size_t len, orla_beacon_t *b)
{
    if (!in || !b) return ORLA_E_ARG;
    if (len < 11) return ORLA_E_SHORT;
    memset(b, 0, sizeof(*b));
    b->gw_time = get_u32(in);
    b->cycle_s = get_u16(in + 4);
    b->slot_ds = in[6];
    b->n_slots = in[7];
    b->join_slots = in[8];
    b->n_acks = in[10];
    if (b->n_acks > ORLA_BEACON_MAX_ACKS) return ORLA_E_ARG;
    if (len != 11u + 5u * b->n_acks) return ORLA_E_LEN;
    for (unsigned i = 0; i < b->n_acks; i++) {
        const uint8_t *q = in + 11 + 5 * i;
        b->acks[i].node = q[0];
        b->acks[i].base_seq = get_u16(q + 1);
        b->acks[i].bitmap = get_u16(q + 3);
    }
    return ORLA_OK;
}
