# 04 — Protocolo de comunicação acústica ORLA-AP v0.1

Implementações de referência: `firmware/lib/orla_proto/` (C99, sem alocação dinâmica) e
`gateway/orla_proto.py` (Python). Interoperabilidade verificada por vetores cruzados (`gateway/test_orla_proto.py`).

## 1. Camadas

| Camada | ORLA-AP v0.1 | Observações |
|---|---|---|
| Física (PHY) | Fornecida pelo modem: ahoi (referência, por verificar) **ou** PHY própria FH-BFSK (simulada, `sim/fhbfsk_modem.py`) | A trama ORLA vai no payload da PHY |
| Ligação | Trama ORLA: cabeçalho 6 B + payload ≤ 64 B + CRC-16 | Este documento §3 |
| Acesso ao meio | TDMA coordenada por beacon da gateway | §5 |
| Fiabilidade | Store-and-forward + ACK cumulativo/seletivo no beacon | §6 |
| Aplicação | Registos de medição compactos, estado, comandos | §4 |

## 2. Camada física: frequências, banda, alcance

Resultados de `tools/acoustic_link.py` (completo em `docs/resultados/balanco_ligacao_acustica.md`),
com **hipóteses** [H]: 2 W elétricos, eficiência eletroacústica 25 %, omnidirecional, 200 bit/s,
Eb/N0 exigido de 12,3 dB (BFSK não coerente, BER 10⁻⁴) + 15 dB de margem de desvanecimento.

| Banda | Absorção salgada [C] | Absorção doce [C] | Alcance com margem > 0 (salgada) [E] | Alcance (doce) [E] |
|---|---|---|---|---|
| A: 50–75 kHz | 22,7 dB/km | 1,0 dB/km | ~1,5 km | > 3 km |
| B: 18–34 kHz | 6,5 dB/km | 0,2 dB/km | > 3 km | > 3 km |

Leitura de engenharia:

* Para os alcances-alvo da ORLA (centenas de metros, adegas submarinas, aquicultura, lagos) a banda A chega,
  com transdutores mais pequenos (cabem no gargalo Ø60) e menos ruído ambiente. A banda B só compensa para
  alcances de vários km, à custa de um transdutor maior.
* **O limite prático em águas pouco profundas é o multipercurso, não a SNR.** A simulação da PHY
  (`docs/resultados/phy_fhbfsk_simulacao.md`) mostra que, com 4 percursos, o FH-BFSK com Hamming(7,4) e decisão
  dura precisa de Eb/N0 ≈ 20 dB para PER < 1 %, contra ≈ 14 dB em ruído branco. O intervalo de guarda pouco ajuda:
  domina o **desvanecimento seletivo em frequência** de cada tom. Ações V0.2: código convolucional/LDPC com
  decisão suave, repetição em saltos diferentes, entrelaçamento mais profundo.
* O modelo de ruído (Coates) **não inclui o camarão-pistola**, que em águas costeiras quentes pode subir o ruído
  na banda A em 20–30 dB [E, literatura]. Medir o ruído em cada local antes da instalação (docs/11).
* Com margens > 30 dB a < 500 m, a potência pode ser reduzida em ordens de grandeza: **controlo adaptativo de
  potência** (a GW mede a SNR e manda baixar via CMD) poupa energia e reduz o impacto na fauna.

### Impacto acústico na fauna

* Níveis de fonte da ordem de 165–170 dB re 1 µPa @ 1 m [E], ciclo de trabalho < 1 % (≈ 1–3 s por superciclo de
  15 min), sem emissão contínua.
* A banda A está dentro da audição de pequenos odontocetos (ex.: botos) [literatura]; a gestão de risco faz-se com
  potência mínima necessária, arranque progressivo (rampa no preâmbulo), sem emissão quando a garrafa está à
  superfície e registo de todas as emissões. A conformidade regulamentar (ex.: indicador do Descritor 11 da DQEM
  para ruído impulsivo) deve ser confirmada por especialista antes de campanhas no mar — risco R-10.

## 3. Formato da trama (camada de ligação)

Todos os inteiros em **big-endian**.

| Byte | Campo | Descrição |
|---|---|---|
| 0 | `ver(2) | type(4) | flags(2)` | versão = 0; tipo (§3.1); flags: bit0 ACK_REQ, bit1 RETX |
| 1 | `src` | endereço de origem (0x00 = gateway, 0x01–0xFD nós, 0xFE não atribuído) |
| 2 | `dst` | endereço de destino (0xFF = difusão) |
| 3–4 | `seq` | número de sequência de 16 bits (em DATA: seq do 1.º registo) |
| 5 | `len` | comprimento do payload (0–64) |
| 6… | payload | |
| fim−2 | `crc` | CRC-16/CCITT-FALSE (poli 0x1021, init 0xFFFF) sobre cabeçalho + payload; valor de verificação "123456789" → 0x29B1 |

Verificado nos testes: qualquer inversão de 1 bit numa trama é detetada (C e Python).

### 3.1 Tipos

| Tipo | Valor | Sentido | Payload |
|---|---|---|---|
| BEACON | 1 | GW → todos | §4.2 |
| DATA | 2 | nó → GW | 1..N registos de medição concatenados, seq consecutivos |
| STATUS | 3 | nó → GW | diagnóstico (v0.2: contadores, tensões, HR, erros) |
| JOIN_REQ | 4 | nó → GW | v0.2: identificador único de 64 bits + capacidades |
| CMD | 5 | GW → nó | v0.2: período de amostragem, potência TX, pedido de lacunas, atribuição de slot |
| ACK | 6 | ambos | confirmação imediata (modo ponto-a-ponto de bancada) |

## 4. Payloads

### 4.1 Registo de medição (DATA)

