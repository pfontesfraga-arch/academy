# ORLA — plataforma autónoma e modular de monitorização aquática

Instrumento oceanográfico em formato de garrafa (Ø100 × 350 mm), reutilizável, reparável e modular, com
comunicação acústica submarina para uma gateway própria à superfície. Três configurações a partir do
mesmo núcleo: **ORLA Bottom** (fundo), **ORLA Column** (coluna de água) e **ORLA Drift** (deriva).

> **Estado: V0.1, arquitetura e prova de conceito em software.** Ainda não foi construído nem ensaiado
> nenhum hardware. Todos os números marcados [H] ou [E] são hipóteses ou estimativas a validar
> (ver [metodologia](docs/00-metodologia.md)).

## O que existe nesta versão

| Área | Entregável | Estado V0.1 |
|---|---|---|
| Arquitetura | [docs/01](docs/01-arquitetura-sistema-v0.1.md) | ✅ Primeira versão |
| Sensores | [docs/02](docs/02-sensores.md) | ✅ Essenciais vs. opcionais, consumo, calibração, biofouling |
| Componentes / BOM | [docs/03](docs/03-componentes-bom-v0.1.md), [hardware/bom_v0.1.csv](hardware/bom_v0.1.csv) | ✅ Seleção inicial, **preços por cotar** |
| Protocolo acústico | [docs/04](docs/04-protocolo-orla-ap-v0.1.md) | ✅ ORLA-AP v0.1 especificado e implementado (C + Python) |
| Prova de conceito acústica | [docs/05](docs/05-poc-acustica.md) | ✅ PoC-0 em software (SIL); 🔜 PoC-1 tanque |
| Orçamento energético | [docs/06](docs/06-orcamento-energetico.md), `tools/energy_budget.py` | ✅ Calculado (5/15/30/60 min) |
| Projeto mecânico | [docs/07](docs/07-projeto-mecanico-v0.1.md), `cad/` | ✅ CAD paramétrico, STEP/STL, corte cotado, cálculos |
| Eletrónica | [docs/08](docs/08-eletronica-v0.1.md) | 🟡 Arquitetura e árvore de alimentação; esquemas KiCad em V0.2 |
| Gateway | [docs/09](docs/09-gateway.md) | 🟡 Arquitetura |
| Software e dashboard | [docs/10](docs/10-software-dashboard.md) | 🟡 Arquitetura, MQTT, modelo de dados |
| Ensaios | [docs/11](docs/11-plano-ensaios.md) | ✅ Plano laboratorial e marítimo |
| Riscos | [docs/12](docs/12-riscos.md) | ✅ Matriz inicial |
| Licenças / PI | [docs/13](docs/13-licencas-pi.md) | ✅ Análise (parcial: fontes por confirmar) |
| Custos / industrialização | [docs/14](docs/14-custos-industrializacao.md) | 🟡 Estrutura de custos; sem preços inventados |
| Roadmap | [docs/15](docs/15-roadmap.md) | ✅ |
| Decisões | [docs/decisoes/](docs/decisoes/) | ✅ ADR-001 … ADR-009 |

## ORLA P02.1 — Twin Wing Propulsion (plataforma de superfície solar)

![ORLA P02.1](p02/out/render_p02_1_linha_agua.png)

Evolução da plataforma de superfície P02: corpo Ø160 com tampa solar, **duas asas submersas com microthrusters nas
pontas** (direção por impulso diferencial, sem leme) e **quilha com gaiola aberta de sensores e lastro**. Documento:
[p02/docs/P02.1-twin-wing-propulsion.md](p02/docs/P02.1-twin-wing-propulsion.md) · alterações: [CHANGELOG.md](CHANGELOG.md).
Pitch interativo (modelo 3D, simulador de energia, configurador de custo): [p02/pitch](p02/pitch/README.md).

