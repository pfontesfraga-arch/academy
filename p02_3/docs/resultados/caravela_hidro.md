# ORLA P02.3 CARAVELA — hidrostática a partir do CAD

> Gerado por `p02_3/caravela_hidro.py`: cada peça do modelo build123d é triangulada e voxelizada; massas, CG, volume deslocado e GZ saem da geometria de fabrico. Mesmos critérios e o mesmo código de equilíbrio do P02.1 (`p02_naval.equilibrium`). Água salgada 1025 kg/m³. Pré-dimensionamento [C] com hipóteses [H] declaradas.

## 1. Ponto de projeto (herdado do P02.1)

* Linha de água de projeto z = **234 mm** (a mesma do P02.1): a imersão dos propulsores, que a fixa, não muda — os propulsores, as asas e o plano das asas estão nas mesmas cotas.
* Enchimento do bolbo resolvido pelo equilíbrio: **3.11 kg** de granalha de aço + epóxi (ρ 4900 kg/m³ [H]) → bolbo em torpedo Ø64 mm, corpo de **157 mm** + pontas 50/65 mm.

## 2. Massas (do CAD) e centros

| Peça | Massa (kg) | z CG (mm) | Origem |
|---|---:|---:|---|
| casco_inferior | 0.702 | 46 | CAD × ASA maciço |
| casco_superior | 0.403 | 237 | CAD × ASA maciço |
| carapaca | 0.329 | 312 | CAD × ASA enchimento 60% |
| crista | 0.025 | 341 | CAD × ASA maciço |
| laminados_solares | 0.070 | 325 | comprado, classe P02.1 [H] |
| olho_LED | 0.010 | 309 | comprado, classe P02.1 [H] |
| esterno | 0.121 | -5 | CAD × ASA enchimento 60% |
| asa_BB | 0.023 | 25 | CAD × ASA enchimento 60% |
| asa_EB | 0.023 | 25 | CAD × ASA enchimento 60% |
| longarina_CF_BB | 0.002 | 25 | CAD × CF 1550 kg/m³ |
| longarina_CF_EB | 0.002 | 25 | CAD × CF 1550 kg/m³ |
| conduta_BB | 0.027 | 25 | CAD × ASA enchimento 60% |
| conduta_EB | 0.027 | 25 | CAD × ASA enchimento 60% |
| propulsor_BB | 0.120 | 25 | comprado, classe P02.1 [H] |
| propulsor_EB | 0.120 | 25 | comprado, classe P02.1 [H] |
| quilha_segmento_superior | 0.056 | -53 | CAD × ASA enchimento 60% |
| gaiola_sensores | 0.047 | -154 | CAD × ASA enchimento 60% |
| quilha_segmento_inferior | 0.053 | -235 | CAD × ASA enchimento 60% |
| espinha_tubos_CF | 0.019 | -144 | CAD × CF 1550 kg/m³ |
| mastro_CF | 0.011 | 528 | CAD × CF 1550 kg/m³ |
| bandeira_laranja | 0.010 | 701 | CAD × ASA maciço |
| bandeira_branca | 0.010 | 660 | CAD × ASA maciço |
| farol_LED | 0.050 | 757 | comprado, classe P02.1 [H] |
| Bateria 3S2P 18650 + BMS + suporte | 0.340 | 45 | P02.1 / [H] |
| Eletrónica V0.1 + GNSS + LTE-M/LoRa + IMU + MPPT | 0.200 | 120 | P02.1 / [H] |
| 2× ESC bidirecional | 0.060 | 90 | P02.1 / [H] |
| Cablagem, conectores IP68, dessecante | 0.150 | 80 | P02.1 / [H] |
| Fixações inox A4 | 0.080 | 20 | P02.1 / [H] |
| Transdutor acústico (comunicação ORLA-AP), na gaiola | 0.150 | -172 | P02.1 / [H] |
| Sensores (P, T, condutividade) na gaiola | 0.150 | -120 | P02.1 / [H] |
| bolbo_lastro | 0.137 | -300 | CAD × ASA maciço |
| Enchimento do bolbo: granalha de aço + epóxi | 3.115 | -300 | CAD × 4900 kg/m³ [H] |
| **Total** | **6.64** | **-99** | |

