# ADR-P02-01 — Configuração "twin wing": asas submersas com propulsores nas pontas, sem leme

Estado: **aceite (P02.1)** · Data: 21-12-2026

**Contexto.** O pedido muda a arquitetura de propulsão e estabilidade da P02: duas asas horizontais submersas junto à base
do corpo, um microthruster com conduta na ponta de cada asa, direção por impulso diferencial, quilha central com sensores e
lastro. Objetivo: protótipo económico, portátil, reparável, impresso em 3D, para águas protegidas.

**Decisão.** Adotar a configuração com: asas NACA 0015 no plano z = 25 mm, fixas a um anel estrutural (2 meias-braçadeiras +
aranha) que **não perfura** o corpo estanque; propulsores paralelos ao eixo x a ±175 mm; sem leme; quilha de 300 mm com
gaiola aberta e lastro de aço no bolbo.

**Alternativas.** (a) Propulsor único + leme: menos binário a baixa velocidade, leme ineficaz em deriva. (b) Propulsores
vetoriais/azimutais: mais peças móveis e vedantes. (c) Propulsores fixos no corpo: interferência com o corpo e binário
pequeno (braço ≈ 100 mm).

**Consequências.** Binário de guinada de 2,31 N·m, muito acima do necessário → o desafio passa a ser a resolução de impulso
e a realimentação do giroscópio (ADR-P02-07). O lastro é ditado pela imersão dos propulsores, não pela estabilidade.
