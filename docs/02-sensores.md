# 02 — Sensores: seleção, classificação e avaliação

Critério de "essencial": necessário à operação segura da garrafa **ou** de baixo custo, baixo consumo e
sem manutenção ao longo de 6 meses. Os restantes são **módulos opcionais** ligados à cabeça de sensores.

Valores de consumo são [D] (ordem de grandeza conhecida de datasheet, a reconfirmar) ou [H]. Custos: **por
cotar** — indicamos apenas a classe relativa (€ baixo, €€ médio, €€€ elevado) como [E].

## 1. Essenciais (placa base)

| Sensor | Candidato | Interface | Consumo | Calibração | Custo [E] | Manutenção / biofouling |
|---|---|---|---|---|---|---|
| Pressão / profundidade | TE MS5837-30BA (30 bar abs.) [D] | I²C | µA médios a 1 amostra/min [D] | Offset contra barómetro antes da imersão; verificação em câmara de pressão | € | Membrana em gel: proteger com rede; pouco afetada por fouling ligeiro |
| Temperatura da água | TE TSYS01 (±0,1 °C nominal [D]) em sonda metálica | I²C | mA durante ms [D] | Banho de referência (2 pontos) + termómetro calibrado | € | Robusto; fouling atrasa a resposta, não enviesa muito |
| Temperatura + humidade interna | Sensirion SHT40 [D] | I²C | sub-µA em repouso [D] | Não crítica | € | Interior: **deteção precoce de fuga** (HR a subir) |
| Acelerómetro | ST LIS2DW12 [D] | I²C/SPI | µA em modo de despertar [D] | Zero-g de fábrica | € | Interior: inclinação, choque, deslocação, roubo |
| Entrada de água | 2 sondas de pistas interdigitadas na PCB e no fundo do berço + pull-up 10 MΩ | GPIO com interrupção | ≈ 0 µA (seco) [C] | Ensaio com gota | € | Interior |
| Estado da bateria | TI BQ35100 (indicador de fim de vida para lítio primário) [D] ou contagem de coulombs no firmware | I²C | µA [D] | Ciclo de referência por lote | € | Interior |

Justificação de pressão: o MS5837-**02**BA (2 bar) não serve para 50 m; o -30BA cobre com folga e é o mesmo
sensor usado em produtos comerciais de robótica submarina [D, por verificar].

## 2. Opcionais (cabeça de sensores modular)

| Sensor | Opções | Consumo [H] | Calibração | Deriva / manutenção | Biofouling | Recomendação V0.x |
|---|---|---|---|---|---|---|
| Condutividade / salinidade | (a) Módulo comercial classe Atlas Scientific EZO-EC + célula K1.0 [D]; (b) célula de 4 elétrodos própria + excitação AC (classe AD5933) | 40 mA × 1,5 s por medição [H] | Soluções padrão (ex.: 12,88 e 80 mS/cm) | Elétrodos de grafite/platina sofrem fouling: deriva | Alta | **Essencial para mar/aquicultura**, opcional em água doce. Começar com (a), estudar (b) para custo |
| pH | Elétrodo de vidro + front-end de alta impedância | mA [H] | 3 pontos (pH 4/7/10) | Deriva significativa em semanas; junção de referência entope | Alta | **Não adequado a 6 meses sem manutenção**; usar só em campanhas curtas ou com recalibração mensal |
| Oxigénio dissolvido | Galvânico (barato, consome-se) ou ótico/luminescente (estável, caro) | ótico: mA durante s [H] | 0 % e 100 % saturação | Ótico: baixa deriva; galvânico: membrana/eletrólito | Média-alta | Ótico para aquicultura (OEM ótico a cotar); galvânico só para curta duração |
| Turbidez | Retrodifusão IR 850 nm (LED + fotodíodo) própria | LED pulsado ≈ 20 mA × 10 ms [H] | Formazina (padrões NTU) | Janela suja = deriva | Muito alta | Opcional, **só com limpador (wiper)** ou janela de cobre/UV |
| Luminosidade | ams TSL2591 [D] atrás de janela de acrílico | µA [D] | Contra luxímetro | Fouling reduz leitura | Muito alta | Opcional; útil como indicador de fouling (queda progressiva) |
| Hidrofone (PAM) | — | — | — | — | — | **Excluído por requisito.** O transdutor serve só para dados |

## 3. Estratégia de biofouling

| Técnica | Custo [E] | Energia | Eficácia [E] | Onde |
|---|---|---|---|---|
| Rede/fita de cobre à volta das aberturas da cabeça | € | 0 | Média | Todas as sondas de contacto |
| Revestimento foul-release (silicone) no casco e guardas | € | 0 | Média | Exterior |
| Tinta anti-incrustante no lastro e abraçadeiras | € | 0 | Média-alta | Acessórios (não nos sensores) |
| Limpador mecânico (wiper) | €€ | mA·s por ciclo | Alta | Turbidez, luz, DO ótico |
| LED UV-C | €€ | Elevada (W·s) | Alta | Avaliar só se energia sobrar |
| Manutenção programada | — | — | — | Intervalo inicial: 3 meses no mar, 6 meses em água doce [H] |

## 4. Implicações para o orçamento energético

A aquisição pesa **< 10 %** do total mesmo com condutividade (docs/06): a decisão sobre sensores opcionais é
dominada por **custo, deriva e manutenção**, não por energia. A emissão acústica é o consumo dominante.
