## 1. Arquitetura dimensional (resultado do dimensionamento)

* Corpo: tubo impresso em ASA maciço Ø160 × 4.0 mm, altura 300 mm, em 2 segmentos colados; tampa inferior impressa; tampa solar Ø176 mm.
* Eixo dos propulsores a y = ±175 mm → **distância entre eixos 350 mm**, envergadura total (exterior das condutas) **408 mm**.
* Asas NACA 0015: corda 100 → 75 mm, espessura máx. 15.0 → 11.2 mm, vão livre por asa 87 mm, longarina-conduta de carbono Ø8/6 mm.
* Quilha: 300 mm abaixo da base do corpo, corda 120 mm, espessura 16 mm; gaiola de sensores entre z = -200 e -90 mm.
* **Imersão mínima do eixo dos propulsores** = R_hélice + 1·D_hélice + 0,5·Hs·0,7 (resposta relativa [H]) + subida da ponta a 10° de balanço = 209 mm → linha de água de projeto a z = 234 mm.
* Lastro resolvido pelo equilíbrio: **2.63 kg** de aço (varão Ø50 × 171 mm).

## 2. Massas, centro de gravidade e centro de impulsão (água salgada, corpo direito)

| Componente | Massa (kg) | z CG (mm) |
|---|---:|---:|
| Tubo do corpo, ASA impresso maciço | 0.645 | 150 |
| Tampa inferior, ASA impresso maciço | 0.274 | 7 |
| Tampa solar (ASA laranja + laminado) | 0.450 | 311 |
| Anel estrutural (ASA) | 0.137 | 25 |
| Aranha inferior do anel (ASA) | 0.149 | -5 |
| Asa BB (ASA) | 0.043 | 25 |
| Conduta BB (ASA) | 0.026 | 25 |
| Propulsor BB | 0.120 | 25 |
| Asa EB (ASA) | 0.043 | 25 |
| Conduta EB (ASA) | 0.026 | 25 |
| Propulsor EB | 0.120 | 25 |
| Quilha (ASA) | 0.152 | -161 |
| Espinha da quilha: 2 tubos CF Ø8/6 | 0.020 | -155 |
| Gaiola de sensores (ASA, aberta) | 0.051 | -145 |
| Lastro: varão de aço Ø50 | 2.631 | -300 |
| Bateria 3S2P 18650 + BMS + suporte | 0.340 | 45 |
| Eletrónica V0.1 + GNSS + LTE-M/LoRa + IMU + MPPT | 0.200 | 120 |
| 2× ESC bidirecional | 0.060 | 90 |
| Cablagem, conectores IP68, dessecante | 0.150 | 80 |
| Fixações inox A4 | 0.080 | 20 |
| Transdutor acústico (comunicação ORLA-AP), na gaiola | 0.150 | -172 |
| Sensores (P, T, condutividade) na gaiola | 0.150 | -120 |
| **Total** | **6.02** | **-93** |

* Deslocamento: 6.02 kg (5.87 L). CG z = -93 mm; **CB z = 74 mm**; CG 167 mm abaixo do CB.
* BM = I/∇ = 5.5 mm (plano de água pequeno: a estabilidade vem do lastro baixo, como numa boia spar).
* **GM transversal = GM longitudinal ≈ 172 mm** (plano de água circular; asas e quilha não cortam a superfície).
* Bordo livre 66 mm + tampa 22 mm; reserva de flutuabilidade 31% do deslocamento (volume estanque total 7.70 L).
* Em água doce (ρ 1000) a linha de água sobe 8 mm → imersão dos propulsores maior (lado seguro).

## 3. Estabilidade transversal e longitudinal, autorrecuperação

