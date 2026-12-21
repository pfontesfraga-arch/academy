# ORLA P03 — Voo e Amaragem

Evolução da ORLA P02.1: a plataforma **descola de terra, voa até ao ponto, amara, fica na água a recolher dados
(mantém a posição com os propulsores aquáticos ou fundeada pela própria sonda) e, quando lhe pedem, volta a voar
para a base.**

> **Estado: estudo de conceito.** Nada foi construído nem ensaiado e não foram escolhidos motores, hélices, células
> nem controlador de voo: as massas e os rendimentos são **por classe de componente** [E]/[H]. Etiquetas como em
> [docs/00](../../docs/00-metodologia.md): [F] facto verificado, [D] valor típico ou regra por confirmar, [H] hipótese,
> [E] estimativa, [C] cálculo. Todos os números vêm de [resultados/p03_voo.md](resultados/p03_voo.md), regenerado por
> `bash p03/run_all.sh` a partir de [p03/p03_params.py](../p03_params.py), que herda de `p02/p02_params.py`.

| Amarada (linha de água de projeto) | Em voo |
|---|---|
| ![ORLA P03 amarada](../out/render_p03_amarada.png) | ![ORLA P03 em voo](../out/render_p03_voo.png) |

## 0. Resposta curta

| Pergunta | Resposta [C] | Condição |
|---|---|---|
| É possível? | **Sim, como quadricóptero anfíbio de ≈ 5,5 kg** | com hélices de 18" e bateria 6S3P de células de alta potência |
| Quanto gasta a voar? | pairar ≈ **600 W**; cruzeiro 15 m/s ≈ **10 Wh/km** | modelos de momento + Glauert, rendimentos [H] |
| Até onde vai? | raio **7,1 km** (pessimista **4,4 km**) só pela energia | **na prática, o limite é a lei: em categoria aberta, só à vista (VLOS)** — §8 |
| Quanto tempo fica na água? | **fundeada pela sonda: limitada pelo tempo, não pela energia**; em águas fundas: dias, conforme o vento | §5, §6 |
| Aguenta o quê? | voo com vento ≤ 8 m/s [H]; amarar e descolar com Hs ≤ 0,15–0,20 m | §4 |
| O que pode correr mal? | **não se autoendireita**; água nos motores de voo; consumo real pior do que o modelo | §10 |

O sol da tampa (≈ 2,5 Wp, 4–14 Wh/dia) **não recarrega a bateria de voo** (220 Wh) em tempo útil: só paga o consumo
base na água. Cada missão é uma ida e volta com uma carga de bateria.

## 1. Missão (ConOps)

1. **Base em terra** (margem, cais, carrinha): verificação pré-voo, bateria cheia, sonda recolhida e trancada.
   O piloto remoto confirma vento, ondas no ponto (previsão + câmara/telemetria) e o espaço aéreo.
2. **Descolagem** vertical dos 4 flutuadores, que são também os pés; subida a 40 m [H] (máx. 120 m na categoria
   aberta [D]).
3. **Trânsito** à velocidade de máximo alcance corrigida pelo vento (≈ 15 m/s) até ao ponto.
4. **Avaliação e amaragem**: pairar 20 s sobre o ponto, confirmar a ondulação e a ausência de obstáculos/pessoas,
   descer a 1,5 m/s e amarar. Motores de voo parados e travados, hélices alinhadas fora da água (257 mm acima).
5. **Operação na água**:
   * **Fundeada**: em fundos ≤ 25 m, o guincho desce a sonda até ao fundo, que serve de âncora (segura até 1,16 N,
     o que chega para vento ≤ 4 m/s [H]). Custo: só o consumo base.
   * **Manter a posição**: com os 2 propulsores aquáticos do P02.1 (em túnel nos flutuadores de vante), por
     deriva e correção dentro de uma geocerca de 10/25 m (o controlador `orla_nav` do P02.1).
   * **Recolha**: perfis da coluna de água com a sonda no guincho (T/P/C); **mula de dados acústica** para garrafas
     ORLA V0.1 no fundo (modem ORLA-AP); envio por LoRa/LTE-M.
