# ADR-005 — Bateria de base: 2× Li-SOCl2 D + supercondensador; Li-ion como variante

Estado: aceite (V0.1, a confirmar com medições) · Data: 21-12-2026

**Evidência.** `tools/energy_budget.py`: 2× Li-SOCl2 D cumprem 6 meses a 5 min no modelo (310 dias); Li-ion 1S6P não (172 dias).
A emissão é ≥ 80 % da energia; os picos de ~0,6 A exigem buffer.

**Consequências.** Bateria não recarregável na configuração de base (troca de pack); transporte como mercadoria perigosa.
**Reverter se:** consumo medido permitir Li-ion com margem ≥ 1,3 no período pedido pelo cliente.