| Ângulo (°) | GZ transversal (mm) | GZ longitudinal (mm) | Momento de endireitamento T (N·m) |
|---:|---:|---:|---:|
| 0 | -0.0 | -0.1 | -0.00 |
| 5 | +15.0 | +14.9 | +0.89 |
| 10 | +29.9 | +29.9 | +1.77 |
| 20 | +59.1 | +59.0 | +3.49 |
| 30 | +86.6 | +86.6 | +5.11 |
| 45 | +125.1 | +125.0 | +7.38 |
| 60 | +158.6 | +155.7 | +9.36 |
| 90 | +208.9 | +217.1 | +12.33 |
| 120 | +227.5 | +228.6 | +13.43 |
| 150 | +131.1 | +132.9 | +7.74 |
| 170 | +44.4 | +46.1 | +2.62 |
| 175 | +22.3 | +23.0 | +1.32 |

* GZ positivo de 0° a 175° — transversal: **sim**; longitudinal: **sim** → a plataforma **autorrecupera de qualquer ângulo** (a posição invertida é equilíbrio instável).
* Lastro mínimo só por estabilidade seria muito menor: o lastro de 2.63 kg é ditado pelo **calado** necessário à imersão dos propulsores; a sua posição na ponta da quilha transforma esse peso obrigatório em estabilidade.
* Período natural de balanço ≈ 1.2 s (I_xx = 0.282 kg·m², +30 % inércia adicionada [H]); de arfagem vertical ≈ 1.19 s (massa adicionada das asas ≈ 1.28 kg). Ondulação curta em águas protegidas tem T ≈ 1–2 s: ambos os períodos estão nessa gama (**risco de ressonância**); as asas e o anel funcionam como placas de amortecimento de arfagem e a quilha amortece o balanço — confirmar a resposta em tanque de ondas (E-P02-05).
* Vento de 8 m/s: força 0.54 N, adornamento estático ≈ 0.9°.
* Trânsito a 0.5 m/s: impulso 6.40 N aplicado a z = 25 mm, centro de resistência a z ≈ -14 mm → caimento ≈ -1.4° (proa para baixo).

## 4. Resistência ao avanço e à deriva

| Componente | Avanço a 0,5 m/s (N) | Deriva lateral a 0,2 m/s (N) |
|---|---:|---:|
| Corpo cilíndrico submerso (escoamento cruzado, Cd 1,0) | 4.806 | 0.769 |
| Anel estrutural (Cd 1,0) | 0.102 | 0.016 |
| Asas (atrito + forma, de topo) | 0.035 | — |
| Condutas + cubos (hélices paradas) | 0.231 | — |
| Quilha (de topo: atrito + espessura) | 0.247 | — |
| Gaiola de sensores (solidez 35 %, Cd 1,2) | 0.414 | — |
| Bolbo de lastro (fuselado, Cd 0,2) | 0.050 | — |
| Sensores e transdutor (Cd 1,0) | 0.512 | — |
| Asas (escoamento ao longo da envergadura: atrito) | — | 0.007 |
| Condutas (de lado, Cd 1,0) | — | 0.143 |
| Quilha (de través, placa Cd 1,2) | — | 0.561 |
| Gaiola de sensores (de lado, solidez 35 %) | — | 0.114 |
| Bolbo de lastro (de lado, Cd 1,0) | — | 0.103 |
| **Total** | **6.40** | **1.71** |

* C_D·A: avanço 497 cm², lateral 833 cm² (a quilha dá 1.7× mais resistência lateral → estabilidade de rumo e menor abatimento).
* **Deriva provocada pelo vento** (equilíbrio arrasto aerodinâmico = arrasto hidrodinâmico; corrente nula):

| Vento (m/s) | Deriva de proa ao vento (cm/s) | Deriva de través (cm/s) | Coeficiente de abatimento |
|---:|---:|---:|---:|
| 2 | 3.6 | 2.8 | 1.40%–1.82% |
| 4 | 7.3 | 5.6 | 1.40%–1.82% |
| 6 | 10.9 | 8.4 | 1.40%–1.82% |
| 8 | 14.5 | 11.2 | 1.40%–1.82% |

