# ADR-007 — Registo de medição binário com máscara de campos

Estado: aceite (v0) · Data: 21-12-2026

**Decisão.** Campos opcionais por máscara de 16 bits, inteiros escalados de 16 bits, big-endian, vários registos
concatenados por trama. Registo típico 20 B.

**Consequências.** Sensores modulares sem alterar o protocolo (novo bit = novo campo). Limite conhecido: condutividade
satura em 65,5 mS/cm (corrigir na v1 com escala de 2 µS/cm). Compressão delta fica para a v1 do protocolo.
