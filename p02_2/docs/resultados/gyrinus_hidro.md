# ORLA P02.2 GYRINUS — hidrostática a partir do CAD

> Gerado por `p02_2/gyrinus_hidro.py`: cada peça do modelo build123d é triangulada e voxelizada; massas, CG, volume deslocado e GZ saem da geometria de fabrico. Mesmos critérios e o mesmo código de equilíbrio do P02.1 (`p02_naval.equilibrium`). Água salgada 1025 kg/m³. Pré-dimensionamento [C] com hipóteses [H] declaradas.

## 1. Ponto de projeto (herdado do P02.1)

* Linha de água de projeto z = **234 mm** (a mesma do P02.1): a imersão dos propulsores, que a fixa, não muda — os propulsores, as asas e o plano das asas estão nas mesmas cotas.
* Enchimento do bolbo resolvido pelo equilíbrio: **3.29 kg** de granalha de aço + epóxi (ρ 4900 kg/m³ [H]) → bolbo hexagonal de 60 mm entre faces, corpo de **217 mm** + pontas 45/60 mm.

## 2. Massas (do CAD) e centros

| Peça | Massa (kg) | z CG (mm) | Origem |
|---|---:|---:|---|
| casco_inferior | 0.709 | 45 | CAD × ASA maciço |
| casco_superior | 0.366 | 236 | CAD × ASA maciço |
| carapaca | 0.325 | 311 | CAD × ASA enchimento 60% |
| friso_sutura | 0.002 | 323 | CAD × ASA maciço |
| laminados_solares | 0.070 | 323 | comprado, classe P02.1 [H] |
| olho_LED | 0.010 | 309 | comprado, classe P02.1 [H] |
| esterno | 0.148 | -5 | CAD × ASA enchimento 60% |
| asa_BB | 0.023 | 25 | CAD × ASA enchimento 60% |
| asa_EB | 0.023 | 25 | CAD × ASA enchimento 60% |
| longarina_CF_BB | 0.002 | 25 | CAD × CF 1550 kg/m³ |
| longarina_CF_EB | 0.002 | 25 | CAD × CF 1550 kg/m³ |
| conduta_BB | 0.038 | 25 | CAD × ASA enchimento 60% |
| conduta_EB | 0.038 | 25 | CAD × ASA enchimento 60% |
| propulsor_BB | 0.120 | 25 | comprado, classe P02.1 [H] |
| propulsor_EB | 0.120 | 25 | comprado, classe P02.1 [H] |
| quilha_segmento_superior | 0.056 | -53 | CAD × ASA enchimento 60% |
| gaiola_sensores | 0.048 | -154 | CAD × ASA enchimento 60% |
| quilha_segmento_inferior | 0.054 | -236 | CAD × ASA enchimento 60% |
| espinha_tubos_CF | 0.019 | -145 | CAD × CF 1550 kg/m³ |
| Bateria 3S2P 18650 + BMS + suporte | 0.340 | 45 | P02.1 / [H] |
| Eletrónica V0.1 + GNSS + LTE-M/LoRa + IMU + MPPT | 0.200 | 120 | P02.1 / [H] |
| 2× ESC bidirecional | 0.060 | 90 | P02.1 / [H] |
| Cablagem, conectores IP68, dessecante | 0.150 | 80 | P02.1 / [H] |
| Fixações inox A4 | 0.080 | 20 | P02.1 / [H] |
| Transdutor acústico (comunicação ORLA-AP), na gaiola | 0.150 | -172 | P02.1 / [H] |
| Sensores (P, T, condutividade) na gaiola | 0.150 | -120 | P02.1 / [H] |
| bolbo_lastro | 0.149 | -301 | CAD × ASA maciço |
| Enchimento do bolbo: granalha de aço + epóxi | 3.291 | -301 | CAD × 4900 kg/m³ [H] |
| **Total** | **6.74** | **-118** | |

* Deslocamento 6.74 kg (6.58 L); CG z = -118 mm; CB z = 53 mm (CG 171 mm abaixo do CB).
* **GM ≈ 177 mm** (da inclinação da curva GZ a 5°).

## 3. Estabilidade e autorrecuperação (P02.2 vs P02.1, mesmo código)

| Ângulo (°) | GZ transv. P02.2 (mm) | GZ transv. P02.1 (mm) | GZ long. P02.2 (mm) | GZ long. P02.1 (mm) |
|---:|---:|---:|---:|---:|
| 0 | +0.1 | -0.0 | +0.6 | -0.1 |
| 5 | +15.5 | +15.0 | +16.0 | +14.9 |
| 10 | +30.7 | +29.9 | +31.3 | +29.9 |
| 20 | +60.6 | +59.1 | +61.1 | +59.0 |
| 30 | +88.8 | +86.6 | +89.3 | +86.6 |
| 45 | +128.1 | +125.1 | +128.5 | +125.0 |
| 60 | +162.5 | +158.6 | +160.6 | +155.7 |
| 90 | +212.4 | +208.9 | +230.9 | +217.1 |
| 120 | +250.0 | +227.5 | +250.4 | +228.6 |
| 150 | +143.3 | +131.1 | +144.8 | +132.9 |
| 170 | +48.7 | +44.4 | +49.7 | +46.1 |
| 175 | +24.2 | +22.3 | +24.4 | +23.0 |

* GZ positivo de 5° a 175° nos dois eixos: **sim — autorrecupera de qualquer ângulo**.

## 4. Comparação com o P02.1

| Grandeza | P02.1 | P02.2 GYRINUS | Diferença |
|---|---|---|---|
| Linha de água / imersão dos propulsores | 234 mm | 234 mm | igual (critério de projeto) |
| Deslocamento | 6.02 kg | 6.74 kg | +12 % |
| Lastro | 2.63 kg (varão de aço comprado) | 3.29 kg (granalha no bolbo impresso) |  |
| GM | 172 mm | 177 mm | +3 % |
| GZ máximo | 227 mm a 120° | 250 mm a 120° |  |
| Área ao vento de través (acima da LA) | 144 cm² | 173 cm² | +21 % [C, aprox.] |
| Peças impressas (ASA) | 16 peças, ≈ 2,19 kg (BOM P02.1) | 14 peças, 1.98 kg |  |
| Vedações (O-rings) do corpo | 4 (2 tampas) | 2 (só a carapaça) | o fundo passa a ser integral |
| Comprimento do lastro (com pontas) | ≈ 251 mm (varão 171 + cones 34/46) | 322 mm | granalha é menos densa que o aço maciço |

## 5. Estrutura das facetas planas do casco

Faceta = placa longa encastrada nas arestas, vão 88 mm, espessura 4 mm, E 1.2 GPa (molhado) [H]:

| Caso | Pressão (kPa) | Tensão na aresta (MPa) | SF (8 MPa) | Flecha (mm) |
|---|---:|---:|---:|---:|
| operação (base a 234 mm) | 2.4 | 0.57 | 14.1 | 0.05 |
| projeto (coluna de 1 m) | 10.1 | 2.42 | 3.3 | 0.21 |

As facetas trabalham à flexão (o tubo redondo trabalhava à compressão de membrana), mas à profundidade da plataforma de superfície as tensões continuam baixas e as arestas chanfradas funcionam como nervuras. Não serve para a garrafa V0.1 de 50 m. A estanquidade continua a ser o risco principal (R-P02-11, ensaio E-P02-03).
