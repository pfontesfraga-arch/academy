# ADR-P02-08 — Corpo estanque e tampa inferior impressos

Estado: **aceite (P02.1)** · Data: 21-12-2026

**Contexto.** Pedido: todos os componentes estruturais impressos em 3D, incluindo o tubo do corpo (antes PVC-U Ø160×4
comprado) e a tampa inferior (antes POM maquinado). O corpo da plataforma de superfície trabalha a ≈ 0,23 m de
profundidade (base) e quase não leva carga: as asas e a quilha descarregam nas braçadeiras e na aranha.

**Decisão.**
* Tubo Ø160 × 4 mm em ASA **maciço** (parede só de perímetros, 8 × 0,5 mm), impresso de pé em **2 segmentos**
  (165 mm e 150 mm de altura, cabem em impressoras comuns) unidos por uma **junta de meia-espessura de 15 mm colada a
  epóxi**: macho por dentro no segmento inferior (diâmetro interior contínuo), fêmea por fora no superior (diâmetro
  exterior contínuo). Alternativa numa só peça (`corpo_tubo_inteiro.stl`) para impressoras com Z ≥ 300 mm.
* Tampa inferior com a mesma geometria do bujão POM, em ASA maciço, com a face dos passa-cascos contra a mesa.
* Interior revestido a epóxi; zonas dos O-rings lixadas; marcação "ORLA P02 / SOLAR" em relevo de 0,4 mm, pintada.
* Diâmetros mantidos (Ø160/Ø152): o PVC-U comprado e o POM maquinado continuam a servir como alternativa sem mexer em
  mais nenhuma peça.

**Consequências [C, p02_naval §6d].**
* Resistência: tensão circunferencial 0,2 MPa e encurvadura com SF 4 numa coluna de projeto de 1 m (SF 18 em operação),
  com E reduzido a 1,2 GPa; junta colada a 16 kPa de corte ao levantar a plataforma pela tampa. Não é a resistência
  que decide.
* **Estanquidade** é o risco principal (porosidade FDM, costura da camada, assentos dos O-rings): ensaio E-P02-03
  (vácuo + 24 h submerso) obrigatório antes de montar a eletrónica (R-P02-11).
* O corpo fica 0,28 kg mais leve: o lastro sobe de 2,30 para 2,63 kg (varão Ø50 × 171 mm) para manter a imersão dos
  propulsores; o GM sobe de 154 para 172 mm. Mais 1 kg de ASA no total.
* Só para a P02 de superfície: a garrafa V0.1 (50 m) não pode usar um corpo impresso.

**Não impresso, por necessidade.** Lastro (densidade: aço 7,85 vs ASA 1,07), tubos de carbono das longarinas e da
espinha (209 MPa na ligação da asa vs 8 MPa admissíveis no ASA na água), O-rings, fixações, conectores, motores,
eletrónica, bateria, células e sensores.
