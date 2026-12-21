# ADR-P02-11 — Hidrostática calculada a partir do sólido de fabrico

Estado: **aceite (P02.2)** · Data: 21-12-2026

**Contexto.** No P02.1 a hidrostática (`p02_naval.py`) amostrava formas descritas por parâmetros, em paralelo com o
CAD (`orla_p02_1.py`). Com uma forma facetada e mais peças, manter duas descrições a par aumenta o risco de
divergirem.

**Decisão.** No P02.2, `gyrinus_hidro.py` triangula cada sólido build123d e voxeliza-o (raios verticais, paridade);
as massas usam o volume exato do B-rep × densidade × fração de material; os envelopes estanques (casco, carapaça,
bolbo) são sólidos próprios. O equilíbrio e o GZ usam a **mesma função** do P02.1 (`p02_naval.equilibrium`), e o
P02.1 é recalculado com ela na mesma corrida, para comparar diretamente. O lastro resolve-se por iteração e volta ao
CAD (comprimento do bolbo).

**Consequências.** Uma só fonte de geometria; validação do voxelizador contra volumes exatos (erro 1–4 % nas peças
finas, irrelevante para os centros). Exige build123d no ambiente de cálculo (no CI também).