Em águas paradas a deriva é dominada pelo vento (≈ 1,4–1,8 % da velocidade do vento, conforme a orientação); em rios e lagoas com corrente, a plataforma deriva com a corrente de superfície.

## 5. Propulsão, binário diferencial e envergadura

* Velocidade máxima (2 × 45 W, limite 8 N/propulsor): **0.79 m/s**.
* Navegar a 0.2 m/s: resistência 1.03 N, potência elétrica 3.0 W, energia 4.17 Wh/km.
* Navegar a 0.3 m/s: resistência 2.31 N, potência elétrica 3.9 W, energia 3.58 Wh/km.
* Navegar a 0.5 m/s: resistência 6.40 N, potência elétrica 17.8 W, energia 9.88 Wh/km.
* **Binário de rotação por impulso diferencial**: τ = (T_vante + T_ré)·y = (8 + 5.2) N × 0.175 m = **2.31 N·m** (marcha-atrás a 65 % [H]).
* Binário por diferencial de impulso: ΔT 0.1 N → 0.02 N·m, ΔT 0.5 N → 0.09 N·m, ΔT 1 N → 0.17 N·m, ΔT 2 N → 0.35 N·m, ΔT 4 N → 0.70 N·m.
* Inércia de guinada I_zz ≈ 0.026 kg·m² (+50 % de inércia adicionada [H]); amortecimento de guinada muito baixo (corpo quase axissimétrico, quilha curta). Limite teórico de rotação com binário máximo ≈ 569°/s (limitado pela perda de impulso das hélices em avanço) — **a autoridade de guinada é largamente excedentária**.
* Consequência para o controlo: atingir 30°/s em 1 s exige apenas ΔT ≈ 0.13 N (1.6% do impulso máximo). O controlador limita a taxa de guinada a 30°/s e precisa de **resolução fina de impulso a baixa rotação** — ponto fraco dos ESC sem sensores (arranque e rotação mínima): usar ESC com controlo a baixa rotação (ou sensores de Hall) e corrigir rumo preferencialmente com diferencial sobre um avanço comum.

### Estudo da envergadura (folga propulsor–anel em múltiplos do OD da conduta)

| Folga (×OD) | y eixo (mm) | Envergadura total (mm) | Binário máx. (N·m) | Rotação (°/s) | M raiz manuseamento (N·m) | Arrasto asas a 0,5 m/s (N) | Subida da ponta a 10° (mm) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.25 | 132 | 321 | 1.74 | 1149 | 3.9 | 0.017 | 28 |
| 0.5 | 146 | 350 | 1.93 | 1115 | 5.1 | 0.023 | 30 |
| 1.0 | 175 | 408 | 2.31 | 1029 | 7.7 | 0.035 | 35 |
| 1.5 | 204 | 466 | 2.69 | 938 | 10.3 | 0.046 | 40 |
| 2.0 | 233 | 524 | 3.08 | 853 | 12.8 | 0.058 | 45 |
| 3.0 | 291 | 640 | 3.84 | 711 | 18.0 | 0.081 | 56 |

Critério adotado: folga ≥ 1,0 × OD (escoamento de entrada/saída da conduta não obstruído pelo corpo e afastamento da esteira do corpo). Abaixo de 0,5 × OD a interferência é provável; acima de 1,5 × OD o binário cresce pouco face ao momento na raiz, à imersão necessária e ao volume de transporte. **Envergadura ideal: folga 1,0 × OD.**

## 6. Esforços estruturais na raiz das asas

Secção da raiz: NACA 0015, corda 100 mm, furo Ø8 para a longarina. I (flexão vertical) = 13035 mm⁴; I (flexão horizontal) = 550488 mm⁴. Braço = 87 mm.