| Entregável | Onde |
|---|---|
| Cálculos navais (estabilidade, GZ, arrasto, binário, estrutura, energia) | `p02/p02_naval.py` → [resultados](p02/docs/resultados/p02_1_naval.md) |
| Controlador de navegação C + testes | `firmware/lib/orla_nav`, `firmware/tests/test_nav.c` |
| Simulação de manutenção de posição (24 h) | `p02/p02_station_keeping.py` → [resultados](p02/docs/resultados/p02_1_station_keeping.md) |
| CAD paramétrico, STEP/STL, desenho cotado, vista explodida, renders | `p02/cad/`, `p02/out/` |
| Lista de materiais com custos estimados [E] | [p02/docs/resultados/p02_1_bom.md](p02/docs/resultados/p02_1_bom.md) |
| Decisões | [p02/docs/adr/](p02/docs/adr/) |

Regenerar tudo: `bash p02/run_all.sh` (acrescentar `--render` para os renders; requer node + playwright).

## ORLA P02.3 CARAVELA — redesenho de produto (plataforma de superfície, sem voo)

![ORLA P02.3 CARAVELA](p02_3/out/prancha_design_caravela.png)

Evolução do GYRINUS com inspiração mista na **caravela portuguesa**: o organismo *Physalia*, que flutua num balão
com crista, e o navio de vela latina. **Rev. B** ([ADR-P02-14](p02/docs/adr/ADR-P02-14-caravela-balao.md)):
* **Forma**: um balão branco comprido assente na água, proa afilada e popa romba, com uma crista laranja de ponta a
  ponta até ao mastro e bandeira em vela latina. Por baixo, o casco estanque com nervuras (*Rhizostoma*).
* **Cores**: branco e laranja (Sinal, Grafite e Physalia como alternativas).
* **Fabrico**: 20 peças impressas; propulsores e hélices comprados.
* **Hidrostática** a partir do CAD: 7,74 kg, GM 173 mm, autorrecuperação de qualquer ângulo. Custo: área ao vento ×3
  do P02.1, por medir em ensaio.

Documento: [p02_3/docs/P02.3-caravela-design.md](p02_3/docs/P02.3-caravela-design.md).

| Entregável | Onde |
|---|---|
| CAD como código (build123d, B-splines): STEP, glTF, STL, placas 3MF | `p02_3/cad/caravela.py`, `p02_3/out/` |
| Hidrostática e GZ a partir do CAD, comparação com o P02.1 | `p02_3/caravela_hidro.py` → [resultados](p02_3/docs/resultados/caravela_hidro.md) |
| Pacote de impressão (STL + 3MF + STEP + LEIA-ME) | `p02_3/out/ORLA_P02_3_CARAVELA_impressao_3D.zip` |
| Renders PBR e prancha de design | `p02_3/out/render_caravela_*.png` |
| Pitch interativo (página de lançamento, modelo 3D, librés) | [p02_3/pitch/](p02_3/pitch/README.md) |
| Decisão | [ADR-P02-13](p02/docs/adr/ADR-P02-13-caravela.md) |

Regenerar: `bash p02_3/run_all.sh --render`.

## ORLA P02.2 GYRINUS — redesenho de produto (plataforma de superfície, sem voo)

![ORLA P02.2 GYRINUS](p02_2/out/prancha_design_gyrinus.png)

A P02.1 redesenhada como produto: linguagem **futurista e minimalista** inspirada no **besouro-girador**
(Gyrinus), casco hexagonal facetado, carapaça com 2 élitros solares e sutura; **libré civil de sinalização amarelo e
preto**, mastro com **bandeira laranja e branca** e **farol LED** (grafite e nevoeiro como alternativas); **17 peças, todas
impressas** (incluindo o lastro, um bolbo cheio de granalha), propulsores e hélices comprados. A função do P02.1 não
muda (mesma linha de água e propulsores) e a hidrostática é calculada **a partir do próprio CAD** (build123d).
Documento: [p02_2/docs/P02.2-gyrinus-design.md](p02_2/docs/P02.2-gyrinus-design.md).

