/* Testes unitários no host: make -C firmware test */
#include "orla_proto.h"
#include "orla_queue.h"
#include <stdio.h>
#include <string.h>

static int fails = 0, checks = 0;
#define CHECK(c) do { checks++; if (!(c)) { fails++; printf("FALHA %s:%d: %s\n", __FILE__, __LINE__, #c); } } while (0)

static void test_crc(void)
{
    CHECK(orla_crc16((const uint8_t *)"123456789", 9) == 0x29B1); /* vetor de referência CRC-16/CCITT-FALSE */
}

static void test_frame_roundtrip(void)
{
    orla_frame_t f = {0}, g = {0};
    f.type = ORLA_T_DATA; f.flags = ORLA_F_ACK_REQ; f.src = 0x12; f.dst = ORLA_ADDR_GATEWAY; f.seq = 0xBEEF; f.len = 5;
    memcpy(f.payload, "ORLA!", 5);
    uint8_t buf[ORLA_MAX_FRAME];
    int n = orla_frame_encode(&f, buf, sizeof buf);
    CHECK(n == (int)(ORLA_HDR_LEN + 5 + ORLA_CRC_LEN));
    CHECK(buf[0] == ((ORLA_T_DATA << 2) | ORLA_F_ACK_REQ));
    CHECK(orla_frame_decode(buf, (size_t)n, &g) == ORLA_OK);
    CHECK(g.type == f.type && g.flags == f.flags && g.src == f.src && g.dst == f.dst && g.seq == f.seq && g.len == 5);
    CHECK(memcmp(g.payload, "ORLA!", 5) == 0);

    /* qualquer inversão de 1 bit tem de ser detetada */
    int undetected = 0;
    for (int byte = 0; byte < n; byte++)
        for (int bit = 0; bit < 8; bit++) {
            buf[byte] ^= (uint8_t)(1u << bit);
            if (orla_frame_decode(buf, (size_t)n, &g) == ORLA_OK) undetected++;
            buf[byte] ^= (uint8_t)(1u << bit);
        }
    CHECK(undetected == 0);

    CHECK(orla_frame_decode(buf, (size_t)n - 1, &g) == ORLA_E_LEN);
    CHECK(orla_frame_decode(buf, 4, &g) == ORLA_E_SHORT);
    f.len = ORLA_MAX_PAYLOAD + 1;
    CHECK(orla_frame_encode(&f, buf, sizeof buf) == ORLA_E_LEN);
    f.len = 5;
    CHECK(orla_frame_encode(&f, buf, 8) == ORLA_E_SPACE);
}

static void test_meas_roundtrip(void)
{
    orla_meas_t m = {0}, d;
    m.t_unix = 1798243200u;  /* 2026-12-26 00:00:00 UTC */
    m.mask = (1u << ORLA_M_TEMP_WATER) | (1u << ORLA_M_PRESSURE) | (1u << ORLA_M_COND) |
             (1u << ORLA_M_ACCEL) | (1u << ORLA_M_VBAT) | (1u << ORLA_M_STATUS);
    m.temp_water_c100 = -152;    /* -1.52 °C */
    m.pressure_mbar = 6043;      /* ~50 m em água salgada */
    m.cond_uScm = 52000;
    m.accel_mg[0] = -12; m.accel_mg[1] = 3; m.accel_mg[2] = -1001;
    m.vbat_mv = 3581;
    m.status = ORLA_ST_RH_HIGH;
    uint8_t buf[ORLA_MAX_PAYLOAD];
    int n = orla_meas_encode(&m, buf, sizeof buf);
    CHECK(n == 6 + 2 * (5 + 3));
    CHECK(orla_meas_decode(buf, (size_t)n, &d) == ORLA_OK);
    CHECK(d.t_unix == m.t_unix && d.mask == m.mask);
    CHECK(d.temp_water_c100 == -152 && d.pressure_mbar == 6043 && d.cond_uScm == 52000);
    CHECK(d.accel_mg[0] == -12 && d.accel_mg[2] == -1001 && d.vbat_mv == 3581 && d.status == ORLA_ST_RH_HIGH);
    CHECK(orla_meas_decode(buf, (size_t)n - 1, &d) == ORLA_E_SHORT);
    m.mask = 0xF000;
    CHECK(orla_meas_encode(&m, buf, sizeof buf) == ORLA_E_ARG);

    /* dois registos concatenados numa trama DATA */
    {
        uint8_t two[ORLA_MAX_PAYLOAD];
        orla_meas_t a = {0}, b2 = {0}, r1, r2;
        a.t_unix = 100; a.mask = (1u << ORLA_M_TEMP_WATER); a.temp_water_c100 = 1500;
        b2.t_unix = 400; b2.mask = (1u << ORLA_M_TEMP_WATER) | (1u << ORLA_M_PRESSURE); b2.temp_water_c100 = 1490; b2.pressure_mbar = 2000;
        int n1 = orla_meas_encode(&a, two, sizeof two);
        int n2 = orla_meas_encode(&b2, two + n1, sizeof two - (size_t)n1);
        size_t u1 = 0, u2 = 0;
        CHECK(orla_meas_decode_one(two, (size_t)(n1 + n2), &r1, &u1) == ORLA_OK && u1 == (size_t)n1);
        CHECK(orla_meas_decode_one(two + u1, (size_t)(n1 + n2) - u1, &r2, &u2) == ORLA_OK && u2 == (size_t)n2);
        CHECK(r1.t_unix == 100 && r2.pressure_mbar == 2000 && r2.temp_water_c100 == 1490);
        CHECK(orla_meas_decode(two, (size_t)(n1 + n2), &r1) == ORLA_E_LEN);
    }

    /* registo completo (todos os campos) cabe numa trama */
    m.mask = (1u << ORLA_M_COUNT) - 1u;
    n = orla_meas_encode(&m, buf, sizeof buf);
    CHECK(n == 6 + 2 * (ORLA_M_COUNT + 2));
    CHECK(n <= (int)ORLA_MAX_PAYLOAD);
}