6. **Chamada de regresso** (qualquer destas):
   * pedido do operador (LoRa a partir da base, ou LTE-M/rede móvel onde houver cobertura [H]);
   * **automática**: energia a chegar ao mínimo para voltar com reserva (calculado a bordo a cada minuto com o vento
     medido), vento ou ondulação a aproximar-se dos limites, fim da janela da missão, saída da geocerca.
   * Na categoria aberta, o voo de regresso só começa com o piloto remoto presente e capaz de intervir (§8): o
     "regresso automático" é, na verdade, um **pedido** ao piloto, com o veículo preparado (sonda recolhida, linha
     verificada, motores desbloqueados).
7. **Descolagem da água**: guincho recolhido e trancado (sem linha na água), arranque simultâneo a T/P ≥ 2 para
   sair limpo da superfície; subida, regresso, pouso na base.

## 2. Arquitetura

| Bloco | Solução P03 | Origem |
|---|---|---|
| Configuração | **quadricóptero em X anfíbio, com flutuadores-pés** (quad-trimarã) | [ADR-P03-01](adr/ADR-P03-01-configuracao.md) |
| Corpo | garrafa Ø160 × 260 mm impressa (mesmas interfaces de tampa do P02.1) | P02.1 / ADR-P02-08 |
| Rotores | 4 × hélices de 18" (Ø457), eixos a r = 355 mm; envergadura 1 168 mm com hélices; braços CF Ø16/14 dobráveis | §3 |
| Bateria | **uma só**: 6S3P 21700 de alta potência, 259 Wh (220 Wh utilizáveis), 1,45 kg, serve o voo e a água | [ADR-P03-02](adr/ADR-P03-02-bateria-unica.md) |
| Flutuação | 4 flutuadores Ø100 × 260 mm sob os motores (estabilidade de forma), o corpo quase não molha | §4 |
| Propulsão na água | 2 propulsores P02.1 em túnel nos flutuadores de vante; direção por impulso diferencial | P02.1 |
| Sonda / âncora | sonda T/P/C + transdutor acústico (0,40 kg) num guincho com 25 m de linha Dyneema Ø1 | [ADR-P03-03](adr/ADR-P03-03-sonda-ancora.md) |
| Eletrónica | controlador de voo + GNSS + telemetria; eletrónica ORLA V0.1 + modem acústico + LoRa/LTE-M + MPPT | V0.1 / P02.1 |
| Energia na água | tampa solar P02.1 (≈ 2,5 Wp) para o consumo base | P02.1 |
| Identidade | corpo branco, tampa laranja, braçadeira e flutuadores navy, hélices laranja, faixa laranja na sonda | P02.1 |

Modelo de conceito (não é para fabrico): `p03/cad/orla_p03.py` → `p03/out/ORLA_P03_conceito.step` / `.glb`,
caixa envolvente 947 × 947 × 432 mm sem hélices (1 168 mm com elas).

## 3. Massa e voo [C, p03_voo §1–§3]

* **MTOM 5,50 kg**. A bateria pesa 26 %; o que a P02.1 já levava (corpo, tampas, eletrónica, propulsores, sonda)
  pesa ≈ 1,7 kg.
* Pairar **601 W** (109 W/kg); 13,5 N por motor; impulso máximo por motor com T/P = 2: **27 N (2,75 kgf)**.
* Corrente: 28 A a pairar, 79 A a T/P 2, contra 90 A contínuos da bateria [D: 30 A por célula, a confirmar] → cumpre
  com pouca folga (R-P03-04).
* Autonomia a pairar até à reserva: 17,6 min. Cruzeiro ótimo ≈ 15 m/s → 10 Wh/km sem vento; com 8 m/s de frente,
  21 Wh/km.
* Estudo hélice × bateria: com células de alta potência, são precisas **pelo menos 3 em paralelo** só pela corrente.
  13" exige 6S4P; 18" e 20" com 6S3P dão 7,1–7,5 km. Ficou 18" por equilíbrio entre raio, envergadura e corrente.
  6S4P dá ≈ +25 % de raio por +0,5 kg (opção para P03.1).
* **Pessimista** (FM 0,55, motor+ESC 0,75, arrasto ×1,5): pairar 757 W, raio 4,4 km. Até haver a medição E-P03-03,
  **planeia-se com o pessimista**.

