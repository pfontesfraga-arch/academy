# ADR-P02-14 — P02.3 CARAVELA rev. B: balão comprido na água, crista contínua, nervuras

Estado: **proposta (P02.3 rev. B, conceito)** · Data: 26-12-2026 · Revê a forma do [ADR-P02-13](ADR-P02-13-caravela.md); as restantes decisões do ADR-P02-13 mantêm-se

**Contexto.** Sobre a rev. A o projeto enviou uma foto da *Physalia* ("o corpo deveria ter uma forma mais
caravela") e uma gravura da medusa-barril (*Rhizostoma*), e pediu "melhorar o design para inspiração na caravela
portuguesa alforreca". Na rev. A o "balão" era só a tampa em cima de um ovo vertical; na *Physalia* o balão é o
corpo inteiro que se vê, comprido, deitado na água, afilado numa ponta e rombo na outra, com uma crista de ponta a
ponta. As interfaces do P02.1 (linha de água 234 mm, asas, propulsores, quilha, vedação Ø152, eletrónica) não mudam.

**Opções.**
(a) Esticar o casco estanque em planta (casco novo, nova vedação, novas juntas).
(b) **Balão impresso à volta do casco existente**, em 2 metades leves que deslizam e se colam ao casco; a tampa
fica embutida num poço do balão.
(c) Manter a rev. A e só alongar a crista.

**Decisão.** (b).
* Balão de 410 × 216 mm, proa afilada e baixa, popa romba e alta, topo plano a 312 mm; base **24 mm abaixo da linha
  de água** (z = 210 mm). Metades leves (pele 1,6 mm + 10 % giroide [H]), fechadas: o ar preso é flutuação.
* Crista contínua em 3 peças (proa, tampa com o cubo do mastro, popa) com orla franzida; alta à popa e no mastro,
  **baixa sobre os laminados**.
* 8 nervuras verticais de 3 mm no casco submerso (*Rhizostoma*), fora das sapatas e das juntas.
* Bolbo avançado 22 mm (era 18 mm) para anular o caimento.
* Libré "Physalia" (balão azul, crista magenta) acrescentada só como referência visual.

**Porquê estes valores [C, varrimentos com `caravela_hidro.py`].**
* Base a 12 mm de imersão: GM 154 mm (critério ≥ 150 mm, sem folga). A 24 mm: GM 173 mm, igual ao P02.1.
* Crista alta a meio da tampa (374 mm): 50 % dos laminados à sombra com o sol de través a 30°. Baixada para
  331–348 mm: 23 % (rev. A: 19 %).

**Consequências [C, p02_3/docs/resultados].**
* 7,74 kg (rev. A 6,64), lastro 3,31 kg de granalha, GM 173 mm, GZ máximo 254 mm a 120°, autorrecuperação de 5° a
  175° nos dois eixos, caimento nulo.
* 20 peças impressas, 2,90 kg de ASA, 9 placas; as metades do balão ocupam uma mesa de 220 × 220 mm cada.
* **Área ao vento ×3 do P02.1** (425 cm² só corpo; força a 8 m/s ≈ 1,84 N contra 0,56 N). A energia de manutenção de
  posição não foi recalculada: risco R-P02.3-08, ensaios E-P02.3-08/09.
* Novos riscos: pele do balão porosa (R-P02.3-09, E-P02.3-10), pontas levantadas na impressão (R-P02.3-10,
  E-P02.3-11), aresta fina à volta do poço (R-P02.3-11).
* Reversível: a rev. A está no histórico git (commit 49ac13f) e a forma do balão está em `FLOAT`/`CREST`/`RIBS` de
  `p02_3/caravela_params.py`.