* Deslocamento 6.64 kg (6.48 L); CG z = -99 mm; CB z = 63 mm (CG 162 mm abaixo do CB).
* **GM ≈ 169 mm** (da inclinação da curva GZ a 5°).

## 3. Estabilidade e autorrecuperação (P02.3 vs P02.1, mesmo código)

| Ângulo (°) | GZ transv. P02.3 (mm) | GZ transv. P02.1 (mm) | GZ long. P02.3 (mm) | GZ long. P02.1 (mm) |
|---:|---:|---:|---:|---:|
| 0 | +0.0 | -0.0 | +0.0 | -0.1 |
| 5 | +14.8 | +15.0 | +14.9 | +14.9 |
| 10 | +29.4 | +29.9 | +29.7 | +29.9 |
| 20 | +58.0 | +59.1 | +58.7 | +59.0 |
| 30 | +85.1 | +86.6 | +86.2 | +86.6 |
| 45 | +122.6 | +125.1 | +124.3 | +125.0 |
| 60 | +155.5 | +158.6 | +155.1 | +155.7 |
| 90 | +206.6 | +208.9 | +220.0 | +217.1 |
| 120 | +247.4 | +227.5 | +248.8 | +228.6 |
| 150 | +143.9 | +131.1 | +146.2 | +132.9 |
| 170 | +50.3 | +44.4 | +51.0 | +46.1 |
| 175 | +25.4 | +22.3 | +25.7 | +23.0 |

* GZ positivo de 5° a 175° nos dois eixos: **sim — autorrecupera de qualquer ângulo**.

## 4. Comparação com o P02.1

| Grandeza | P02.1 | P02.3 CARAVELA | Diferença |
|---|---|---|---|
| Linha de água / imersão dos propulsores | 234 mm | 234 mm | igual (critério de projeto) |
| Deslocamento | 6.02 kg | 6.64 kg | +10 % |
| Lastro | 2.63 kg (varão de aço comprado) | 3.11 kg (granalha no bolbo impresso) |  |
| GM | 172 mm | 169 mm | -2 % |
| GZ máximo | 227 mm a 120° | 247 mm a 120° |  |
| Área ao vento de través (acima da LA) | 144 cm² | 197 cm² | +37 % [C, aprox.] |
| + crista, mastro, farol e bandeira alinhada com o vento | — | 242 cm² | +68 % [C, aprox.] |
| + bandeira de través (pior caso, presa) | — | 312 cm² | +117 % [C, aprox.] |
| Peças impressas (ASA) | 16 peças, ≈ 2,19 kg (BOM P02.1) | 16 peças, 1.99 kg |  |
| Vedações (O-rings) do corpo | 4 (2 tampas) | 2 (só a carapaça) | o fundo passa a ser integral |
| Comprimento do lastro (com pontas) | ≈ 251 mm (varão 171 + cones 34/46) | 272 mm | granalha é menos densa que o aço maciço |

## 5. Estrutura da parede curva do casco

A parede é curva em todo o contorno (meia-elipse 100 × 80 mm + meio círculo Ø160 no topo, 80% no fundo e 108% à linha de água): trabalha à compressão de membrana, como o tubo do P02.1. Maior raio de curvatura R = 135 mm (flancos de proa), espessura 4 mm; tensão de anel σ = p·R/t:

| Caso | Pressão (kPa) | Tensão de anel (MPa) | SF (8 MPa) |
|---|---:|---:|---:|
| operação (base a 234 mm) | 2.4 | 0.08 | 101 |
| projeto (coluna de 1 m) | 10.1 | 0.34 | 24 |

Sem facetas planas não há flexão de placa: a tensão cai para uma fração da do hexágono do P02.2. A estanquidade continua a ser o risco principal (R-P02-11, ensaio E-P02-03), sobretudo na junta colada a meia altura.