Estrutura dos braços [C, §7]: o tubo CF tem SF 6,7 ao impulso máximo e 2,2 num pouso duro de 3 g em 2 pés (22 N·m na
raiz). **Quem decide é a dobradiça impressa**, que tem de ser ensaiada a esse momento (E-P03-02b).

## 4. Na água [C, p03_voo §4]

* Linha de água a 13 mm da base do corpo; os flutuadores levam o peso (163 de 260 mm imersos). Bordo livre 247 mm.
* **GM ≈ 216 mm** por estabilidade de forma (flutuadores a ±251 mm). Com 8 m/s de vento: 2,4° de adornamento; o
  limite linear (um flutuador a submergir) está a 21° → margem de 19°.
* Hélices de voo a 257 mm da água (0,56 D): na descolagem e amaragem há spray. **Motores, ESC e conectores têm de
  tolerar água** (R-P03-02).
* Propulsores aquáticos a 123 mm de imersão → sem ventilar até **Hs ≈ 0,15 m**; limite de amaragem/descolagem
  0,20 m [H]. É uma plataforma de **águas abrigadas** (albufeiras, lagoas, estuários e portos em dias calmos).
* **Não se autoendireita.** Invertida, os flutuadores também a seguram. A defesa é não virar: GM alto, limites de
  vento e onda, regresso antecipado com a previsão. Se virar: baliza de posição + recolha por barco (R-P03-01).

## 5. Manter a posição [C, p03_voo §5]

| Vento (m/s) | Deriva (cm/s) | Deriva + correção (Wh/dia) | Fundeada pela sonda |
|---:|---:|---:|---|
| 2 | 8 | 16 | segura (0 Wh) |
| 3 | 12 | 23 | segura (0 Wh) |
| 4 | 16 | 29 | segura (0 Wh) |
| 6 | 24 | 41 | não segura |
| 8 | 32 | 69 | não segura |

A P03 apanha ≈ 4× mais vento do que a P02.1 (braços, motores, hélices fora de água). Saltar a voar para corrigir a
posição custa 4,3 Wh por salto e é a pior opção (≈ 2–8 kWh/dia de equivalente). **Fundeada pela sonda é a operação
de vários dias.** Em águas fundas, manter a posição come a reserva de regresso: com vento de 4 m/s e 2 dias, o raio
cai para 4,0 km; com 5 dias, para 0,4 km.

## 6. Envelope da missão [C, p03_voo §6]

Missão de referência: ponto a 2 km, vento de 5 m/s, 2 dias fundeada, março → **margem +97 Wh** sobre a reserva
intocável de 54 Wh.

| Dias na água | Fundeada (vento ≤ 4 m/s) | Águas fundas, 2 m/s | 4 m/s | 6 m/s |
|---:|---:|---:|---:|---:|
| 0 | 6,3 km | 6,3 | 6,3 | 6,3 |
| 2 | 6,3 km | 5,1 | 4,0 | 2,9 |
| 5 | 6,3 km | 3,2 | 0,4 | 0 |
| 7 | 6,3 km | 2,0 | 0 | 0 |

(Vento de 5 m/s no voo; valores do modelo nominal. No pessimista, multiplicar o raio por ≈ 0,6.)

## 7. Comunicações e chamada

* Na água: LoRa para a base (alcance de alguns km em linha de vista [H], com a antena a 0,3 m da água, a confirmar
  em ensaio) e LTE-M onde houver rede [H]; modem acústico ORLA-AP para garrafas V0.1 por baixo.
* Em voo: rádio de controlo e telemetria do controlador de voo, que tem de garantir ao piloto o controlo em toda a
  área da missão (requisito regulamentar, §8).
* O controlador ORLA decide **quando pedir o regresso**; o controlador de voo executa o voo. Perda de ligação em
  voo → regressar à base (falha segura configurada no controlador de voo [H]). Perda de ligação na água → fica
  fundeada/na geocerca e continua a recolher; o regresso automático por reserva continua ativo.

## 8. Regulamentação (UE e Portugal) — por confirmar antes de qualquer voo

As regras abaixo são o entendimento atual [D: **confirmar nos textos em vigor e junto da ANAC** antes de voar]:

* **Regulamento de Execução (UE) 2019/947** (operação) e **Regulamento Delegado (UE) 2019/945** (aeronaves);
  em Portugal, a autoridade competente é a **ANAC**.
