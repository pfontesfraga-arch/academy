# ADR-P02-03 — Tampa solar Ø176 provisória

Estado: **provisório** · Data: 21-12-2026

**Contexto.** Com 52 % de cobertura de células (medido no CAD), a tampa Ø176 dá ≈ 2,5 Wp [E]: excedente médio anual
+4,1 Wh/dia e **−1,0 Wh/dia em dezembro**. A simulação de manutenção de posição dá 18–37 Wh/dia com vento de 3–8 m/s.

**Decisão.** Protótipo com Ø176 (identidade compacta, menos área ao vento e ao embate de ondas, transporte), adequado a
ensaios e missões de 1–3 dias; consumo base de inverno alvo ≤ 0,12 W. A interface (bujão Ø152 com 2 O-rings) permite trocar
para uma tampa maior sem mexer no corpo.

**Revisão.** Depois de E-P02-08 (consumo real numa albufeira, 24 h). Operação contínua com vento moderado exigiria ≈ 5–10 Wp
(Ø250–360), o que muda a área ao vento (deriva +5–10 %) e a massa no topo (GM menor) — reavaliar com p02_naval.py.