| Entregável | Onde |
|---|---|
| CAD como código (build123d): STEP, glTF, STL, placas 3MF | `p02_2/cad/gyrinus.py`, `p02_2/out/` |
| Hidrostática e GZ a partir do CAD, comparação com o P02.1 | `p02_2/gyrinus_hidro.py` → [resultados](p02_2/docs/resultados/gyrinus_hidro.md) |
| Pacote de impressão (STL + 3MF + STEP + LEIA-ME) | `p02_2/out/ORLA_P02_2_GYRINUS_impressao_3D.zip` |
| Renders PBR (three.js) e prancha de design | `p02_2/render/`, `p02_2/out/render_gyrinus_*.png` |
| Pitch interativo (modelo 3D, biomimética, GZ, peças, ensaios) | [p02_2/pitch/](p02_2/pitch/README.md) |
| Decisões | ADR-P02-09/10/11/12 em [p02/docs/adr/](p02/docs/adr/) |

Regenerar: `bash p02_2/run_all.sh [--render]`.

## ORLA P03 — Voo e Amaragem (estudo de conceito, arquivado)

![ORLA P03 amarada](p03/out/render_p03_amarada.png)

A ORLA passa a **voar**: quadricóptero anfíbio de ≈ 5,5 kg que descola de terra, voa até ao ponto, amara sobre 4
flutuadores-pés, fica na água a recolher (fundeada pela própria sonda ou a manter a posição com os propulsores do
P02.1) e volta a voar para a base quando chamada. Documento: [p03/docs/P03-voo-amaragem.md](p03/docs/P03-voo-amaragem.md).

| Entregável | Onde |
|---|---|
| Dimensionamento (massa, voo, bateria, flutuação, posição, missão, braços) | `p03/p03_voo.py` → [resultados](p03/docs/resultados/p03_voo.md) |
| Modelo 3D de conceito (STEP/GLB) e renders | `p03/cad/orla_p03.py`, `p03/out/` |
| Decisões | [p03/docs/adr/](p03/docs/adr/) |

Regenerar: `bash p03/run_all.sh [--render]`.

## Estrutura do repositório

```
docs/            documentação de engenharia (+ resultados/ gerados pelas ferramentas)
firmware/        biblioteca ORLA-AP (C99), lógica do nó, testes no host
gateway/         implementação Python do protocolo (lado gateway) + testes
sim/             simulações: MAC, camada física FH-BFSK, PoC software-in-the-loop
tools/           calculadoras: energia, mecânica, balanço de ligação acústica
cad/             modelo CAD paramétrico (CadQuery), desenho cotado, saídas STEP/STL/SVG
hardware/        lista de materiais (CSV)
p02/             ORLA P02.1: parâmetros, cálculos navais, simulação, CAD, BOM, docs e ADR
p02_2/           ORLA P02.2 GYRINUS: redesenho de produto da P02.1 (build123d, hidrostática do CAD, 3MF, renders)
p02_3/           ORLA P02.3 CARAVELA: balão da caravela-portuguesa + vela de caravela, branco e laranja
p03/             ORLA P03: voo e amaragem — dimensionamento, modelo de conceito, docs e ADR
```

## Reproduzir

```bash
make -C firmware test node navlib          # testes C (ASan/UBSan, protocolo + navegação) + nó para PC
pip install pytest numpy matplotlib cadquery
python3 -m pytest gateway -q               # testes Python, incluindo vetores cruzados C<->Python
python3 sim/poc_two_devices.py             # PoC: garrafa (firmware C) <-> gateway, canal emulado
python3 sim/fhbfsk_modem.py                # simulação da camada física acústica
python3 tools/energy_budget.py --md        # orçamento energético
python3 tools/mechanics.py --md            # pressão, encurvadura, flutuabilidade, estabilidade
python3 tools/acoustic_link.py --md        # balanço de ligação acústica
cd cad && python orla_v01.py && python drawing_v01.py   # CAD -> cad/out/
```

## Licenças propostas (ver ADR-009)

Hardware CERN-OHL-W-2.0 · software Apache-2.0 · documentação CC BY 4.0. **Proposta a confirmar pelo
titular do projeto** antes de qualquer publicação ou comercialização.
