# ADR-008 — ORLA Drift com gargalo GNSS/LoRa no lugar do gargalo acústico

Estado: aceite · Data: 21-12-2026

**Contexto.** O GNSS não funciona debaixo de água; a deriva passiva à superfície precisa da antena fora de água.

**Decisão.** No modo Drift, o gargalo acústico é substituído por um gargalo com cúpula radiotransparente (GNSS + LoRa +
farol), com colar de flutuação. Dados por LoRa ao alcance; caso contrário registo local e recuperação. Iridium avaliado
mais tarde (custo de comunicação — o OpenMetBuoy declara 42–108 USD/mês [F, nov. 2021]).

**Consequências.** Mesmo casco e eletrónica; módulo de rádio em câmara estanque própria no gargalo.