| Caso | Momento (N·m) | σ só ASA impresso (MPa) | σ ASA com longarina CF (MPa) | σ no tubo CF (MPa) |
|---|---:|---:|---:|---:|
| C1 Impulso máximo (horizontal) | 0.70 | 0.1 | 0.1 | 0 |
| C2 Peso do propulsor na água + arfagem (vertical) | 0.16 | 0.1 | 0.1 | 1 |
| C3 Manuseamento: plataforma levantada por uma ponta, ×1,5 (vertical) | 7.70 | 4.4 | 3.0 | 72 |
| C4 Choque lateral na conduta 50 N (horizontal) | 4.35 | 0.5 | 0.4 | 0 |

Tensão admissível de projeto para ASA/PETG impresso na água: 40 MPa (tração no plano das camadas [D]) × 0,6 (água, UV, fluência) / SF 3 ≈ **8 MPa**. Pior caso sem reforço: 4.4 MPa → cumpre. A longarina de carbono absorve 32% da flexão vertical; mantém-se como **reforço recomendado** (choques, fluência, rigidez) e conduta de cabos. Imprimir as asas deitadas (camadas no plano corda-envergadura) e com ≥ 4 perímetros.
* Flecha da ponta no caso C3: 0.7 mm.
* Espessura da ponta 11.3 mm para longarina Ø8 → parede mínima 1.6 mm (por isso a corda da ponta foi fixada em 75 mm).

### 6c. Ligação amovível asa ↔ braçadeira (caso C3)

A lingueta sozinha (23 × 6 mm) teria σ = 56 MPa no caso C3 → **não serve como ligação estrutural**. Solução adotada: a longarina CF Ø8/6 sai da raiz e encaixa 22 mm na sapata da braçadeira (sapata de 16 mm em perfil NACA); a lingueta só impede a rotação em torno da longarina e recebe os 2 parafusos M5 verticais.

| Grandeza (caso C3) | Valor | Limite |
|---|---:|---|
| Fração do momento na longarina | 94% | — |
| σ na longarina CF | 210 MPa | > 600 MPa flexão [D] → SF > 2.9 |
| σ na lingueta | 3.5 MPa | 8 MPa |
| Pressão de contacto da longarina no encaixe (pico, distribuição triangular) | 5.6 MPa | 8 MPa (ASA, água, SF 3) |
| Corte nos 2 M5 (retenção axial e torção) | < 32 N | M5 A4-70 ≫ 1 kN |

A ligação é também o **fusível mecânico**: numa pancada acima do projeto cede a asa impressa (peça barata) e não o corpo estanque. Regra de manuseamento: levantar pela pega da tampa ou pelo corpo, nunca pelas condutas.

### 6b. Quilha: raiz na aranha (flexão lateral, eixo fraco)

Secção da quilha NACA 0013 corda 120 mm: I = 19277 mm⁴ (impresso) + 2 tubos CF Ø8/6 (I = 137 mm⁴ cada). Os tubos levam 39% da flexão. Peso submerso do lastro 22.4 N; braço 300 mm.

| Caso | Momento (N·m) | σ só impresso (MPa) | σ impresso c/ espinha (MPa) | σ nos tubos CF (MPa) | Flecha (mm) |
|---|---:|---:|---:|---:|---:|
| K1 Deitada a 90° na água, ×2 dinâmico | 13.46 | 5.6 | 3.4 | 77 | 12.3 |
| K2 Manuseamento: deitada fora de água, ×1,5 | 11.61 | 4.8 | 2.9 | 66 | 10.6 |
| K3 Encalhe/choque lateral 50 N no bolbo | 15.00 | 6.2 | 3.8 | 86 | 13.7 |
| K4 Arrasto lateral a 0,5 m/s (deriva rápida) | 0.32 | 0.1 | 0.1 | 2 | 0.3 |

