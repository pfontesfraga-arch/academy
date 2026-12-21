# ORLA P02.1 — lista de materiais e custos estimados (protótipo, 1 unidade)

> **Todos os valores em € são estimativas de ordem de grandeza [E]** para compras de retalho/maker em 2026, sem IVA nem portes. **Nenhuma cotação foi obtida**; a regra do projeto (docs/00) proíbe apresentá-los como preços. Servem para decidir onde está o custo e o que cotar primeiro.

## Peças impressas (massa a partir do CAD)

| Peça | Volume CAD (cm³) | Massa ASA (g) | Custo material (€) |
|---|---:|---:|---:|
| corpo_segmento_inferior | 308 | 379 | 9.8–15.9 |
| corpo_segmento_superior | 279 | 343 | 8.9–14.5 |
| tampa_inferior | 259 | 319 | 8.3–13.6 |
| tampa_solar | 595 | 440 | 11.3–18.4 |
| bracadeira_BB | 124 | 91 | 2.6–4.5 |
| bracadeira_EB | 124 | 91 | 2.6–4.5 |
| aranha_inferior | 230 | 170 | 4.6–7.6 |
| asa_BB | 36 | 26 | 1.0–1.9 |
| asa_EB | 36 | 26 | 1.0–1.9 |
| conduta_BB | 43 | 32 | 1.1–2.1 |
| conduta_EB | 43 | 32 | 1.1–2.1 |
| quilha_segmento_superior | 87 | 64 | 1.9–3.4 |
| gaiola_sensores | 79 | 59 | 1.8–3.1 |
| quilha_segmento_inferior | 90 | 67 | 2.0–3.5 |
| cone_lastro_vante | 26 | 19 | 0.8–1.6 |
| cone_lastro_re | 36 | 26 | 1.0–1.9 |
| **Total impressos** | | **2185** | **59–100** |

## Componentes comprados e maquinados

| Id | Grupo | Item | Especificação | Qtd | Origem | € unit. [E] | € total [E] | Notas |
|---|---|---|---|---:|---|---:|---:|---|
| S03 | Estrutura | O-rings | NBR/EPDM para bujões Ø152 (2 por tampa) | 4 | comprado | 0.5–1.5 | 2–6 |  |
| S04 | Estrutura | Tubo de carbono | CF pultrudido Ø8/6, 1 m (longarinas 2×65 mm + espinha 2×293 mm) | 1 | comprado | 6–15 | 6–15 |  |
| S05 | Estrutura | Lastro | varão de aço S235 Ø50 × 151 mm (2,32 kg) com 2 furos cegos Ø8 | 1 | maquinado | 5–15 | 5–15 | pintura incluída em S08 |
| S06 | Estrutura | Fixações A4 | 4× M4, 4× M5 passantes, 3× M5, 4× M5 das asas, 2× M6, insertos roscados | 1 | comprado | 8–20 | 8–20 | kit |
| S07 | Estrutura | Conectores IP68 | 3–4 vias M10/M12 (2 motores, sensores, transdutor) | 4 | comprado | 5–15 | 20–60 | profundidade nominal ≥ 10 m |
| S08 | Estrutura | Consumíveis | epóxi (colagem CF, laminação das células), tinta do lastro, dessecante, silicone | 1 | comprado | 8–20 | 8–20 |  |
| S09 | Estrutura | Selagem do corpo impresso | epóxi de laminação para colar a junta dos 2 segmentos e revestir o interior do tubo e da tampa inferior | 1 | comprado | 5–15 | 5–15 | só necessário com o corpo impresso (ADR-P02-08) |
| P01 | Propulsão | Motor BLDC estanque | classe ≈ 45 W 12 V para água (outrunner selado ou microthruster comercial) | 2 | comprado | 20–70 | 40–140 | selecionar por ensaio em banco E-P02-02 |
| P02 | Propulsão | Hélice | Ø46 mm 3 pás, laranja | 2 | comprado/impresso | 2–10 | 4–20 | impressa para ensaio, comprada para operação |
| P03 | Propulsão | ESC bidirecional | 3S, controlo a baixa rotação (arranque suave ou sensores Hall) | 2 | comprado | 15–40 | 30–80 | firmware aberto tipo AM32 [D: confirmar] |
| E01 | Eletrónica | Placa principal ORLA | MCU, RTC, memória, front-end do modem ORLA-AP (herdada de V0.1) | 1 | PCB montada | 30–80 | 30–80 | lote pequeno de PCBA, docs/08 |
| E02 | Eletrónica | GNSS | multi-constelação, antena patch sob a tampa | 1 | comprado | 10–30 | 10–30 |  |
| E03 | Eletrónica | IMU + magnetómetro | giroscópio obrigatório no controlo de rumo | 1 | comprado | 5–20 | 5–20 |  |
| E04 | Eletrónica | Comunicações | LoRa (10–25 €) ou LTE-M (25–60 € + cartão) | 1 | comprado | 10–60 | 10–60 | ADR-P02-05 |
| E05 | Eletrónica | Carregador solar MPPT | classe BQ25798 (buck-boost, MPPT) | 1 | comprado | 10–30 | 10–30 |  |
| E06 | Eletrónica | Bateria 3S2P | 6× 18650 3,5 Ah, BMS 3S, suporte | 1 | comprado | 30–65 | 30–65 | transporte de Li-ion com regras próprias |
| E07 | Eletrónica | Interruptores de carga | corte total de ESC/motores na janela silenciosa | 1 | comprado | 5–15 | 5–15 |  |
| E08 | Eletrónica | Painel solar | 52 células cortadas 15,6 mm laminadas (≈ 2,5 Wp) | 1 | comprado/laminado | 15–40 | 15–40 | ou painel circular feito por medida |
| A01 | Acústica | Transdutor | banda ORLA-AP, envelope Ø36×35 | 1 | comprado/próprio | 50–300 | 50–300 | maior incerteza do orçamento |
| N01 | Sensores | Temperatura | sonda selada (termístor ou digital) | 1 | comprado | 5–15 | 5–15 |  |
| N02 | Sensores | Pressão | 30 bar, classe MS5837 | 1 | comprado | 20–60 | 20–60 |  |
| N03 | Sensores | Condutividade | célula própria de 4 elétrodos (20–60 €) ou sonda comercial (150–300 €) | 1 | comprado/próprio | 20–300 | 20–300 |  |

## Resumo por grupo

| Grupo | € [E] | % do ponto médio |
|---|---:|---:|
| Eletrónica | 115–340 | 24% |
| Sensores | 45–375 | 22% |
| Acústica | 50–300 | 18% |
| Propulsão | 74–240 | 16% |
| Estrutura | 54–151 | 11% |
| Impressos (ASA) | 59–100 | 8% |
| **Total protótipo** | **397–1506** | 100% |

Leitura: o intervalo é largo sobretudo por três itens — **transdutor acústico**, **sensor de condutividade** e **propulsores**. Sem o transdutor/modem acústico (P02 a operar só como plataforma de superfície) e com sensores de gama baixa, o protótipo fica na metade inferior do intervalo. Mão de obra, ensaios e ferramentas não estão incluídos. Próximo passo: 3 cotações para P01, P03, A01, N03 e S02 (ver docs P02.1 §12).
