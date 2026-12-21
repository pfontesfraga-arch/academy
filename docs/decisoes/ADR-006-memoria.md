# ADR-006 — Armazenamento em flash NOR SPI de 16 MB

Estado: aceite · Data: 21-12-2026

**Contexto.** 6 meses a 5 min ≈ 52 560 registos × 20 B ≈ 1 MB [C].

**Decisão.** W25Q128JV (16 MB), log circular com cabeçalho por setor (seq, CRC) e gravação antes da fila de envio.
microSD apenas como opção de descarga rápida em bancada.

**Consequências.** 16× folga para registos maiores, diagnóstico e amostragem mais rápida. Sem controlador de cartão
a consumir em repouso.
