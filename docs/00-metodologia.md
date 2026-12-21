# 00 — Metodologia, convenções e controlo de versões

## Etiquetas de confiança (obrigatórias em todos os documentos)

| Etiqueta | Significado | Exemplo |
|---|---|---|
| **[F]** | Facto verificado nesta sessão, com fonte citada | Licença MIT do OpenMetBuoy (LICENSE do repositório) |
| **[D]** | Valor típico de datasheet, conhecido da equipa mas **não reverificado** na revisão em uso | Corrente Stop2 do STM32L4 |
| **[H]** | Hipótese de projeto, a medir no protótipo | Potência de emissão 2 W |
| **[E]** | Estimativa calculada a partir de [D]/[H] | Autonomia de 310 dias |
| **[C]** | Cálculo determinístico (fórmula + parâmetros declarados) | Pressão a 50 m = 0,503 MPa |

Regras:

1. Nenhum preço, referência ou resultado de ensaio é apresentado como facto sem fonte.
   Os preços ficam "por cotar" até haver orçamento escrito de fornecedor.
2. Resultados de simulação são sempre identificados como simulação, com as suas limitações.
3. Cada número do orçamento energético e dos cálculos mecânicos é produzido por um script versionado
   (`tools/`, `sim/`); os documentos citam a saída em `docs/resultados/`.
4. Decisões técnicas relevantes têm um registo ADR em `docs/decisoes/` (contexto, opções, decisão,
   consequências, critério de reversão).

## Fontes consultadas nesta sessão (21-12-2026)

| Fonte | Lida? | O que foi confirmado |
|---|---|---|
| github.com/OceanographyforEveryone/OpenCTD (README, LICENSE.md) | Sim | Software MIT; "Arduino-based microcontroller"; Adalogger Feather M0; bateria LiPo 3,7 V. Licença do hardware não declarada |
| github.com/EKMallon/The_Cave_Pearl_Project_LEGACY_codebuilds (README, LICENSE) | Sim | Código GPL-3.0; registador com sono de 0,25 mA citado no README |
| github.com/jerabaul29/OpenMetBuoy-v2021a (README, LICENSE) | Sim | MIT para "todos os materiais"; Apollo3; células SAFT LSH20; custo de peças 562 USD (nov. 2021); autonomia 4,6 meses com GPS + ondas |
| github.com/eclipse95/ahoi-pylib (fork da pylib ahoi da TUHH) | Sim | BSD-3-Clause, "Copyright (c) 2019, smartport / public / ahoi" |
| tuhh.de / collaborating.tuhh.de (ahoi) | **Não** (DNS bloqueado na rede desta sessão) | Banda, débito, alcance, consumo, transdutor, licença do hardware/firmware **por verificar** |
| thecavepearlproject.org | **Não** | — |
| bluerobotics.com | **Não** | Termos dos modelos CAD e profundidades nominais **por verificar** |

Ação: autorizar estes domínios na rede do ambiente (ou consulta manual) e completar a verificação (risco R-12).

## Controlo de versões

* Git, ramo por funcionalidade, mensagens de commit descritivas; tags `v0.1`, `v0.2`, …
* Versão de protocolo codificada na própria trama (2 bits); alterações incompatíveis incrementam-na.
* Ficheiros CAD gerados por script a partir de `cad/orla_params.py` (fonte única de cotas).
* Saídas geradas (`cad/out`, `docs/resultados`) versionadas para consulta sem ferramentas, e
  regeneráveis com os comandos do README.
