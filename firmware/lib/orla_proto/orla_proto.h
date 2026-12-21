/*
 * ORLA-AP v0.1 — protocolo de ligação acústica ORLA (camada de ligação + payloads)
 * Biblioteca portátil C99, sem alocação dinâmica, sem dependências de hardware.
 * Especificação: docs/04-protocolo-orla-ap-v0.1.md
 * SPDX-License-Identifier: Apache-2.0
 */
#ifndef ORLA_PROTO_H
#define ORLA_PROTO_H

#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>

#ifdef __cplusplus
extern "C" {
#endif

#define ORLA_PROTO_VERSION   0u      /* 2 bits: 0 = v0.x (experimental) */
#define ORLA_ADDR_GATEWAY    0x00u
#define ORLA_ADDR_UNASSIGNED 0xFEu   /* nó ainda sem endereço atribuído */
#define ORLA_ADDR_BROADCAST  0xFFu

#define ORLA_HDR_LEN         6u
#define ORLA_CRC_LEN         2u
#define ORLA_MAX_PAYLOAD     64u
#define ORLA_MAX_FRAME       (ORLA_HDR_LEN + ORLA_MAX_PAYLOAD + ORLA_CRC_LEN)

/* Tipos de trama (4 bits) */
typedef enum {
    ORLA_T_BEACON   = 1,  /* GW -> todos: tempo, ciclo, ACKs agregados */
    ORLA_T_DATA     = 2,  /* nó -> GW: registo de medições */
    ORLA_T_STATUS   = 3,  /* nó -> GW: diagnóstico */
    ORLA_T_JOIN_REQ = 4,  /* nó -> GW: pedido de slot (janela de contenção) */
    ORLA_T_CMD      = 5,  /* GW -> nó: configuração / comando */
    ORLA_T_ACK      = 6   /* confirmação imediata (modo PoC ponto-a-ponto) */
} orla_type_t;

/* Flags (2 bits) */
#define ORLA_F_ACK_REQ  0x01u  /* emissor pede ACK imediato */
#define ORLA_F_RETX     0x02u  /* trama é retransmissão */

typedef enum {
    ORLA_OK = 0,
    ORLA_E_ARG = -1,
    ORLA_E_SHORT = -2,
    ORLA_E_LEN = -3,
    ORLA_E_CRC = -4,
    ORLA_E_VERSION = -5,
    ORLA_E_TYPE = -6,
    ORLA_E_SPACE = -7,
    ORLA_E_FULL = -8,
    ORLA_E_EMPTY = -9
} orla_err_t;

typedef struct {
    uint8_t  type;     /* orla_type_t */
    uint8_t  flags;
    uint8_t  src;
    uint8_t  dst;
    uint16_t seq;
    uint8_t  len;      /* comprimento do payload */
    uint8_t  payload[ORLA_MAX_PAYLOAD];
} orla_frame_t;

/* CRC-16/CCITT-FALSE: poly 0x1021, init 0xFFFF, sem reflexão, xorout 0. check("123456789") = 0x29B1 */
uint16_t orla_crc16(const uint8_t *data, size_t len);

/* Serializa a trama; devolve nº de bytes escritos (>0) ou orla_err_t (<0). */
int orla_frame_encode(const orla_frame_t *f, uint8_t *out, size_t out_size);
/* Valida e desserializa; devolve ORLA_OK ou erro. */
int orla_frame_decode(const uint8_t *in, size_t in_len, orla_frame_t *f);

/* ------------------------------------------------------------------ */
/* Payload DATA: registo de medições (campos opcionais por máscara)     */
/* ------------------------------------------------------------------ */
typedef enum {
    ORLA_M_TEMP_WATER = 0,  /* int16, 0.01 °C                         */
    ORLA_M_PRESSURE   = 1,  /* uint16, 1 mbar (absoluta)              */
    ORLA_M_COND       = 2,  /* uint16, 1 µS/cm                        */
    ORLA_M_PH         = 3,  /* uint16, 0.001 pH                       */
    ORLA_M_DO         = 4,  /* uint16, 0.01 mg/L                      */
    ORLA_M_TURB       = 5,  /* uint16, 0.1 NTU                        */
    ORLA_M_LIGHT      = 6,  /* uint16, 10000*log10(lux+1)             */
    ORLA_M_ACCEL      = 7,  /* 3 x int16, mg (x, y, z)                */
    ORLA_M_VBAT       = 8,  /* uint16, mV                             */
    ORLA_M_STATUS     = 9,  /* uint16, bits ORLA_ST_*                 */
    ORLA_M_TEMP_INT   = 10, /* int16, 0.01 °C (interior da câmara)    */
    ORLA_M_RH_INT     = 11, /* uint16, 0.01 %HR (interior da câmara)  */
    ORLA_M_COUNT      = 12
} orla_meas_field_t;

#define ORLA_ST_LEAK         0x0001u /* sensor de entrada de água ativo   */
#define ORLA_ST_LOW_BATT     0x0002u
#define ORLA_ST_SENSOR_FAULT 0x0004u
#define ORLA_ST_CLOCK_UNSYNC 0x0008u /* sem beacon há > limite           */
#define ORLA_ST_STORAGE_ERR  0x0010u
#define ORLA_ST_RH_HIGH      0x0020u /* humidade interna acima do limiar */
#define ORLA_ST_MOVED        0x0040u /* acelerómetro detetou deslocação  */

typedef struct {
    uint32_t t_unix;   /* segundos UTC */
    uint16_t mask;     /* bit i => campo i presente */
    int16_t  temp_water_c100;
    uint16_t pressure_mbar;
    uint16_t cond_uScm;
    uint16_t ph_x1000;
    uint16_t do_mgl_x100;
    uint16_t turb_ntu_x10;
    uint16_t light_log;
    int16_t  accel_mg[3];
    uint16_t vbat_mv;
    uint16_t status;
    int16_t  temp_int_c100;
    uint16_t rh_int_x100;
} orla_meas_t;

int orla_meas_encode(const orla_meas_t *m, uint8_t *out, size_t out_size);
int orla_meas_decode(const uint8_t *in, size_t len, orla_meas_t *m);
/* Payload DATA pode conter 1..N registos concatenados (seq do 1.º = seq da trama,
 * seguintes consecutivos). Descodifica um registo e indica os bytes consumidos. */
int orla_meas_decode_one(const uint8_t *in, size_t len, orla_meas_t *m, size_t *consumed);

/* ------------------------------------------------------------------ */
/* Payload BEACON: sincronização + ACK agregado (bitmap por nó)         */
/* ------------------------------------------------------------------ */
#define ORLA_BEACON_MAX_ACKS 8u

typedef struct {
    uint8_t  node;
    uint16_t base_seq;   /* ACK cumulativo: 1.º seq EM FALTA; todos os anteriores foram recebidos */
    uint16_t bitmap;     /* ACK seletivo: bit i => registo base_seq+1+i recebido                  */
} orla_ack_entry_t;

typedef struct {
    uint32_t gw_time;       /* tempo UTC da GW no início do superciclo */
    uint16_t cycle_s;       /* período do superciclo, s                */
    uint8_t  slot_ds;       /* duração de cada slot, décimos de s      */
    uint8_t  n_slots;       /* nº de slots de dados atribuídos         */
    uint8_t  join_slots;    /* nº de slots de contenção para JOIN      */
    uint8_t  n_acks;
    orla_ack_entry_t acks[ORLA_BEACON_MAX_ACKS];
} orla_beacon_t;

int orla_beacon_encode(const orla_beacon_t *b, uint8_t *out, size_t out_size);
int orla_beacon_decode(const uint8_t *in, size_t len, orla_beacon_t *b);

#ifdef __cplusplus
}
#endif
#endif /* ORLA_PROTO_H */