* **Categoria aberta**: MTOM < 25 kg, **à vista do piloto (VLOS)**, até 120 m acima do solo, sem largar
  objetos [D]. Um drone **construído pelo próprio** sem marcação de classe e com < 25 kg só pode voar na
  **subcategoria A3**: longe de pessoas não envolvidas e a ≥ 150 m de zonas residenciais, comerciais, industriais ou
  recreativas [D].
  * Obrigatório: registo de operador (≥ 250 g), formação e exame online A1/A3 do piloto remoto, seguro conforme a
    lei nacional, respeito das **zonas geográficas UAS** (reservas, portos, aeroportos) [D].
  * Consequência: na categoria aberta, o raio prático é o da vista do piloto, **algumas centenas de metros** para um
    veículo de 1,2 m [H], muito abaixo dos 7 km que a energia permite. Também o regresso tem de ser feito com o
    piloto presente.
* **Para além da vista (BVLOS)** — o que dá sentido aos 4–7 km — é **categoria específica**: autorização
  operacional da ANAC com avaliação de risco **SORA**, ou um cenário pré-definido (PDRA) [D]. Os cenários-padrão
  europeus (STS) exigem aeronaves com marcação de classe, que um protótipo construído pelo próprio não tem [D].
* Na água: regras locais de navegação, balizagem e capitanias, e restrições de áreas protegidas [D: confirmar caso a
  caso]. A decisão de projeto está em [ADR-P03-04](adr/ADR-P03-04-regulamentacao.md).

## 9. Plano de ensaios P03

Por esta ordem; cada um atualiza `p03_params.py`.

| ID | Ensaio | Critério / saída |
|---|---|---|
| E-P03-01 | Pesagem, CG, linha de água e GM por ensaio de inclinação, em piscina | LA 13 ± 10 mm; GM ≥ 150 mm |
| E-P03-02 | Banco de motor + hélice 18": impulso, potência, corrente, temperatura | ≥ 27 N por motor; FM e η medidos |
| E-P03-02b | Dobradiça do braço à flexão (estática) | ≥ 22 N·m × 1,5 sem cedência |
| E-P03-03 | Voo preso (cabo) e depois livre em VLOS: potência a pairar e em cruzeiro | **substitui FM, η, CdA → raio real** |
| E-P03-04 | Spray e imersão: motores e ESC a funcionar após amaragem e respingos; vácuo + 24 h submerso do corpo (como E-P02-03) | sem falha; sem água no corpo |
| E-P03-05 | Amaragem e descolagem da água em água calma, com linha de segurança, depois Hs crescente | limite real de Hs e de vento |
| E-P03-06 | Manter a posição por deriva + correção em lago | Wh/dia vs. §5 |
| E-P03-07 | Guincho: perfil da sonda; força de fundeio (tração horizontal até a sonda arrastar) | ≥ 1,16 N |
| E-P03-08 | Cadeia de regresso: pedido por LoRa/LTE → descolagem; disparos automáticos em simulação (SITL) | latência; disparo antes da reserva |
| E-P03-09 | Viragem deliberada em piscina | flutua invertida, sem água no corpo, baliza ativa; procedimento de recolha |
| E-P03-10 | Missão completa curta (≤ 300 m, VLOS), 1 dia fundeada | dados recolhidos, regresso sem tocar na reserva |

## 10. Riscos P03

