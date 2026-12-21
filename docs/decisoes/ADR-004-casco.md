# ADR-004 — Casco em alumínio 6061-T6 Ø100×4 com tampas de bujão e 2 O-rings radiais

Estado: aceite (V0.1) · Data: 21-12-2026

**Opções.** Al 6061-T6; acrílico; PVC-U Ø110; POM; impresso (excluído para pressão por requisito).

**Decisão.** Al 6061-T6 Ø100×4, anodizado duro, ânodo de sacrifício. Acrílico Ø100×6 apenas para protótipos de bancada.

**Evidência.** `tools/mechanics.py`: SF à encurvadura 22 (Al 4 mm) vs. 2,0 (acrílico 5 mm, sem contar fluência);
PVC-U Ø110 SDR26 insuficiente.

**Consequências.** Garrafa ligeiramente negativa (+0,42 kg); corrosão a gerir.
**Reverter se:** o custo de maquinagem + anodização impedir o objetivo de custo — avaliar POM espesso com ensaio de fluência.
