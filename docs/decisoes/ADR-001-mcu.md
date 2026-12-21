# ADR-001 — Microcontrolador da garrafa: STM32L4

Estado: aceite (V0.1) · Data: 21-12-2026

**Contexto.** A garrafa passa > 99 % do tempo a dormir; precisa de RTC em sono, ADC/DAC/timers com DMA para uma
eventual PHY acústica própria e de um ecossistema aberto.

**Opções.** ESP32/ESP32-S3; STM32L4 (L476); STM32U5; nRF52840.

**Decisão.** STM32L476 na garrafa (protótipo em NUCLEO-L476RG). ESP32-S3 na gateway (Wi-Fi para manutenção, mais RAM).

**Consequências.** Repouso de µA [D]; firmware portável (lógica em `firmware/app` sem dependências de hardware).
**Reverter se:** o consumo medido em Stop2 + periféricos exceder 20 µA, ou se a PHY própria exigir mais DSP (avaliar STM32U5).