| ID | Risco | Mitigação |
|---|---|---|
| R-P03-01 | **Virar na água (não se autoendireita)** → perda do veículo ou da missão | GM 216 mm; limites de vento/onda; regresso antecipado com a previsão; corpo estanque; baliza GNSS/LoRa; recolha por barco; E-P03-09 |
| R-P03-02 | Água nos motores de voo, ESC e conectores (spray, ondas, chuva) | ESC dentro do corpo; motores tolerantes à água [D: escolher e confirmar]; conectores estanques; E-P03-04 |
| R-P03-03 | Consumo em voo pior do que o modelo | planear com o pessimista (4,4 km) até E-P03-03; reserva de 20 % + 60 s intocável |
| R-P03-04 | Bateria perto do limite de corrente (79 de 90 A) e aquecimento | limitar T/P em manobra; monitorizar temperatura; opção 6S4P |
| R-P03-05 | Regulamentação: BVLOS não é permitido na categoria aberta | operar em VLOS até haver autorização da ANAC (SORA); ADR-P03-04 |
| R-P03-06 | Linha da sonda presa ou enrolada impede a descolagem | descolagem só com o guincho recolhido e trancado (sensor de fim de curso); cortador de linha; sonda sacrificável |
| R-P03-07 | Ondas acima de Hs 0,15–0,20 m: propulsores ventilam, descolagem perigosa | só águas abrigadas; regressar antes da subida prevista; medir com a IMU |
| R-P03-08 | Colisão com embarcações, aves ou pessoas na água; vandalismo | cores visíveis, luz [D: regras de balizagem], zonas sem tráfego, contacto da capitania |
| R-P03-09 | Hélices de voo (Ø457) junto das pessoas na base | desarme físico; procedimento de pré-voo; zona de descolagem isolada |
| R-P03-10 | Massas por classe [E] subestimadas | refazer `p03_params.py` com a lista real antes de comprar; margem de 8 % já incluída |

## 11. Custo indicativo dos acréscimos face à P02.1 [E]

Sem referências escolhidas, por classe de componente. Valores de ordem de grandeza, **a substituir por orçamentos**.

| Item | € [E] |
|---|---:|
| 4 motores de voo classe 18" | 120–320 |
| 4 ESC (ou 1 de 4 em 1) | 60–160 |
| Hélices 18" (2 pares + sobressalentes) | 40–120 |
| Controlador de voo + GNSS + rádio de controlo e telemetria | 110–350 |
| 18 células 21700 de alta potência + ligações + carregador com balanceamento | 120–260 |
| Tubos CF, dobradiças, escoras, flutuadores impressos (ASA) | 40–100 |
| Guincho (servo de rotação contínua ou motor com redutor) + linha + cortador | 30–80 |
| **Acréscimo** | **≈ 520–1 390** |

A isto soma-se a parte da P02.1 que passa para a P03 (eletrónica ORLA, modem, sensores da sonda, propulsores
aquáticos, tampa solar). Com as asas e a quilha da P02.1 retiradas, o total indicativo da P03 fica na ordem de
**0,9–2,6 k€** [E].

## 12. Roteiro

1. **P03.0 — banco e voo preso**: E-P03-01 a 04 com o corpo e os braços reais; medir FM e η; decidir 6S3P/6S4P.
2. **P03.1 — VLOS em água calma**: E-P03-05 a 10 em lagoa/albufeira, ≤ 300 m, categoria aberta A3, com
   observador.
3. **P03.2 — operação específica**: dossiê SORA para BVLOS num local concreto (albufeira com pouca gente), com os
   dados de E-P03-03 e E-P03-10.
4. Em paralelo: escolher componentes reais e substituir todas as [E] de massa; modelo CAD de fabrico (pacote de
   impressão como o do P02.1).

## 13. Decisões

| ADR | Decisão |
|---|---|
| [ADR-P03-01](adr/ADR-P03-01-configuracao.md) | Quadricóptero anfíbio com 4 flutuadores-pés (quad-trimarã), corpo P02.1 ao centro |
| [ADR-P03-02](adr/ADR-P03-02-bateria-unica.md) | Uma só bateria 6S3P 21700 de alta potência para voo e água |
| [ADR-P03-03](adr/ADR-P03-03-sonda-ancora.md) | Sonda no guincho que serve também de âncora; descolar só com a sonda trancada |
| [ADR-P03-04](adr/ADR-P03-04-regulamentacao.md) | Desenvolver e operar em VLOS (A3); BVLOS só com autorização |

## 14. Limitações conhecidas

* Massas, rendimentos (FM 0,65, motor+ESC 0,80) e áreas de arrasto são hipóteses; nenhum componente foi escolhido.
* Modelos de voo simples (momento + Glauert + arrasto parasita); sem dinâmica nem controlo de voo simulados.
* Hidrostática com flutuadores cilíndricos e sem ondas; sem análise de amaragem em onda nem de impacto.
* Regulamentação descrita como entendimento a confirmar [D]; não é aconselhamento jurídico.
* O modelo CAD é de conceito: sem fixações, sem cablagem, sem pacote de impressão.
