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

## Estrutura do repositório

```
docs/            documentação de engenharia (+ resultados/ gerados pelas ferramentas)
firmware/        biblioteca ORLA-AP (C99), lógica do nó, testes no host
gateway/         implementação Python do protocolo (lado gateway) + testes
sim/             simulações: MAC, camada física FH-BFSK, PoC software-in-the-loop
tools/           calculadoras: energia, mecânica, balanço de ligação acústica
cad/             modelo CAD paramétrico (CadQuery), desenho cotado, saídas STEP/STL/SVG
hardware/        lista de materiais (CSV)
```

## Reproduzir

```bash
make -C firmware test node                 # testes C (ASan/UBSan) + nó para PC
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
