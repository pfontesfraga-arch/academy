# 07 — Projeto mecânico V0.1

Fonte única de cotas: `cad/orla_params.py`. Modelo: `cad/orla_v01.py` (CadQuery/OpenCascade — formato STEP abre
diretamente no FreeCAD para TechDraw). Desenho cotado: `cad/drawing_v01.py`. Cálculos: `tools/mechanics.py`
(saída em `docs/resultados/calculos_mecanicos.md`).

## 1. Ficheiros produzidos (`cad/out/`)

| Tipo | Ficheiros |
|---|---|
| Conjuntos STEP | `ORLA_V0_1_nucleo.step` (montagem com cores), `ORLA_Bottom_conjunto.step`, `ORLA_Column_conjunto.step`, `ORLA_Drift_conjunto.step`, `vista_corte_nucleo.step` |
| Peças maquinadas STEP | `tubo_casco`, `tampa_inferior`, `tampa_superior`, `base_lastro_bottom` |
| Peças impressas STEP + STL | `gargalo_acustico`, `cabeca_sensores`, `berco_baterias`, `abracadeira_column`, `colar_drift`, `gargalo_gnss_drift` |
| Vistas | `vista_isometrica_nucleo.svg`, `vista_explodida.svg`, `vista_Bottom.svg`, `vista_Column.svg`, `vista_Drift.svg` |
| Desenho cotado | `desenho_cotado_v01.svg` / `.pdf` (corte longitudinal A-A) |

Envelope verificado no modelo: Ø100,0 × 350,0 mm.

## 2. Arquitetura mecânica

Gargalo 55 mm + flange 10 + tubo 240 + flange 10 + cabeça 35 = **350 mm**.

* **Casco de pressão:** tubo Al 6061-T6 Ø100 × 4 mm, 240 mm. Volume interior livre ≈ 1,33 L.
* **Tampas:** flange Ø100 × 10 mm + bujão Ø91,8 × 24 mm com **2 O-rings radiais** (vedação redundante, insensível
  a binário de aperto); 4 parafusos radiais M4 de retenção a 4 mm da extremidade do tubo, **fora** da zona vedada;
  aligeiramento interior. A mesma peça base serve as duas tampas (furação diferente).
* **Passa-cascos:** M10 (1 central + 1 de válvula na tampa superior; 4 a Ø50 na inferior).
* **Interface de módulos exteriores:** 6× M4 a Ø88 nas duas flanges — gargalos, cabeça e acessórios são intercambiáveis.
* **Impressão 3D só para peças não estruturais à pressão** (gargalo, guardas, berço, abraçadeiras, colar-protótipo),
  em ASA (UV) ou PETG. O casco e as tampas são maquinados.

## 3. Resistência à pressão

Pressão de serviço a 50 m: **0,503 MPa** (salgada) [C]. Pressão de ensaio: 1,5× ≈ 0,75 MPa (75 m).

| Casco | P crítica de encurvadura (tubo longo, conservadora) | SF encurvadura | Tensão circunf. | SF cedência | Veredicto |
|---|---|---|---|---|---|
| **Al 6061-T6 Ø100×4** | 11,2 MPa | **22** | 6,3 MPa | 44 | ✅ escolhido |
| Al 6061-T6 Ø100×3 | 4,6 MPa | 9 | 8,4 MPa | 33 | ✅ alternativa mais leve |
| Acrílico Ø100×5 | 1,0 MPa | 2,0 | 5,0 MPa | 14 | ⚠️ marginal com fluência (6 meses) |
| Acrílico Ø100×6 | 1,8 MPa | 3,6 | 4,2 MPa | 17 | ⚠️ só para bancada/ensaios curtos |
| PVC-U Ø110 SDR17 (6,6) | 1,8 MPa | 3,6 | 4,2 MPa | 12 | ⚠️ fluência; diâmetro foge ao objetivo |
| PVC-U Ø110 SDR26 (4,2) | 0,44 MPa | 0,9 | — | — | ❌ |
| POM-C Ø100×6 | 1,7 MPa | 3,3 | 4,2 MPa | 15 | ⚠️ fluência + absorção de água |

