# 12 — Matriz de riscos técnicos (V0.1)

Probabilidade (P) e impacto (I) de 1 (baixo) a 5 (alto). Prioridade = P × I.

| ID | Risco | P | I | P×I | Mitigação | Responsável / gatilho |
|---|---|---|---|---|---|---|
| R-01 | Consumo real de emissão ≥ 4 W ou débito ≤ 100 bit/s → 6 meses a 5 min falha | 3 | 5 | **15** | Medir na PoC-2; controlo adaptativo de potência; compressão delta; 4 células D | Eletrónica / PoC-2 |
| R-02 | Modem ahoi indisponível ou licença incompatível com uso comercial | 3 | 4 | **12** | Contactar TUHH já; PHY própria em paralelo (simulação pronta) | Comunicações / imediato |
| R-03 | Multipercurso degrada PER em águas pouco profundas | 4 | 3 | **12** | FEC com decisão suave, diversidade, ensaio por local | Comunicações / PoC-3 |
| R-04 | Fuga de água pelas tampas ou passa-cascos | 2 | 5 | 10 | 2 O-rings, teste de vácuo, HR interna, sondas de fuga, ensaio hidrostático | Mecânica |
| R-05 | Células D não fornecem o pico de emissão (passivação, frio) | 3 | 3 | 9 | Supercondensador, ensaio E-EL-03, alternativa LSH20 | Eletrónica |
| R-06 | Custo do transdutor impede objetivo < 500 € | 4 | 3 | **12** | Transdutor PU próprio; produção em lote | Comunicações / V0.2 |
| R-07 | Biofouling inutiliza sensores ópticos/eletroquímicos antes de 6 meses | 4 | 3 | **12** | Essenciais robustos; opcionais com limpador; manutenção trimestral no mar | Sensores |
| R-08 | Corrosão galvânica do alumínio em água salgada | 3 | 3 | 9 | Anodização dura, ânodo, isolamento de fixações | Mecânica |
| R-09 | Deriva do RTC desfaz sincronização TDMA em apagões longos | 2 | 2 | 4 | Guarda em função do tempo desde o último beacon; RTC compensado | Firmware |
| R-10 | Impacto acústico / licenciamento no mar | 2 | 4 | 8 | Potência mínima, ciclo de trabalho < 1 %, avaliação por especialista, registo | Projeto |
| R-11 | Perda/roubo de garrafas e GW | 3 | 3 | 9 | Marcação, acelerómetro (alarme), posição registada, seguro | Operação |
| R-12 | Factos por verificar (fontes inacessíveis nesta sessão) afetam decisões | 3 | 3 | 9 | Completar verificação (docs/00) antes da V0.2 | Projeto / imediato |
| R-13 | Transporte de baterias de lítio (mercadorias perigosas) | 3 | 2 | 6 | Procedimentos UN3090/UN3091; envio sem baterias | Operação |
| R-14 | Fluência se se optar por casco polimérico | 2 | 4 | 8 | Alumínio na V0.1; polímeros só com cálculo de fluência e ensaio longo | Mecânica |
| R-15 | Licença GPL-3.0 contaminar firmware (código Cave Pearl) | 2 | 3 | 6 | Usar só como referência de conceitos; não copiar código | Software |
