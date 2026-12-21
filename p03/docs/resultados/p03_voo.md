# ORLA P03 — Voo e Amaragem: resultados do dimensionamento

> Gerado por `p03/p03_voo.py` a partir de `p03/p03_params.py`. Modelos de pré-dimensionamento [H]; nenhum valor foi medido. Massas por classe de componente [E], sem referências escolhidas.

## 1. Configuração e massa

* Quadricóptero em X, hélices de 18" (Ø457 mm); eixos dos motores a r = 355 mm (entre motores opostos 711 mm); **envergadura com hélices 1168 mm**; braços dobram para transporte.
* Corpo: garrafa Ø160 × 260 mm (interfaces das tampas do P02.1); 4 flutuadores Ø100 × 260 mm sob os motores, que são também os pés em terra.

| Item | kg | z (mm) |
|---|---:|---:|
| Corpo impresso Ø160 (parede 2,5 mm) | 0.350 | 130 |
| Tampa solar (P02.1, ≈ 2,5 Wp) | 0.300 | 270 |
| Tampa inferior com poço do guincho | 0.170 | 8 |
| 4 braços CF Ø16/14 × 0.28 m + dobradiças | 0.223 | 200 |
| 4 motores de voo (classe 18") | 0.600 | 230 |
| 4 hélices de voo | 0.140 | 260 |
| 4 ESC de voo | 0.140 | 200 |
| 4 flutuadores-pés + escoras | 0.520 | -20 |
| Controlador de voo + GNSS + telemetria | 0.100 | 180 |
| Eletrónica ORLA (V0.1) + modem acústico + LoRa/LTE-M + MPPT | 0.150 | 120 |
| 2 propulsores aquáticos P02.1 em túnel (motor + hélice + ESC) | 0.300 | -50 |
| Guincho + 25 m de linha Dyneema Ø1 | 0.250 | 50 |
| Sonda: T/P/C + transdutor acústico + lastro da sonda | 0.400 | 20 |
| Bateria 6S3P 21700 alta potência (259 Wh) | 1.449 | 60 |
| Cablagem, conectores, fixações (8 % do resto) | 0.407 | 120 |
| **Massa máxima à descolagem (MTOM)** | **5.50** | CG 99 |

## 2. Voo: pairar, subir, cruzeiro

* Pairar: **601 W** (109 W/kg), 13.5 N por motor; impulso máximo exigido por motor (T/P ≥ 2) **27.0 N ≈ 2.75 kgf**.
* Bateria 6S3P 21700 alta potência: 259 Wh nominais, **220 Wh utilizáveis**, 1.45 kg. Corrente a pairar 28 A, com T/P 2 ≈ 79 A; a bateria dá 90 A contínuos → **cumpre**.
* Autonomia a pairar até à reserva: 17.6 min.

| Velocidade do ar (m/s) | Potência (W) | Wh/km sem vento |
|---:|---:|---:|
| 0 | 601 | — |
| 4 | 561 | 39.0 |
| 8 | 486 | 16.9 |
| 10 | 470 | 13.1 |
| 12 | 479 | 11.1 |
| 14 | 512 | 10.2 |
| 16 | 571 | 9.9 |
| 20 | 770 | 10.7 |

* **Velocidade de máximo alcance ≈ 15.0 m/s → 10.0 Wh/km**; descolar e subir a 40 m: 4.7 Wh; descer, avaliar e amarar: 7.4 Wh.
* Vento de 4 m/s: de frente voar a 15.0 m/s → 13.6 Wh/km; de cauda a 14.8 m/s → 7.9 Wh/km.
* Vento de 8 m/s: de frente voar a 15.0 m/s → 21.4 Wh/km; de cauda a 14.0 m/s → 6.5 Wh/km.
* Ida e volta sem vento e sem tempo na água, com reserva: **raio 7.1 km**. Com hipóteses pessimistas (FM 0,55, motor+ESC 0,75, arrasto ×1,5: pairar 757 W): **raio 4.4 km**. O valor real só se sabe medindo o consumo em voo (E-P03-03).

## 3. Estudo hélice × bateria (raio de missão sem vento, 1 dia na água com vento de 3 m/s, março)

| Hélice | Bateria | MTOM (kg) | Pairar (W) | Corrente máx. (A) / bateria (A) | Envergadura (mm) | Raio (km) |
|---|---|---:|---:|---|---:|---:|
| 13" | 6S1P | 4.03 | 522 | 68 / 30 ✗ | 860 | 0.0 |
| 13" | 6S2P | 4.55 | 626 | 82 / 60 ✗ | 860 | 0.0 |
| 13" | 6S3P | 5.07 | 737 | 96 / 90 ✗ | 860 | 0.0 |
| 13" | 6S4P | 5.59 | 853 | 112 / 120  | 860 | 6.6 |
| 15" | 6S1P | 4.20 | 481 | 63 / 30 ✗ | 974 | 0.0 |
| 15" | 6S2P | 4.72 | 573 | 75 / 60 ✗ | 974 | 0.0 |
| 15" | 6S3P | 5.24 | 671 | 88 / 90  | 974 | 6.2 |
| 15" | 6S4P | 5.76 | 773 | 101 / 120  | 974 | 7.6 |
| 18" | 6S1P | 4.46 | 438 | 57 / 30 ✗ | 1168 | 0.0 |
| 18" | 6S2P | 4.98 | 517 | 68 / 60 ✗ | 1168 | 0.0 |
| 18" | 6S3P | 5.50 | 601 | 79 / 90  | 1168 | 7.1 |
| 18" | 6S4P | 6.02 | 688 | 90 / 120  | 1168 | 8.9 |
| 20" | 6S1P | 4.71 | 428 | 56 / 30 ✗ | 1298 | 0.0 |
| 20" | 6S2P | 5.23 | 501 | 66 / 60 ✗ | 1298 | 0.0 |
| 20" | 6S3P | 5.75 | 578 | 76 / 90  | 1298 | 7.5 |
| 20" | 6S4P | 6.27 | 658 | 86 / 120  | 1298 | 9.4 |

Leitura: com células de alta potência são precisas **pelo menos 3 em paralelo** só para dar a corrente de manobra (✗ = a bateria não dá a corrente). Hélices maiores baixam a potência de pairar mas alargam a envergadura; a 4.ª fila de células dá ≈ +25 % de raio por +0,5 kg e passa a MTOM de 6 kg. Ponto de projeto: **18" com 6S3P** (raio e envergadura dobrável equilibrados).

## 4. Flutuação e estabilidade na água (sonda recolhida)

* Linha de água z = **13 mm** acima da base do corpo (flutuadores imersos 163 mm de 260 mm); bordo livre do corpo 247 mm.
* KB -65 mm, KG 99 mm, **GM ≈ 216 mm** (estabilidade de forma: flutuadores a ±251 mm).
* Vento de 8 m/s: força 2.35 N, adornamento ≈ 2.4°; o flutuador de barlavento sai da água a ≈ 33° e o de sotavento submerge a ≈ 21° → margem até ao limite linear 19°.
* Hélices de voo a ≈ 257 mm da água (0.56 D): spray na descolagem; eletrónica e motores têm de tolerar água.
* Propulsores aquáticos em túnel nos 2 flutuadores de vante, eixo a z = -110 mm → imersão 123 mm; pela regra do P02.1 (R + D + 0,35·Hs) aguentam ondas até **Hs ≈ 0.15 m** sem ventilar.
* **Não se autoendireita**: invertida, a estabilidade de forma dos flutuadores também a segura. A defesa é não virar (GM alto, limites de vento e onda para amarar) e regressar antes do mau tempo — ver riscos.

## 5. Manter a posição na água (geocerca 10/25 m)

| Vento (m/s) | Força (N) | Deriva (cm/s) | Contínuo (Wh/dia) | Deriva+correção (Wh/dia) | Salto a voar (Wh/dia) | Fundeada pela sonda |
|---:|---:|---:|---:|---:|---:|---|
| 2 | 0.15 | 8 | 72 | 16 | 1983 | segura (0 Wh) |
| 3 | 0.33 | 12 | 72 | 23 | 2974 | segura (0 Wh) |
| 4 | 0.59 | 16 | 72 | 29 | 3966 | segura (0 Wh) |
| 6 | 1.32 | 24 | 72 | 41 | 5949 | não segura |
| 8 | 2.35 | 32 | 74 | 69 | 7932 | não segura |

Sonda no fundo segura até 1.16 N [H: sonda 0,40 kg, μ 0,5]. Um salto a voar custa 4.3 Wh. A área ao vento é ≈ 4× a do P02.1 (braços, motores, hélices) e a deriva é rápida: a operação de vários dias é para **vento fraco** ou **fundeada pela sonda** (albufeiras e lagoas com fundo ao alcance dos 25 m de linha).

## 6. Missão de referência

Ponto a **2 km**, vento de 5 m/s ao longo da rota, **2 dias** na água com vento de 3 m/s, março; bateria 220 Wh utilizáveis.

| Fase | Wh |
|---|---:|
| descolar e subir | 4.7 |
| ida 2.0 km (vento de frente 5 m/s) | 29.9 |
| descer, avaliar e amarar | 7.4 |
| 2 dia(s) na água (fundeada (sonda no fundo), sol de março) | 0.0 |
| descolar da água e subir | 4.7 |
| regresso 2.0 km (vento de cauda) | 14.9 |
| descer e pousar na base | 7.4 |
| Reserva intocável (20% + 60 s a pairar) | 54.1 |
| **Margem** | **+97.3** |

### Raio máximo de missão (km), vento de 5 m/s no voo, março

| Dias na água | Fundeada pela sonda (vento ≤ 4 m/s) | Águas fundas, vento 2 m/s | Águas fundas, vento 4 m/s | Águas fundas, vento 6 m/s |
|---:|---:|---:|---:|---:|
| 0 | 6.3 | 6.3 | 6.3 | 6.3 |
| 1 | 6.3 | 5.7 | 5.1 | 4.6 |
| 2 | 6.3 | 5.1 | 4.0 | 2.9 |
| 3 | 6.3 | 4.5 | 2.8 | 1.1 |
| 5 | 6.3 | 3.2 | 0.4 | 0.0 |
| 7 | 6.3 | 2.0 | 0.0 | 0.0 |

Fundeada pela sonda, o custo diário é só o consumo base (6 Wh/dia) contra 4–14 Wh/dia de sol (dezembro–junho): a estadia é limitada pelo tempo (vento e ondas para descolar), não pela energia. Em águas fundas, manter a posição gasta a reserva de regresso em poucos dias: a missão é planeada ao contrário — o raio e a reserva fixam quantos dias pode ficar, e o regresso automático dispara antes de tocar na reserva.

## 7. Estrutura dos braços (tubo CF Ø16/14, encastrado no corpo)

Braço livre 275 mm; E = 70 GPa [D], tensão admissível 300 MPa [H].

| Caso | Força (N) | Momento na raiz (N·m) | Tensão (MPa) | SF | Flecha na ponta (mm) |
|---|---:|---:|---:|---:|---:|
| impulso máximo (T/P 2) | 27.0 | 7.4 | 45 | 6.7 | 2.0 |
| pouso duro 3 g em 2 pés | 80.9 | 22.3 | 134 | 2.2 | 6.0 |

O tubo não decide; decide a **dobradiça impressa**, que tem de passar 22 N·m no pouso duro com o trinco fechado (ensaio E-P03-02b antes de voar). Se não passar: dobradiça em alumínio maquinado ou braço fixo.
