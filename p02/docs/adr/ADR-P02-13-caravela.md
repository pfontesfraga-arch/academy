# ADR-P02-13 — P02.3 CARAVELA: forma curva, caravela-portuguesa + caravela, branco e laranja

Estado: **proposta (P02.3, conceito)** · Data: 21-12-2026 · Sucede ao P02.2 GYRINUS ([ADR-P02-09](ADR-P02-09-linguagem-gyrinus.md), [ADR-P02-12](ADR-P02-12-libre-sinalizacao.md)), que fica como referência

**Contexto.** Sobre o P02.2 rev. B o projeto pediu:
* inspiração mista de natureza e tecnologia na **caravela portuguesa**;
* um corpo menos quadrado ("ainda não gosto do corpo, está muito quadrado");
* **branco e laranja** como cores predominantes.

A função do P02.1 e as interfaces (asas, propulsores, quilha, vedação Ø152, eletrónica) não podem mudar.

**Opções.**
(a) Manter o hexágono e só arredondar as arestas.
(b) **Nova forma curva**, num projeto P02.3 separado.
(c) Cilindro do P02.1 com cores novas.

**Decisão.** (b), num projeto P02.3 separado (o P02.2 fica intacto).
* Inspiração dupla: a **caravela-portuguesa** (*Physalia physalis*), que flutua num balão com crista e pendura os
  tentáculos, e a **caravela**, o navio de vela latina. A inspiração é de forma e de leitura, não de função.
* Casco em **ovo**: meia-elipse de proa 100 × 80 e meio círculo de popa Ø160. Perfil de flutuador: 80 % no fundo,
  108 % à linha de água, 100 % no topo (contém a vedação Ø152). Superfícies em B-spline, imprimíveis sem suportes.
* **Tampa almofadada** com ombro curvo (vertical → 45°, imprime de cabeça para baixo) e **crista** laranja ao longo
  da tampa, que leva o mastro (junta friso e base do mastro: 16 peças impressas).
* **Vela latina** triangular laranja/branca no mastro (70 cm²); farol mantém-se.
* Condutas redondas; bolbo em torpedo Ø64, avançado 18 mm para anular o caimento da proa mais comprida.
* Libré **Caravela**: branco à tona, laranja de sinal na crista, na vela, nas condutas e no casco inferior,
  grafite nas peças submersas. As librés Sinal (amarelo/preto) e Grafite ficam como alternativas.
* O perfil foi escolhido entre 5 variantes calculadas a partir do CAD, pelo GM e pelo caimento.

**Consequências [C, p02_3/docs/resultados].**
* 6,64 kg; **GM 169 mm** (P02.1 172, P02.2 165); GZ máx. 247 mm; autorrecuperação 5–175°; caimento nulo.
* Parede curva à membrana: SF 24 a 1 m de coluna (P02.2: 3,3).
* Custos:
  * área ao vento 242 cm² com a bandeira alinhada (+68 % face ao P02.1, +9 % face ao P02.2);
  * área solar 125 cm² (P02.2: 180; igual à base de energia do P02.1);
  * sombra da crista num laminado;
  * ASA branco amarelece [D].
* Por confirmar [D]: cores e luz exigidas pela sinalização local (se forem amarelas, aplica-se a libré Sinal).