Uma quilha maciça impressa numa só peça ficaria abaixo de 8 MPa, mas (a) 300 mm não cabem na maioria das mesas de impressão (≤ 256 mm), (b) impressa na vertical a flexão atua entre camadas (≈ metade da resistência) e (c) a flecha seria 1.6× maior. **Decisão: espinha de 2 tubos CF Ø8/6** (resistência à flexão > 600 MPa [D]) que leva toda a carga nas juntas; a carenagem é feita em segmentos enfiados nos tubos (impressão deitada, sem suportes) e fica a ≤ 3.8 MPa nas zonas contínuas. Os tubos entram 20 mm em furos cegos do lastro, colados com epóxi; lastro pintado/epoxi para isolar o contacto carbono–aço em água salgada (corrosão galvânica).

### 6d. Corpo e tampa inferior impressos (ADR-P02-08)

| Verificação | Valor | Limite / margem |
|---|---:|---|
| Pressão exterior, operação (base a 234 mm) | 2.4 kPa | encurvadura 43 kPa → SF 18 |
| Tensão circunferencial, operação (base a 234 mm) | 0.05 MPa | 8 MPa |
| Pressão exterior, projeto (coluna 1,0 m) | 10.1 kPa | encurvadura 43 kPa → SF 4 |
| Tensão circunferencial, projeto (coluna 1,0 m) | 0.20 MPa | 8 MPa |
| Flexão do corpo acima da braçadeira (0,5 m/s) | 0.005 MPa entre camadas | 4 MPa (½ entre camadas) |
| Junta colada (levantar 6.0 kg pela tampa, ×2) | 16 kPa de corte | epóxi em ASA ≥ 2 MPa [H] |

Os esforços no corpo são muito baixos: a carga das asas e da quilha passa pelas braçadeiras e pela aranha, não pelo tubo. O que decide o corpo impresso é a **estanquidade**, não a resistência: parede maciça de 4 mm (8 perímetros de 0,5 mm, sem enchimento), camada 0,2 mm, fluxo ligeiramente acima do nominal, interior revestido a epóxi; zonas dos O-rings lixadas (as linhas de camada ficam paralelas ao O-ring e não abrem caminho axial); face dos passa-cascos impressa contra a mesa. Validar com vácuo + 24 h em água (E-P02-03). Com ASA (1070 kg/m³) em vez de PVC-U (1400) o corpo fica mais leve e o lastro sobe para manter a imersão dos propulsores (ver §2). **Só para a plataforma de superfície P02**: a garrafa V0.1 a 50 m não pode usar um corpo impresso.

## 7. Energia e autonomia

* Painel integrado na tampa Ø176 mm: 243 cm² × 10% → **2.5 Wp** [E]. Bateria 3S2P: 76 Wh nominais, 54 Wh utilizáveis.
* Consumo base (sem propulsão): 0.2 W → 4.8 Wh/dia; autonomia só com bateria 11 dias. Alcance só com bateria: 15 km a 0,3 m/s, 6 km a 0,5 m/s.

| Mês | Energia solar (Wh/dia) | Excedente para propulsão (Wh/dia) | Deriva média sustentável só com sol (cm/s) | Trânsito possível (km/dia, 0,3 m/s) |
|---|---:|---:|---:|---:|
| dezembro | 3.8 | -1.0 | 0.0 | 0.0 |
| março | 8.2 | +3.4 | 1.3 | 0.9 |
| junho | 14.2 | +9.4 | 3.5 | 2.6 |
| média anual | 8.9 | +4.1 | 1.5 | 1.2 |

* **Velocidade económica** (mínimo de energia por km, com o mínimo de potência de rotação dos ESC): 0.27 m/s → 3.09 Wh/km.

### Estudo do diâmetro da tampa solar

| Tampa Ø (mm) | Wp [E] | Dezembro (Wh/dia) | Excedente dez. (Wh/dia) | Excedente médio anual (Wh/dia) | Deriva a 6 m/s de vento (cm/s) | Δ massa tampa (kg) |
|---:|---:|---:|---:|---:|---:|---:|
| 176 | 2.5 | 3.8 | -1.0 | +4.1 | 10.9 | +0.00 |
| 220 | 4.0 | 5.9 | +1.1 | +9.1 | 11.3 | +0.17 |
| 260 | 5.5 | 8.3 | +3.5 | +14.7 | 11.6 | +0.35 |

