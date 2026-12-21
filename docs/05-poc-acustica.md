# 05 — Prova de conceito: comunicação acústica entre dois dispositivos

Objetivo: demonstrar, por etapas de risco crescente, uma garrafa ORLA a entregar registos a uma gateway por
via acústica, com confirmação, recuperação de perdas e registo local durante falhas.

| Etapa | Meio | Hardware | Estado |
|---|---|---|---|
| **PoC-0** | Software-in-the-loop | Firmware C do nó compilado para PC + GW Python + canal emulado | ✅ **Concluída** |
| PoC-1 | Bancada, por cabo (UART) | 2× NUCLEO-L476RG; uma como garrafa, outra como GW | 🔜 |
| PoC-2 | Tanque (≥ 1 m³) | 2 modems acústicos (ahoi ou PHY própria) | 🔜 depende da aquisição do modem |
| PoC-3 | Doca/porto, 10–200 m | Garrafa protótipo + GW em jangada | 🔜 |
| PoC-4 | Mar/lago, até 1 km, 72 h | Garrafa em modo Bottom + GW microboia | 🔜 |

## PoC-0 (concluída) — o que foi demonstrado

* Firmware do nó (`firmware/app/orla_node.c`, usando `orla_proto` + `orla_queue`) a correr sem alterações de lógica
  contra uma GW independente em Python. O ficheiro `firmware/app/host_main.c` é o único código específico do PC (HAL).
* Comando: `make -C firmware node && python3 sim/poc_two_devices.py`
* Resultados em `docs/resultados/poc_sil_dois_dispositivos.md` (resumo em docs/04 §6).
* **Duas falhas de projeto encontradas e corrigidas** graças à PoC-0 (ver ADR-002).

Limites da PoC-0: não emula atrasos de propagação abaixo de 1 s, erros de bit (a trama é perdida inteira),
Doppler ou o consumo real. Não substitui ensaios físicos.

## PoC-1 — bancada por cabo (próxima)

Objetivo: o mesmo firmware no STM32L476, com HAL real (RTC, flash NOR, sono Stop2), a falar com a GW por UART
através de um emulador de canal em PC (atraso, perdas). Valida temporização, sono e consumo **sem** acústica.

Critérios de aceitação:

1. 72 h contínuas, PER emulada 10 %, apagão de 6 h: 0 lacunas, 0 duplicados na base de dados.
2. Corrente de repouso medida ≤ 20 µA (orçamento docs/06) com analisador de energia (classe Nordic PPK2 / Joulescope).
3. Deriva de relógio medida < 5 ppm entre beacons.
4. Reinício a frio (corte de bateria) sem perda de registos já gravados.

## PoC-2 — tanque, dois modems

Pré-requisito: verificar com a TUHH a disponibilidade e a licença do ahoi (hardware + firmware). Caminho alternativo
se o ahoi não for viável: PHY própria FH-BFSK no STM32 (DAC/ADC + amplificador em ponte H + transformador de
adaptação + pré-amplificador), com os parâmetros da simulação `sim/fhbfsk_modem.py`.

Procedimento resumido:

1. Medir o ruído de fundo do tanque na banda (espectro, 10 min).
2. Medir a tensão e a corrente de emissão (potência elétrica real), registar o nível recebido a 1 m (hidrofone de
   referência emprestado ou o próprio modem RX) → estimar o nível de fonte e a eficiência.
3. 1000 tramas DATA a 3 níveis de potência; registar PER, SNR e tempo de ar real.
4. Ensaio de ACK/retransmissão com a GW a falhar beacons propositadamente.

Critérios: PER < 5 % à potência nominal; medições de consumo TX/RX/repouso para recalcular docs/06.
Atenção: tanques pequenos têm reverberação forte — resultados de PER no tanque são **pessimistas para o
multipercurso** e não servem para estimar alcance.

## PoC-3 e PoC-4 — águas abertas

Ver plano de ensaios (docs/11, E-ACU-03 a E-ACU-06): curva PER vs. distância (10, 50, 100, 250, 500, 1000 m), água doce
e salgada, ruído ambiente medido, 72 h de operação autónoma com a GW.

## Custo do transdutor — linhas de investigação

| Opção | Ideia | Risco |
|---|---|---|
| Transdutor comercial de referência | Garantia de desempenho para comparar | Custo elevado (a cotar) |
| Anel/tubo piezocerâmico encapsulado em poliuretano | Peça cerâmica + molde impresso + PU acusticamente transparente | Adaptação de impedância, repetibilidade, vácuo na moldagem |
| Transdutor de sonda de pesca reaproveitado (50/200 kHz) | Muito barato e estanque de origem | Banda estreita (Q alto): limita o FH; diretividade para baixo |

Plano: construir 3 transdutores de PU na V0.2 e comparar com uma referência no tanque (sensibilidade e banda).
