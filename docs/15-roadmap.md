# 15 — Roadmap: do protótipo ao produto

| Versão | Objetivo | Entregáveis principais | Critério de saída |
|---|---|---|---|
| **V0.1** (atual) | Arquitetura e PoC em software | Docs 00–15, protocolo C/Python, simulações, CAD paramétrico, orçamento energético | ✅ PoC-0: 0 lacunas/duplicados com apagão |
| V0.2 | Bancada + tanque | Verificação de fontes (R-12), contacto TUHH, PoC-1 (NUCLEO), PoC-2 (tanque), esquemas KiCad + PCB rev A, O-rings e desenhos de fabrico, FEC suave na PHY, cotações | Consumos medidos; PER < 5 % no tanque; hidrostático a 75 m |
| V0.3 | Primeiro protótipo completo | 3 garrafas + 1 GW; firmware com JOIN/CMD/autenticação; backend (Mosquitto + TimescaleDB + API + dashboard mínimo) | 7 dias em lago com 4 nós; entrega ≥ 99 % |
| V0.4 | Mar e modos | Bottom/Column/Drift no mar; ensaio de biofouling; calibração T/P/C | 30 dias no mar sem intervenção |
| V0.5 | Autonomia | Campanha de 6 meses (com manutenção a 3 meses) | Autonomia ≥ 6 meses demonstrada com consumo medido |
| V1.0 | Pré-série | 10 unidades, DFM/DFA, bancos de ensaio, CE, documentação de utilizador | Produção repetível; custo unitário conhecido |
| V1.x | Série | 100 → 1000 unidades; transdutor próprio em série; PHY integrada | Custo-alvo validado |

Próximas ações imediatas (ordem):

1. Autorizar acesso aos sites TUHH, Blue Robotics e Cave Pearl e fechar docs/00 e docs/13.
2. Contactar a TUHH sobre o ahoi (licença, compra/fabrico, dados de consumo).
3. Encomendar 2× NUCLEO-L476RG + sensores essenciais em placas de avaliação para a PoC-1.
4. Pedir cotações (docs/14 §2).
5. Esquemático KiCad rev A.