static void test_beacon_roundtrip(void)
{
    orla_beacon_t b = {0}, c;
    b.gw_time = 1798243200u; b.cycle_s = 900; b.slot_ds = 40; b.n_slots = 8; b.join_slots = 2; b.n_acks = 2;
    b.acks[0] = (orla_ack_entry_t){ .node = 1, .base_seq = 100, .bitmap = 0x000F };
    b.acks[1] = (orla_ack_entry_t){ .node = 7, .base_seq = 65530, .bitmap = 0x0101 };
    uint8_t buf[ORLA_MAX_PAYLOAD];
    int n = orla_beacon_encode(&b, buf, sizeof buf);
    CHECK(n == 21);
    CHECK(orla_beacon_decode(buf, (size_t)n, &c) == ORLA_OK);
    CHECK(c.cycle_s == 900 && c.n_acks == 2 && c.acks[1].node == 7 && c.acks[1].base_seq == 65530 && c.acks[1].bitmap == 0x0101);
    b.n_acks = ORLA_BEACON_MAX_ACKS + 1;
    CHECK(orla_beacon_encode(&b, buf, sizeof buf) == ORLA_E_ARG);
}

static void test_queue(void)
{
    static orla_queue_t q;
    orla_qrec_t *p[ORLA_QUEUE_CAP];
    uint8_t d[4] = {1, 2, 3, 4};

    orla_queue_init(&q, 65534);   /* força wrap do número de sequência */
    for (int i = 0; i < 6; i++) orla_queue_push(&q, d, sizeof d);
    CHECK(q.count == 6);
    CHECK(orla_queue_pending(&q, p, 16, 5) == 6);
    CHECK(p[0]->seq == 65534 && p[2]->seq == 0);

    /* GW: 1.º em falta = 0 (logo 65534 e 65535 confirmados), bitmap bit0 => seq 1 recebido */
    CHECK(orla_queue_ack(&q, 0, 0x0001) == 3);
    CHECK(orla_queue_ack(&q, 0, 0x0001) == 0);   /* ACK repetido é idempotente */
    CHECK(orla_queue_compact(&q, 5) == 2);    /* só liberta a cabeça contígua confirmada */
    CHECK(q.count == 4);
    size_t n = orla_queue_pending(&q, p, 16, 5);
    CHECK(n == 3 && p[0]->seq == 0 && p[1]->seq == 2);

    /* limite de retransmissões: o registo esgotado deixa de ser pendente e é libertado da cabeça */
    p[0]->tx_count = 5;
    CHECK(orla_queue_pending(&q, p, 16, 5) == 2);
    CHECK(orla_queue_compact(&q, 5) == 2 && q.abandoned == 1);   /* seq 0 esgotado + seq 1 já confirmado */
    CHECK(q.count == 2 && q.rec[q.head].seq == 2);

    /* overflow descarta o mais antigo e contabiliza */
    orla_queue_init(&q, 0);
    for (unsigned i = 0; i < ORLA_QUEUE_CAP + 3; i++) orla_queue_push(&q, d, sizeof d);
    CHECK(q.count == ORLA_QUEUE_CAP && q.dropped == 3 && q.rec[q.head].seq == 3);
}

int main(void)
{
    test_crc();
    test_frame_roundtrip();
    test_meas_roundtrip();
    test_beacon_roundtrip();
    test_queue();
    printf("%d verificações, %d falhas\n", checks, fails);
    return fails ? 1 : 0;
}
