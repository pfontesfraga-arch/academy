# ADR-P02-07 — Controlo de rumo PD com giroscópio; estratégia deriva + correção com histerese

Estado: **aceite (P02.1)** · Data: 21-12-2026

**Contexto.** I_zz ≈ 0,025 kg·m², amortecimento de guinada quase nulo e binário disponível 2,31 N·m. Na simulação, um
controlador só proporcional ao erro de rumo divergiu (NaN/overflow).

**Decisão.** (1) Malha PD com o termo derivativo medido pelo giroscópio (k_heading 0,05, k_rate 0,045; ωn ≈ 1,8 rad/s,
ζ ≈ 0,8), saturação de diferencial, limite de taxa e zona morta; rotação no lugar acima de 1 rad de erro. (2) Manutenção de
posição por deriva livre dentro de r_out e correção até r_in à velocidade económica; r_hard só interrompe uma janela
silenciosa uma vez por evento (histerese, evita 1205 interrupções → 0–74 por dia na simulação). (3) A mesma biblioteca C
(firmware/lib/orla_nav) é testada no host e usada pela simulação via ctypes.

**Consequências.** IMU com giroscópio obrigatória; ESC com boa resolução a baixa rotação; ganhos a afinar em E-P02-04.
