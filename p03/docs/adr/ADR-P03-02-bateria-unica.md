# ADR-P03-02 — Uma só bateria 6S3P de células 21700 de alta potência

Estado: **proposta (P03, conceito)** · Data: 21-12-2026

**Contexto.** O voo pede corrente alta (79 A a T/P 2) por pouco tempo; a operação na água pede pouca potência
(consumo base 0,25 W, propulsores aquáticos em impulsos) durante dias. A tampa solar do P02.1 dá 4–14 Wh/dia.

**Opções.** (a) Bateria de voo + bateria separada para a água; (b) uma só bateria; (c) células de alta energia
(5 Ah, 10 A [classe, H]) vs. alta potência (4 Ah, 30 A [classe, H]).

**Decisão.** Uma só bateria **6S3P de células 21700 de alta potência** (259 Wh nominais, 220 Wh utilizáveis,
1,45 kg). A gestão de energia reserva sempre a energia de regresso + 20 % + 60 s a pairar, que a operação na água
nunca pode usar.

**Razões [C, p03_voo §3].**
* Com células de alta energia, 3 em paralelo não dão a corrente de manobra; com alta potência, 3P chega (90 A).
* Uma segunda bateria só para a água pesaria mais do que a energia que a água gasta fundeada (6 Wh/dia).
* 6S4P dá ≈ +25 % de raio por +0,5 kg; fica como opção depois do ensaio E-P03-03.

**Consequências.** O sol não recarrega a bateria de voo em tempo útil (≈ 220 Wh contra 4–14 Wh/dia): cada missão é
uma carga; o sol só paga o consumo base. Corrente perto do limite (R-P03-04).
