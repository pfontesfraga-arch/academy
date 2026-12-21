# 11 — Plano de ensaios laboratoriais e marítimos

Todos os ensaios produzem relatório com data, versão de hardware/firmware, instrumentos (com calibração) e dados brutos
no repositório (ou armazenamento referenciado). Nenhum resultado entra na documentação sem relatório.

| ID | Ensaio | Método | Critério de aceitação | Etapa |
|---|---|---|---|---|
| E-FW-01 | Testes unitários do protocolo | `make -C firmware test`, pytest | 100 % passa, com ASan/UBSan | ✅ contínuo |
| E-FW-02 | SIL dois dispositivos | `sim/poc_two_devices.py` | 0 lacunas, 0 duplicados com apagão de 6 h | ✅ |
| E-EL-01 | Consumo em repouso | Analisador de energia, 1 h | ≤ 20 µA | PoC-1 |
| E-EL-02 | Consumo por estado (aquisição, TX, RX) | Idem, 100 ciclos | Valores para recalcular docs/06 | PoC-1/2 |
| E-EL-03 | Pico de emissão a frio | Câmara a 5 °C, bateria real | VBAT > mínimo do conversor durante TX | V0.2 |
| E-EL-04 | Deriva do RTC | Comparação com GNSS PPS, 0–30 °C | < 5 ppm | PoC-1 |
| E-ME-01 | Estanquidade por vácuo | −0,7 bar, 15 min | Queda < 0,02 bar | Antes de cada imersão |
| E-ME-02 | Hidrostático do casco | Câmara de pressão, 0,75 MPa (75 m), 3 ciclos + 24 h | Sem fuga; deformação residual nula | V0.2 |
| E-ME-03 | Ciclos de abertura/fecho | 50 ciclos de montagem + E-ME-01 | Sem dano nos O-rings | V0.2 |
| E-ME-04 | Flutuabilidade e estabilidade | Tanque, cada modo | Peso aparente e GM medidos vs. docs/07 | V0.2 |
| E-SE-01 | Calibração T e P | Banho termostático; balança de pesos mortos/referência | Erro dentro da especificação | V0.2 |
| E-SE-02 | Calibração C | Padrões de condutividade | Idem | V0.3 |
| E-ACU-01 | Ruído de fundo | Hidrofone de referência, banda 15–80 kHz | Espectro registado por local | PoC-2 e cada local |
| E-ACU-02 | Tanque: PER vs. potência | 1000 tramas × 3 potências | PER < 5 % à potência nominal | PoC-2 |
| E-ACU-03 | Doca: PER vs. distância | 10/50/100/200 m | Curva PER(d), SNR(d) | PoC-3 |
| E-ACU-04 | Água doce aberta | Lago/albufeira, até 1 km | Curva PER(d) | PoC-4 |
| E-ACU-05 | Mar, Bottom, 72 h | 1–2 garrafas + GW | Entrega ≥ 99 % após retransmissões | PoC-4 |
| E-ACU-06 | Multinó | 4 garrafas, superciclo 15 min, 7 dias | 0 colisões, entrega ≥ 99 % | V0.3 |
| E-SYS-01 | Autonomia acelerada | Ciclo de 6 meses comprimido (amostragem rápida) + extrapolação com consumo medido | Autonomia ≥ 182 dias com margem 1,3 | V0.3 |
| E-SYS-02 | Campanha de 6 meses | Instalação real com manutenção a 3 meses | Dados contínuos; desgaste documentado | V1.0 |
| E-ENV-01 | Biofouling | Painéis de amostra com tratamentos (docs/02 §3), 3 meses | Classificação comparativa | V0.3 |

Segurança: ensaios com baterias de lítio primário seguem procedimento de manuseamento (sem curto, sem carga, contentor
ignífugo); trabalho no mar com plano de segurança, autorização da autoridade marítima local e avaliação de impacto acústico (R-10).
