# 08 — Eletrónica: arquitetura V0.1

Esquemas KiCad e PCB: **V0.2** (depois da PoC-1 confirmar consumos e pinos). Este documento fixa a arquitetura,
a árvore de alimentação, os barramentos e a atribuição de recursos para que o esquema seja feito sem ambiguidade.

## 1. Diagrama de blocos

Ver docs/01 §5. PCB principal circular Ø84 mm, 4 camadas (sinal/GND/alimentação/sinal), montada no berço das baterias;
módulo do modem em placa própria (empilhada) para poder trocar a PHY.

## 2. Árvore de alimentação

| Domínio | Origem | Consumidores | Comutado? |
|---|---|---|---|
| VBAT (3,0–3,7 V) | Bateria → fusível rearmável → proteção de polaridade (MOSFET ideal) → BQ35100 (medição) | Amplificador de emissão (via supercondensador), buck-boost | — |
| 3V3_AON | Buck-boost TPS63900 [D] | MCU, RTC, acelerómetro, sondas de fuga | Sempre ligado |
| 3V3_SNS | TPS22916 a partir de 3V3_AON | Sensores I²C, flash NOR | Sim (por amostragem) |
| 3V3_ANA | LDO TPS7A02 | Pré-amplificador RX, referência ADC | Sim |
| VMODEM | TPS22916 | Placa do modem | Sim (por superciclo) |
| VTX | Supercondensador carregado com corrente limitada a partir de VBAT | Ponte H / amplificador de emissão | Sim |
| VOPT | Interruptor + proteção de curto | Sensores opcionais (conector da cabeça) | Sim, isolado |

## 3. Atribuição de recursos do STM32L476 (proposta)

| Recurso | Uso |
|---|---|
| I2C1 | Sensores internos: SHT40, LIS2DW12, BQ35100, RV-3028 |
| I2C3 | Sensores externos (cabeça): MS5837-30BA, TSYS01 — barramento separado para isolar falhas por água |
| SPI1 | Flash NOR W25Q128JV |
| USART2 | Modem (ahoi: UART) / consola de manutenção |
| LPUART1 | Sensor opcional por UART (ex.: EZO-EC), funciona em Stop2 |
| DAC1 + TIM6 + DMA | Geração de símbolos FH-BFSK (via PHY própria) |
| ADC1 + TIM + DMA | Amostragem RX (via PHY própria) |
| EXTI | Sondas de fuga ×2, interrupção do acelerómetro, alarme RTC |
| GPIO | Enables dos domínios comutados, LED de estado (só à superfície) |
| SWD | Programação/depuração por conector interno |

## 4. Proteções e diagnóstico

* Polaridade inversa, sobrecorrente (fusível rearmável), TVS no conector de sensores opcionais.
* Corte de bateria por interruptor magnético (reed) acionável com o casco fechado — arranque sem abrir a garrafa.
* Supervisão: tensão da bateria em carga (no pico de emissão) e em repouso → estimativa de fim de vida; temperatura e HR
  interna; contadores de reinício, de falhas de sensor e de erros de flash, enviados em STATUS.
* Watchdog independente (IWDG) ativo em todos os modos.

## 5. Regras de projeto de PCB

* Pistas de fuga interdigitadas no bordo inferior da PCB e no fundo do berço, sem máscara de solda, com acabamento ENIG.
* Revestimento conformal em toda a placa **exceto** nas sondas de fuga.
* Separar retorno da emissão (correntes de ampere) do plano analógico do RX; estrela de massa no supercondensador.
