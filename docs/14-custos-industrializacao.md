# 14 — Custos e industrialização (estrutura V0.1)

**Nesta versão não há preços:** nenhum orçamento de fornecedor foi obtido e a regra do projeto é não inventar preços
(docs/00). Este documento define o modelo de custos e o que é preciso cotar; os números entram na V0.2.

## 1. Modelo de custo unitário

`custo_unitário(n) = BOM(n) + montagem(n) + ensaio_e_calibração(n) + (NRE + ferramentas + certificação) / n`

| Parcela | 1 protótipo | 10 | 100 | 1000 |
|---|---|---|---|---|
| Materiais eletrónicos | Preço unitário de distribuidor | Idem, escalões de 10 | Escalões de 100; PCB montada (PCBA) | Preço de contrato; PCBA em série |
| Mecânica (casco, tampas) | CNC unitário + anodização | CNC lote pequeno | CNC lote / extrusão de tubo + torneamento | Torneamento automático; considerar injeção para peças plásticas |
| Peças impressas | FDM interno | FDM interno | SLS/MJF externo | Injeção (molde amortizado) |
| Transdutor | Comprado (referência) | Comprado / PU próprio | PU próprio | PU próprio com molde e processo validado |
| Modem | ahoi (se disponível) | Idem | PHY própria integrada na PCB | PHY própria |
| Montagem | Horas de engenharia | Técnico | Instruções de trabalho | Linha com estações e jigs |
| Ensaio/calibração | Manual | Manual | Banco semiautomático | Banco automático (P, T, C, vácuo, acústico) |
| Desenvolvimento (NRE) | — | Amortizado nas 10 | Amortizado nas 100 | Amortizado nas 1000 |
| Certificação | — | — | Marcação CE (EMC; RED se houver rádio na garrafa Drift) | Idem + transporte de baterias |

## 2. Lista a cotar (V0.2)

1. BOM eletrónica em escalões 1/10/100/1000 (distribuidores autorizados).
2. Casco + 2 tampas em Al 6061-T6 com anodização dura (3 oficinas, lotes 1/10/100).
3. Transdutor de referência; cerâmica piezo + PU + molde para o transdutor próprio.
4. Células D Li-SOCl2 (lotes) e transporte de mercadorias perigosas.
5. Passa-cascos, O-rings, válvula.
6. Ensaios: hora de câmara de pressão, tanque acústico.
7. Certificação: laboratório acreditado (EMC).

## 3. Viabilidade de < 500 € por garrafa — análise qualitativa

* Referência verificada: o OpenMetBuoy declara 562 USD em peças (nov. 2021) [F] — instrumento comparável em
  complexidade eletrónica, **sem** modem acústico nem casco de pressão para 50 m.
* Os maiores custos esperados da ORLA são o **transdutor/modem acústico** e o **casco maquinado + anodização**;
  a eletrónica de controlo e os sensores essenciais são de baixo custo em série [E].
* Condições necessárias para < 500 € (a validar com cotações): PHY acústica integrada na PCB principal (sem modem
  separado), transdutor próprio em PU, casco de série (torneamento automático de tubo extrudido), sensores opcionais
  vendidos à parte, produção ≥ 100 unidades.
* Em quantidades de protótipo (1–10) o objetivo de 500 € **não** é realista [E].
