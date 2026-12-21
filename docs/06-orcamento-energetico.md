# 06 — Orçamento energético

Gerado por `tools/energy_budget.py` (saída completa em `docs/resultados/orcamento_energetico.md`).
**Nenhum valor é medido.** Etiquetas [D]/[H]/[E] conforme docs/00. Os valores críticos [H] (potência de emissão,
receção, débito) só serão conhecidos na PoC-2.

## 1. Modelo

Energia por dia = repouso + aquisição + emissão + receção (beacon) + arranque do modem, com:

* Repouso: 20 µA a 3,3 V (10 µA de componentes [D] + 10 µA de margem deliberada para fugas) / η 85 %.
* Aquisição por amostra: MCU 8 mA × 0,4 s + sensores; condutividade opcional 40 mA × 1,5 s [H].
* Emissão: 2 W [H] × tempo de ar (200 bit/s, preâmbulo 0,25 s, 8 B de cabeçalho+CRC, 20 B por registo) × 1,15 (retransmissões).
* Receção: 0,1 W [H] × (tempo de ar do beacon + 1 s de guarda), uma vez por superciclo.
* Arranque do modem: 0,1 W × 0,3 s por superciclo [H].
* Baterias, com fator de utilização = temperatura 0,9 × perfil pulsado/passivação 0,9 × reserva de fim de vida 0,9 ≈ 0,72–0,75, mais autodescarga:
  * 2× Li-SOCl2 D (3,6 V, 17 Ah cada [D]) = 122 Wh nominais, 1 %/ano;
  * 4× Li-SOCl2 D = 245 Wh (cabem 2×2 em Ø92, comprimento a rever);
  * Li-ion 1S6P 18650 (3,5 Ah/célula [D]) = 76 Wh, autodescarga 2 %/mês [H].

## 2. Resultados — cenário A (amostragem = período de transmissão, sem condutividade)

| Período TX | Energia/dia | Emissão (% do total) | 2× Li-SOCl2 D | 4× Li-SOCl2 D | Li-ion 1S6P |
|---|---|---|---|---|---|
| 5 min | 1010 J | 90 % | **310 dias ✔** | 614 dias ✔ | **172 dias ✘** |
| 15 min | 341 J | 89 % | 898 dias ✔ | 1737 dias ✔ | 392 dias ✔ |
| 30 min | 174 J | 87 % | 1706 dias ✔ | 3204 dias ✔ | 578 dias ✔ |
| 60 min | 90 J | 84 % | 3099 dias ✔ | 5544 dias ✔ | 758 dias ✔ |

## 3. Cenário B (amostragem fixa a 5 min, transmissão agregada)

| Período TX | Energia/dia | 2× Li-SOCl2 D | Li-ion 1S6P |
|---|---|---|---|
| 5 min | 1010 J | 310 dias ✔ | 172 dias ✘ |
| 15 min | 697 J | 447 dias ✔ | 233 dias ✔ |
| 60 min | 674 J | 462 dias ✔ | 239 dias ✔ |

Com amostragem a 5 min, agregar transmissões quase não poupa energia: o custo é proporcional aos **bytes** emitidos,
e o preâmbulo/cabeçalho é pequeno face aos registos. Poupar exige **menos bytes**: compressão delta dos registos
(v0.2: registos seguintes com diferenças de 8 bits ≈ 50–60 % menos bytes [E]) ou transmitir médias e guardar o detalhe na flash.

## 4. Sensibilidade (cenário A, 2× Li-SOCl2 D)

| Período TX | P_TX 1 W | **2 W (base)** | 4 W | débito 100 bit/s | repouso +50 µA |
|---|---|---|---|---|---|
| 5 min | 558 | **310** | 164 ✘ | 176 ✘ | 305 |
| 15 min | 1571 | **898** | 484 | 517 | 858 |
| 60 min | 4913 | **3099** | 1782 | 1894 | 2662 |

## 5. Conclusões

1. **Seis meses são plausíveis, mas não estão demonstrados.** No modelo, 2× Li-SOCl2 D cumprem para 5–60 min;
   a margem a 5 min é ≈ 1,7× e desaparece se a potência de emissão real for ≥ 4 W ou o débito real for 100 bit/s.
2. **A emissão acústica é ≥ 80 % do consumo** em todos os cenários: a medição de P_TX e do débito real (PoC-2) é o
   dado mais importante do projeto. O controlo adaptativo de potência é a maior alavanca de poupança.
3. **Li-ion recarregável não chega para 6 meses a 5 min**; chega a 15 min ou mais. Proposta: primária Li-SOCl2 como
   configuração de base, Li-ion para instalações de manutenção frequente (adegas, aquicultura).
4. Autonomias acima de ~2 anos são limitadas por outros fatores (vida de calendário da bateria, O-rings, biofouling,
   deriva de sensores), não pela energia: não devem ser comunicadas comercialmente.
5. Pico de corrente: 2 W a ~3,3 V ≈ 0,6 A; células D de tipo bobina têm corrente contínua limitada [D] → buffer por
   supercondensador obrigatório no projeto elétrico (risco R-05). Validar queda de tensão a frio (passivação).
