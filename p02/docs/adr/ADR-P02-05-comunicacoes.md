# ADR-P02-05 — Comunicações de superfície: LoRa vs LTE-M

Estado: **aberta** · Data: 21-12-2026

LoRa: baixo consumo e custo, exige gateway em terra com linha de vista (albufeiras e lagoas pequenas). LTE-M: alcance onde
houver cobertura, sem infraestrutura própria, mais consumo e custo recorrente. A escolha depende do local dos ensaios e do
papel da P02 (gateway móvel das garrafas V0.1 → LTE-M; ensaio local → LoRa). A placa reserva um slot para qualquer dos dois.
Decidir antes da V0.2 da eletrónica; medir consumo real em E-P02-08.