Decisão provisória P02.1 (ADR-P02-03): protótipo com tampa Ø176 (compacta, menor área ao vento), adequado a ensaios e missões de dias; consumo base de inverno a reduzir para ≤ 0,12 W. A simulação de manutenção de posição (p02_station_keeping.py) dá 18–37 Wh/dia com vento de 3–8 m/s: operação contínua só com sol exigiria ≈ 5–10 Wp (tampa Ø250–360 com 52 % de cobertura de células) — **diâmetro definitivo decidido depois de medir o consumo real em água**.

**Manutenção de posição por deriva + correção** (geocerca: sai do raio exterior → volta ao centro à velocidade v_r que minimiza P(v)/v, com v_r ≥ 1,5·v_deriva → desliga). Fração de tempo com motores = v_deriva / v_r; potência média = P(v_r)·v_deriva/v_r.

| Deriva média (cm/s) | v_r (m/s) | Motores ligados | Potência média propulsão (W) | Energia/dia (Wh) | Dias só com bateria (sem sol) | Manter posição contínuo (W) |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.27 | 4% | 0.11 | 3 | 7.3 | 3.00 |
| 2 | 0.27 | 7% | 0.22 | 5 | 5.4 | 3.00 |
| 5 | 0.27 | 19% | 0.56 | 13 | 3.0 | 3.00 |
| 10 | 0.27 | 37% | 1.11 | 27 | 1.7 | 3.00 |
| 20 | 0.31 | 65% | 2.75 | 66 | 0.8 | 3.00 |
| 30 | 0.46 | 65% | 9.04 | 217 | 0.2 | 3.86 |

Leitura: (1) só com o sol, a plataforma sustenta derivas médias de ≈ 1 cm/s em março e ≈ 3–4 cm/s em junho (albufeiras e lagoas abrigadas com vento muito fraco); acima disso gasta a bateria e precisa de períodos de deriva livre ou de recolha; (2) com correntes persistentes ≥ 10 cm/s a autonomia cai para ≈ 1 dia — operar fundeada ou aceitar a deriva; (3) devido à potência mínima de rotação dos ESC, **derivar e corrigir é mais económico do que manter posição contínua** até ≈ 20–30 cm/s, e garante as janelas silenciosas de medição. Em dezembro o balanço é negativo mesmo sem propulsão: operação de inverno só com consumo base reduzido (≤ 0,12 W) ou tampa ≥ Ø220.

## 8. Impacto da propulsão nas medições ambientais

* Velocidade do jato: 0.39 m/s em correção típica, 3.1 m/s a impulso máximo; decai abaixo de 5 cm/s a ≈ 17.5 m a ré (jato redondo turbulento, u ≈ 6,2·D·u₀/x).
* Distância eixo do propulsor → centro da gaiola de sensores: 244 mm, **fora do cone do jato** (semiabertura ≈ 12°) em marcha a vante e a ré; a entrada da conduta aspira de ≈ 1 D à volta da conduta.
* Aquecimento da água pelo motor: ΔT ≈ 3.58 mK a 10 W dissipados — desprezável.
* Riscos reais: (a) mistura e ressuspensão de sedimento em fundos < 1,5 m; (b) ruído elétrico do ESC (PWM 16–48 kHz e harmónicos) na banda acústica 50–75 kHz e nas medições de condutividade; (c) bolhas/ventilação com ondulação.
* Mitigação no firmware: **janela silenciosa** — motores e ESC com alimentação cortada → espera de assentamento (60 s [H], a validar) → medições e janela acústica ORLA-AP → reativação. Inibição da propulsão se a profundidade local < 1,5 m (quando houver batimetria/sonda) e PWM do ESC fora da banda acústica.
