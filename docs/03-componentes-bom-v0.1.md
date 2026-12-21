# 03 — Seleção de componentes essenciais e lista de materiais V0.1

Lista completa em formato tabular: [`hardware/bom_v0.1.csv`](../hardware/bom_v0.1.csv).

Regras desta lista:

* As referências de fabricante são de componentes **existentes** conhecidos pela equipa; a coluna
  `verificacao` indica se a ficha técnica e a disponibilidade foram confirmadas **nesta sessão**
  (até agora: não, porque a rede desta sessão não chega aos sites dos fabricantes). Antes de encomendar:
  descarregar a ficha técnica e confirmar a revisão, o encapsulamento e o estado do ciclo de vida.
* **Preços: por cotar.** Não se apresentam preços sem orçamento (docs/00).
* Fornecedores-alvo para cotação (distribuidores autorizados): Mouser, DigiKey, Farnell, RS, LCSC/JLCPCB
  para montagem; mecânica a cotar em oficina CNC local e anodização dura.

## Decisões de seleção (resumo; ver ADRs)

| Função | Escolha V0.1 | Alternativas consideradas | Razão |
|---|---|---|---|
| MCU da garrafa | STM32L476RG (placa NUCLEO-L476RG para protótipo) | ESP32-S3, STM32U5, nRF52840 | Sono profundo de µA com RTC, ADC/DAC/timers para PHY própria, ecossistema aberto (Zephyr, libopencm3). ESP32 reservado à gateway (ADR-001) |
| Modem acústico (PoC) | ahoi (TUHH) como referência | PHY própria FH-BFSK; modems comerciais | Único modem aberto e de baixo custo conhecido; **licença do hardware e disponibilidade por verificar** (ADR-003) |
| Memória | Winbond W25Q128JV (16 MB NOR SPI) | microSD; FRAM | Deep power-down de µA, sem controlador de cartão; 6 meses a 5 min ≈ 1 MB (52 560 × 20 B) [C] |
| RTC | Micro Crystal RV-3028-C7 | DS3231M; LSE do MCU | Consumo de dezenas de nA [D]; a sincronização fina vem do beacon |
| Alimentação | Buck-boost TI TPS63900 + LDO TPS7A02 para analógico + interruptores de carga TPS22916 | TPS62840 (buck) | Li-SOCl2 desce para ~3,0 V no fim de vida: buck-boost mantém 3,3 V [D] |
| Picos de emissão | Supercondensador + limitador de corrente de carga | Condensador híbrido HLC | Células D bobina limitam a corrente contínua: o pico de 2 W [H] vem do condensador (risco R-05) |
| Bateria | 2× Li-SOCl2 D (classe Saft LS33600) | LSH20 (espiral, mais corrente, menos Ah); Li-ion 18650 1S6P | Energia e autodescarga; OpenMetBuoy usa LSH20 [F] — boa referência para comparação |
| Pressão | TE MS5837-30BA | Keller 4LD (mais caro, mais exato) | Custo/consumo |
| Temperatura | TE TSYS01 | NTC + ADC 24 bit; PT1000 | Digital, calibrado de fábrica |
| HR interna | Sensirion SHT40 | BME280 | Consumo, deteção precoce de fuga |
| Acelerómetro | ST LIS2DW12 | LIS3DH, ADXL362 | Despertar por movimento com µA |
| Fuga | Pistas interdigitadas + pull-up 10 MΩ | Sonda comercial | Custo ≈ 0 |
| Passa-cascos | M10 roscados com vedação O-ring (classe "penetrator" de robótica submarina) | Bucins marinhos; conectores húmidos | Custo; conectores húmidos só para cabeça de sensores trocável em campo (avaliar) |
| O-rings | NBR 70 Shore A, secção 3,53 mm, 2 por tampa | EPDM, FKM | Água doce/salgada, custo; tamanho exato em projeto de detalhe |
| Casco | Tubo Al 6061-T6 Ø100×4 anodizado duro | Acrílico (bancada/visual), POM, PVC-U Ø110 | Margem à encurvadura e fluência (docs/07) |

## Gateway (resumo — docs/09)

| Função | Escolha V0.1 |
|---|---|
| Controlador | ESP32-S3 (Espressif) — Wi-Fi local para manutenção |
| Rede celular + GNSS | Quectel BG95-M3 (LTE-M/NB-IoT/EGPRS + GNSS integrado) [D] |
| LoRa (alternativa sem rede celular) | Semtech SX1262 (módulo a escolher) [D] |
| Carga solar | Controlador MPPT para Li-ion (classe TI BQ24650) [D] |
| Modem acústico | Igual ao da garrafa (mesma PHY), transdutor a 2–5 m de profundidade |
