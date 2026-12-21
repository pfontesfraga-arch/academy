# ADR-P03-01 — Quadricóptero anfíbio com flutuadores-pés (quad-trimarã)

Estado: **proposta (P03, conceito)** · Data: 21-12-2026

**Contexto.** Pedido: além de manter a posição com propulsores, a ORLA tem de descolar de terra, voar até ao ponto,
amarar, ficar na água a recolher e, quando pedido, voltar a voar para a base. Tem de manter o espírito do projeto:
económica, portátil, reparável e impressa em 3D onde fizer sentido.

**Opções consideradas.**
1. **Multirrotor anfíbio** (descolagem e amaragem verticais). Simples, existe ecossistema aberto de controladores de
   voo, não precisa de pista nem de rampa. Gasta muito a pairar (≈ 110 W/kg).
2. Asa fixa VTOL (híbrido). Melhor alcance em cruzeiro, mas mais complexo, maior, mais frágil na água e mais caro;
   o alcance extra não serve enquanto a lei limitar o voo à vista do piloto (ADR-P03-04).
3. Hidroavião de asa fixa (descola da água a planar). Precisa de rampa de água e de ondas muito pequenas; não
   descola de terra.
4. A P02.1 tal como está + asas/rotores acrescentados. As asas submersas e a quilha de 0,3 m impedem pousar em terra
   e descolar da água.

**Decisão.** Opção 1: quadricóptero em X com hélices de 18", corpo Ø160 do P02.1 ao centro (as mesmas tampas e
eletrónica) e **4 flutuadores Ø100 × 260 mm sob os motores**, que são ao mesmo tempo pés em terra e cascos na água
(estabilidade de forma de um trimarã). Os 2 propulsores aquáticos do P02.1 vão em túnel nos flutuadores de vante. As
asas submersas e a quilha da P02.1 saem.

**Consequências [C, p03_voo].**
* MTOM 5,5 kg; pairar ≈ 600 W; raio 7,1 km nominal / 4,4 km pessimista.
* GM 216 mm na água: muito estável em pé, mas **não se autoendireita** (os flutuadores também a seguram invertida).
  A P02.1, com quilha e lastro, autoendireitava-se: perde-se essa propriedade em troca de voar (R-P03-01).
* Apanha ≈ 4× mais vento do que a P02.1 → estadias longas só fundeada ou com vento fraco.
* Envergadura 1 168 mm com hélices: braços dobráveis para transporte.
