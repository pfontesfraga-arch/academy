# 13 — Análise de licenças e propriedade intelectual

**Não é aconselhamento jurídico.** Antes da comercialização, validar com advogado de PI.

## 1. Projetos de referência

| Projeto | O que foi verificado [F] | Licença | Uso comercial | Como a ORLA o usa |
|---|---|---|---|---|
| OpenCTD (OceanographyforEveryone/OpenCTD) | LICENSE.md: "The MIT License (MIT)", © 2015 Oceanography for Everyone; README: "software … no restrictions on use" | MIT (software). **Hardware: licença não declarada** | Software: sim, mantendo o aviso de copyright. Hardware: não assumir direitos — pedir esclarecimento | Referência de conceitos (calibração de condutividade, encapsulamento); sem cópia de desenhos |
| Cave Pearl Project (EKMallon/…_LEGACY_codebuilds) | LICENSE: GNU GPL v3 | GPL-3.0 (código) | Sim, mas firmware derivado tem de ser distribuído sob GPL-3.0 com código-fonte | **Só como referência** (técnicas de baixo consumo); não copiar código para o firmware Apache-2.0 (R-15) |
| OpenMetBuoy-v2021a (jerabaul29) | LICENSE: MIT; README: "All materials on this repo are released under the MIT license, unless explicitly stated otherwise" | MIT (inclui hardware) | Sim, com aviso de copyright | Referência para o modo Drift (GNSS, baterias LSH20, custo de peças) |
| ahoi — pylib (fork eclipse95/ahoi-pylib da TUHH) | LICENSE: BSD 3-Clause, "Copyright (c) 2019, smartport / public / ahoi" | BSD-3-Clause (biblioteca Python) | Sim, com aviso e sem usar o nome para promoção | Pode ser usada na GW/ferramentas de ensaio |
| ahoi — hardware e firmware do modem | **Não verificado** (sites TUHH inacessíveis nesta sessão) | Desconhecida | **Desconhecido — bloqueante para produto** | Usar só em PoC até confirmação escrita da TUHH |
| Blue Robotics — modelos CAD | **Não verificado** | Desconhecida | Não assumir | A ORLA tem casco próprio (não copia desenhos); componentes comprados podem ser usados como peças |
| JANUS (norma NATO ANEP-87) e jahoi (EchoJ31416/jahoi, MIT, segundo a API do GitHub) | Licença MIT do jahoi indicada nos metadados do GitHub; norma não lida | — | A verificar | Opção futura de interoperabilidade acústica |
| KiCad, FreeCAD, CadQuery | Ferramentas | GPL/LGPL/Apache (ferramentas) | Os ficheiros produzidos pertencem ao autor; não são contaminados pela licença da ferramenta | Ferramentas de projeto |
| Eclipse Mosquitto | Não lido nesta sessão | EPL-2.0/EDL-1.0 [D] | Sim | Broker |
| STM32Cube HAL / Zephyr | Não lido | BSD-3 / Apache-2.0 [D] | Sim | Firmware |

## 2. Licenças propostas para a ORLA (ADR-009 — decisão do titular)

| Artefacto | Licença proposta | Porquê |
|---|---|---|
| Hardware (CAD, KiCad, BOM) | CERN-OHL-W-2.0 | Recíproca fraca: melhorias ao design voltam à comunidade, mas permite combinar com módulos proprietários |
| Firmware, gateway, backend | Apache-2.0 | Permissiva, com concessão explícita de patentes; compatível com MIT/BSD dos projetos de referência |
| Documentação | CC BY 4.0 | |
| Marca "ORLA" | Não licenciada | Verificar disponibilidade e registar (EUIPO/INPI) antes do lançamento comercial |

Alternativa de negócio: núcleo aberto (protocolo, firmware, mecânica) + serviços/plataforma comercial. Uma licença
aberta não impede vender o produto, mas impede o exclusivo sobre o desenho: a vantagem competitiva fica na marca,
qualidade de fabrico, calibração, suporte e plataforma.

## 3. Ações

1. Obter da TUHH a licença do hardware/firmware do ahoi e condições comerciais (bloqueante para o caminho ahoi).
2. Confirmar os termos dos modelos Blue Robotics (se forem usados como referência de interface).
3. Pesquisa de anterioridade/patentes para modems acústicos de baixo custo e para o formato modular antes de V1.0.
4. Ficheiro `NOTICE` com atribuições MIT/BSD se for incorporado código de terceiros.