Tampas planas Al (tensão admissível = cedência/3): espessura mínima 3,8 mm (apoiada) / 2,9 mm (encastrada) [C];
as cotas adotadas são ditadas pelas ranhuras e roscas, não pela pressão.

Notas: a fórmula de tubo longo ignora o reforço das tampas (a de Windenburg-Trilling dá 2–3× mais); a ovalização do
tubo reduz a pressão crítica — exigir tolerância de circularidade ao fornecedor; acrílico/PVC/POM requerem SF sobre o
módulo de fluência a longo prazo.

## 4. Estanquidade

* 2 O-rings radiais NBR 70 por tampa; secção 3,53 mm; ranhura 2,8 × 4,8 mm no modelo. **O tamanho normalizado
  (AS568/ISO 3601) e a compressão (alvo 15–25 %) e enchimento da ranhura (< 85 %) são fechados no projeto de detalhe**
  com a tabela do fabricante; o modelo reserva o envelope.
* Válvula de vácuo na tampa superior: teste de estanquidade a −0,7 bar durante 15 min antes de cada imersão (docs/11).
* Dessecante + sensor de HR interno (alarme antecipado) + 2 sondas de fuga.
* Superfícies de vedação: Ra ≤ 0,8 µm no bujão, anodização dura com selagem; lubrificação com massa de silicone.

## 5. Corrosão (água salgada)

Al 6061 anodizado duro + ânodo de sacrifício (zinco ou liga de alumínio) ligado ao casco; parafusos inox A4 com
isolamento (anilhas de nylon/pasta) para evitar par galvânico; evitar cobre (rede anti-fouling) em contacto
elétrico com o alumínio. Alternativa sem corrosão para água doce: POM com espessura ≥ 8 mm (a calcular).

## 6. Massa, flutuabilidade, centro de gravidade e estabilidade [E]

| | Valor |
|---|---|
| Massa total estimada | 2,61 kg (CG a 121 mm da base do tubo) |
| Volume exterior deslocado | 2,13 L |
| Peso aparente na água salgada / doce | +0,42 kg / +0,47 kg (afunda ligeiramente) |

| Modo | Requisito | Resultado [C/E] |
|---|---|---|
| Bottom | Peso aparente ≥ 5 kg (corrente 0,5 m/s, margem ×5 sobre o arrasto) | Lastro 5,3 kg de aço ou 8,0 kg de betão |
| Column | Garrafa ligeiramente negativa na linha | +0,42 kg; boia subsuperficial dimensionada para o conjunto |
| Drift | Reserva de flutuabilidade 0,5 kg, cúpula fora de água | Colar com 1,1 L de espuma (ρ 200 kg/m³ [H]), anel Ø200 × ~47 mm |
| Drift — estabilidade | GM > 0 | GM ≈ +39 mm (estável); baterias em baixo ajudam |

A estimativa de massa é dominada pelas tampas de alumínio (0,46 kg cada): substituí-las por POM reduz ~0,4 kg e
torna a garrafa positiva — útil no Drift, a avaliar com cálculo de fluência das tampas.

## 7. Próximos passos mecânicos (V0.2)

1. Fechar O-rings normalizados e tolerâncias (ajuste bujão/tubo).
2. Desenhos de fabrico das peças maquinadas (TechDraw no FreeCAD a partir dos STEP), com tolerâncias e acabamentos.
3. Análise por elementos finitos das tampas com furos dos passa-cascos.
4. Protótipo em acrílico Ø100×6 para ensaios de montagem e vácuo (bancada, não para 50 m).
5. Ensaio hidrostático do casco Al a 0,75 MPa (docs/11).
