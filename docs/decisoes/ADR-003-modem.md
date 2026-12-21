# ADR-003 — Modem: ahoi como referência, protocolo independente da PHY

Estado: aceite com condições · Data: 21-12-2026

**Contexto.** O requisito pede avaliar o ahoi e reduzir o custo do transdutor. A licença do hardware/firmware ahoi e
os seus parâmetros (banda, débito, consumo) não foram verificáveis nesta sessão.

**Decisão.** (1) A ORLA-AP é transportada no payload de qualquer PHY. (2) O ahoi é o hardware de referência para a
PoC-2 **se** a TUHH confirmar disponibilidade e licença. (3) Em paralelo, PHY própria FH-BFSK na banda 50–75 kHz
(simulação em `sim/fhbfsk_modem.py`).

**Consequências.** Nenhum bloqueio do protocolo/firmware pela escolha do modem. Duplicação de esforço controlada
(a PHY própria é necessária de qualquer forma para o objetivo de custo).
**Reverter se:** a TUHH autorizar uso comercial a custo compatível — então adotar o ahoi também no produto.