`t_unix (u32) | mask (u16) | campos presentes, por ordem do bit`

| Bit | Campo | Tipo | Resolução | Gama |
|---|---|---|---|---|
| 0 | temperatura da água | i16 | 0,01 °C | ±327 °C |
| 1 | pressão absoluta | u16 | 1 mbar (≈ 1 cm) | 0–65,5 bar |
| 2 | condutividade | u16 | 1 µS/cm | 0–65,5 mS/cm |
| 3 | pH | u16 | 0,001 | |
| 4 | O₂ dissolvido | u16 | 0,01 mg/L | |
| 5 | turbidez | u16 | 0,1 NTU | |
| 6 | luminosidade | u16 | 10000·log10(lux+1) | 0–>120 klux |
| 7 | aceleração x,y,z | 3×i16 | 1 mg | |
| 8 | tensão da bateria | u16 | 1 mV | |
| 9 | estado | u16 | bits: FUGA, BAT_BAIXA, FALHA_SENSOR, RELÓGIO_NÃO_SINC, ERRO_MEMÓRIA, HR_ALTA, DESLOCADA | |
| 10 | temperatura interna | i16 | 0,01 °C | |
| 11 | humidade interna | u16 | 0,01 %HR | |

Registo típico (7 campos) = 20 B; registo completo = 34 B. Até 3 registos típicos por trama.
Limite conhecido: condutividade satura em 65,5 mS/cm (água do mar a 30 °C e S=40 pode aproximar-se) — v0.2: escala 2 µS/cm.

### 4.2 Beacon

`gw_time (u32) | cycle_s (u16) | slot_ds (u8) | n_slots (u8) | join_slots (u8) | reservado (u8) | n_acks (u8) | n_acks × [node (u8), base_seq (u16), bitmap (u16)]`

* **ACK cumulativo:** `base_seq` = primeiro registo em falta desse nó; todos os anteriores foram recebidos
  (comparação modular, janela de 32768).
* **ACK seletivo:** bit *i* de `bitmap` ⇒ registo `base_seq + 1 + i` recebido.
* Até 8 entradas por beacon (21–51 B). Com mais nós, a GW roda as entradas entre beacons (v0.2).

## 5. Acesso ao meio: TDMA com beacon

```
|<----------------------------- superciclo (cycle_s) ------------------------------>|
| BEACON (janela 3 s) | slot nó 1 | slot nó 2 | ... | slot nó N | [JOIN] | inativo     |
```

* Slot = tempo de ar + guarda de propagação (≤ 1 km → 0,67 s) + 2 × deriva do RTC desde o último beacon + 0,1 s.
* **Volante de tempo:** se o beacon se perder, o nó mantém o horário pelo RTC, mas **não emite** nesse ciclo
  (sem ligação confirmada não gasta energia nem tentativas). Continua a amostrar e a gravar.
* Colisões: impossíveis por construção entre nós sincronizados. A simulação (`sim/mac_sim.py`) mostra ALOHA puro
  a cair para 57 % de entrega com 40 nós a 5 min, contra 90 % (= teto do canal) com TDMA.
* Capacidade [E]: com slots de 2,5 s (1 trama), um superciclo de 5 min comporta ≈ 118 nós; de 15 min, ≈ 350 (acima do limite de 253 endereços).
  Na prática o limite é a recuperação de atrasos após apagões: dimensionar o slot para ≥ 2× a taxa de geração.
* Adesão (v0.2): nós novos usam `join_slots` em contenção (ALOHA com recuo aleatório); a GW atribui o slot por CMD.

## 6. Fiabilidade, armazenamento offline e recuperação

1. Cada registo é gravado na flash **antes** de entrar na fila (o registo local nunca depende da ligação).
2. A fila envia por ordem (mais antigo primeiro), agrupando seq consecutivos em tramas, dentro do orçamento do slot.
3. O beacon seguinte confirma (cumulativo + seletivo); a fila liberta a cabeça confirmada.
4. Registos com `ORLA_MAX_TX` emissões sem ACK (em ciclos com ligação) são libertados da fila RAM e ficam na flash
   (contador `abandoned`); a GW regista a lacuna (`AckTracker.gaps`) para pedido posterior por CMD (v0.2) ou
   recolha física.
5. A GW deduplica por (nó, seq absoluto); seq de 16 bits com reconstrução de contagem absoluta.

Demonstração (PoC-0, `docs/resultados/poc_sil_dois_dispositivos.md`), firmware C real contra GW Python:

| Cenário | Entrega | Duplicados | Lacunas | Latência máx. |
|---|---|---|---|---|
| 1 garrafa, PER 10 %, apagão de 6 h, 48 h | 99,7 % (restantes ainda em trânsito no fim) | 0 | 0 | 6,4 h (= apagão) |
| 4 garrafas, PER 20 %, apagão de 6 h, 48 h | 99,1 % | 0 | 0 | 7,4 h |

Lição registada (ADR-002): a primeira versão usava ACK só dos registos do último ciclo e emitia sem beacon;
num apagão, a garrafa esgotava as tentativas e perdia registos da fila (lacuna) e um beacon perdido gerava
duplicados. A versão atual corrigiu ambos.

## 7. Segurança (planeada)

v0.1 não autentica tramas. v0.2: chave por dispositivo + MAC truncado (AES-CMAC 32 bits) nos CMD e beacons, para
impedir comandos forjados; os dados de medição podem continuar sem cifra (custo energético por byte).

## 8. Débitos e tempos de ar [H]

| Trama | Bytes | Tempo de ar a 200 bit/s + 0,25 s preâmbulo |
|---|---|---|
| DATA, 1 registo típico | 28 | 1,37 s |
| DATA, 3 registos | 68 | 2,97 s |
| BEACON, 2 ACKs | 29 | 1,41 s |
