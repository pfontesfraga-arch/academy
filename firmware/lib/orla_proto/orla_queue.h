/*
 * Fila store-and-forward de registos pendentes de confirmação.
 * Na unidade real, os registos residem na flash NOR (log circular) e esta
 * estrutura guarda apenas o índice e o estado; aqui guarda o payload em RAM
 * para permitir testes no host. Ver docs/04-protocolo-orla-ap-v0.1.md §6.
 * SPDX-License-Identifier: Apache-2.0
 */
#ifndef ORLA_QUEUE_H
#define ORLA_QUEUE_H
#include "orla_proto.h"

#ifndef ORLA_QUEUE_CAP
#define ORLA_QUEUE_CAP 64u
#endif

typedef struct {
    uint16_t seq;
    uint8_t  len;
    uint8_t  tx_count;    /* nº de transmissões já feitas */
    bool     acked;
    uint8_t  data[ORLA_MAX_PAYLOAD];
} orla_qrec_t;

typedef struct {
    orla_qrec_t rec[ORLA_QUEUE_CAP];
    uint16_t head;        /* índice do registo mais antigo */
    uint16_t count;
    uint16_t next_seq;    /* próximo número de sequência a atribuir */
    uint32_t dropped;     /* registos descartados da fila por falta de espaço (continuam na flash) */
    uint32_t abandoned;   /* registos libertados sem ACK após max_tx tentativas (continuam na flash) */
} orla_queue_t;

void orla_queue_init(orla_queue_t *q, uint16_t first_seq);
/* Insere um registo; se a fila estiver cheia descarta o mais antigo (contabiliza em dropped). Devolve o seq atribuído. */
uint16_t orla_queue_push(orla_queue_t *q, const uint8_t *data, uint8_t len);
/* Devolve até max registos não confirmados, por ordem (mais antigos primeiro), com tx_count < max_tx. */
size_t orla_queue_pending(orla_queue_t *q, orla_qrec_t **out, size_t max, uint8_t max_tx);
/* Aplica um ACK: cumulativo (seq anteriores a base_seq, janela modular de 32768) + seletivo
 * (bit i => base_seq+1+i recebido). Devolve nº de registos marcados. */
unsigned orla_queue_ack(orla_queue_t *q, uint16_t base_seq, uint16_t bitmap);
/* Remove da cabeça os registos confirmados ou esgotados (tx_count >= max_tx; estes continuam na flash
 * e são contabilizados em abandoned para recolha física/pedido explícito). Devolve quantos foram libertados. */
unsigned orla_queue_compact(orla_queue_t *q, uint8_t max_tx);
#endif
