# ORLA P02.3 CARAVELA — hidrostática a partir do CAD

> Gerado por `p02_3/caravela_hidro.py`: cada peça do modelo build123d é triangulada e voxelizada; massas, CG, volume deslocado e GZ saem da geometria de fabrico. Mesmos critérios e o mesmo código de equilíbrio do P02.1 (`p02_naval.equilibrium`). Água salgada 1025 kg/m³. Pré-dimensionamento [C] com hipóteses [H] declaradas.

## 1. Ponto de projeto (herdado do P02.1)

* Linha de água de projeto z = **234 mm** (a mesma do P02.1): a imersão dos propulsores, que a fixa, não muda — os propulsores, as asas e o plano das asas estão nas mesmas cotas.
* Enchimento do bolbo resolvido pelo equilíbrio: **3.31 kg** de granalha de aço + epóxi (ρ 4900 kg/m³ [H]) → bolbo em torpedo Ø64 mm, corpo de **171 mm** + pontas 50/65 mm.

## 2. Massas (do CAD) e centros

| Peça | Massa (kg) | z CG (mm) | Origem |
|---|---:|---:|---|
| casco_inferior | 0.728 | 47 | CAD × ASA maciço |
| casco_superior | 0.412 | 235 | CAD × ASA maciço |
| balao_proa | 0.379 | 256 | CAD × ASA pele 1.6 mm + giroide 10% [H] |
| balao_popa | 0.422 | 260 | CAD × ASA pele 1.6 mm + giroide 10% [H] |
| carapaca | 0.328 | 312 | CAD × ASA enchimento 60% |
| crista | 0.049 | 351 | CAD × ASA maciço |
| crista_proa | 0.006 | 306 | CAD × ASA maciço |
| crista_popa | 0.034 | 337 | CAD × ASA maciço |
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
| bolbo_lastro | 0.144 | -300 | CAD × ASA maciço |
| Enchimento do bolbo: granalha de aço + epóxi | 3.307 | -300 | CAD × 4900 kg/m³ [H] |
| **Total** | **7.74** | **-63** | |

* Deslocamento 7.74 kg (7.55 L); CG z = -63 mm; CB z = 82 mm (CG 145 mm abaixo do CB).
* **GM ≈ 173 mm** (da inclinação da curva GZ a 5°).

## 3. Estabilidade e autorrecuperação (P02.3 vs P02.1, mesmo código)

| Ângulo (°) | GZ transv. P02.3 (mm) | GZ transv. P02.1 (mm) | GZ long. P02.3 (mm) | GZ long. P02.1 (mm) |
|---:|---:|---:|---:|---:|
| 0 | +0.0 | -0.0 | +0.1 | -0.1 |
| 5 | +15.0 | +15.0 | +20.6 | +14.9 |
| 10 | +30.0 | +29.9 | +39.9 | +29.9 |
| 20 | +58.7 | +59.1 | +70.7 | +59.0 |
| 30 | +84.7 | +86.6 | +97.5 | +86.6 |
| 45 | +119.9 | +125.1 | +132.1 | +125.0 |
| 60 | +151.2 | +158.6 | +158.4 | +155.7 |
| 90 | +217.3 | +208.9 | +214.8 | +217.1 |
| 120 | +253.8 | +227.5 | +239.4 | +228.6 |
| 150 | +155.4 | +131.1 | +152.8 | +132.9 |
| 170 | +55.0 | +44.4 | +62.6 | +46.1 |
| 175 | +27.6 | +22.3 | +36.3 | +23.0 |

* GZ positivo de 5° a 175° nos dois eixos: **sim — autorrecupera de qualquer ângulo**.

## 4. Comparação com o P02.1

| Grandeza | P02.1 | P02.3 CARAVELA | Diferença |
|---|---|---|---|
| Linha de água / imersão dos propulsores | 234 mm | 234 mm | igual (critério de projeto) |
| Deslocamento | 6.02 kg | 7.74 kg | +29 % |
| Lastro | 2.63 kg (varão de aço comprado) | 3.31 kg (granalha no bolbo impresso) |  |
| GM | 172 mm | 173 mm | +0 % |
| GZ máximo | 227 mm a 120° | 254 mm a 120° |  |
| Área ao vento de través (acima da LA, balão + tampa + crista) | 144 cm² | 425 cm² | +196 % [C, aprox.] |
| + mastro, farol e bandeira alinhada com o vento | — | 468 cm² | +226 % [C, aprox.] |
| + bandeira de través (pior caso, presa) | — | 538 cm² | +275 % [C, aprox.] |
| Peças impressas (ASA) | 16 peças, ≈ 2,19 kg (BOM P02.1) | 20 peças, 2.90 kg |  |
| Vedações (O-rings) do corpo | 4 (2 tampas) | 2 (só a carapaça) | o fundo passa a ser integral |
| Comprimento do lastro (com pontas) | ≈ 251 mm (varão 171 + cones 34/46) | 286 mm | granalha é menos densa que o aço maciço |

## 5. Estrutura da parede curva do casco

A parede é curva em todo o contorno (meia-elipse 100 × 80 mm + meio círculo Ø160 no topo, 80% no fundo e 108% à linha de água): trabalha à compressão de membrana, como o tubo do P02.1. Maior raio de curvatura R = 135 mm (flancos de proa), espessura 4 mm; tensão de anel σ = p·R/t:

| Caso | Pressão (kPa) | Tensão de anel (MPa) | SF (8 MPa) |
|---|---:|---:|---:|
| operação (base a 234 mm) | 2.4 | 0.08 | 101 |
| projeto (coluna de 1 m) | 10.1 | 0.34 | 24 |

Sem facetas planas não há flexão de placa: a tensão cai para uma fração da do hexágono do P02.2. A estanquidade continua a ser o risco principal (R-P02-11, ensaio E-P02-03), sobretudo na junta colada a meia altura.

## 6. Vento e sombra da crista (rev. B)

* Força do vento de través a 8 m/s (½·ρ_ar·A·U², C_D = 1 como no P02.1): P02.1 0.56 N → P02.3 1.84 N (×3.3) [C, aprox.]. O balão e a crista são uma vela, como na Physalia: a energia de manutenção de posição sobe e tem de ser medida (E-P02.3-08); a simulação do P02.1 (p02_station_keeping.py) não foi repetida para esta forma.
* Sombra da crista nos laminados, sol de través a 30° de elevação: rev. A 19% → rev. B 23% da área solar [C, geométrico, sem difusa].
* Sombra da crista nos laminados, sol de través a 45° de elevação: rev. A 10% → rev. B 12% da área solar [C, geométrico, sem difusa].
