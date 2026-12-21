# 01 — Arquitetura do sistema ORLA V0.1

Versão 0.1 · 21-12-2026 · Estado: proposta de arquitetura, sem hardware construído.

## 1. Requisitos de partida e resposta V0.1

| ID | Requisito (caderno de encargos) | Resposta V0.1 | Como se verifica | Estado |
|---|---|---|---|---|
| RQ-01 | Formato garrafa, ~Ø100 × 350 mm | Núcleo Ø100 × 350 mm (CAD) | Modelo CAD [C] | ✅ por projeto |
| RQ-02 | Profundidade de serviço 50 m | Casco Al 6061-T6 Ø100×4; SF encurvadura 22 (cálculo) | Ensaio hidrostático a 75 m (1,5×) | 🔜 ensaio |
| RQ-03 | Autonomia 6 meses | Cumpre em todos os períodos com 2× Li-SOCl2 D no modelo; Li-ion 1S6P falha a 5 min | Medição de consumo por estado + ensaio de longa duração | 🟡 [E] |
| RQ-04 | Bateria substituível/recarregável | Pack amovível em berço; variante primária e recarregável | Ensaio de montagem/desmontagem | 🟡 |
| RQ-05 | Sensores modulares | Cabeça de sensores com 4 passa-cascos M10 + barramento I²C/UART isolado | Protótipo | 🔜 |
| RQ-06 | Armazenamento interno | Flash NOR 16 MB (log circular) + microSD opcional | Ensaio | 🔜 |
| RQ-07 | Comunicação acústica para gateway própria | ORLA-AP v0.1 sobre modem (ahoi como referência / PHY própria FH-BFSK) | PoC-0 software ✅, PoC-1 tanque 🔜 | 🟡 |
| RQ-08 | Água doce e salgada | Materiais anodizados + ânodo; balanço de ligação para ambos | Ensaios em lago e no mar | 🔜 |
| RQ-09 | Três modos (Bottom/Column/Drift) | Acessórios intercambiáveis modelados em CAD | Ensaios de campo | 🟡 |
| RQ-10 | Múltiplas garrafas, uma gateway | TDMA coordenada por beacon; até ~120 nós a 5 min (cálculo) | Simulação ✅; campo 🔜 | 🟡 |
| RQ-11 | Continua a registar sem comunicação | Registo local primeiro, envio depois (store-and-forward); demonstrado em SIL com apagão de 6 h | PoC-0 ✅ | ✅ em simulação |
| RQ-12 | Preferência open source | Ver docs/13 | — | 🟡 |

## 2. Visão de conjunto

```mermaid
flowchart LR
  subgraph Agua["Debaixo de água"]
    B1["ORLA #1<br/>Bottom"]:::n
    B2["ORLA #2<br/>Column"]:::n
    B3["ORLA #N"]:::n
  end
  subgraph Boia["ORLA Gateway (microboia)"]
    H["Transdutor acústico<br/>submerso"] --> GM["Modem + MCU GW<br/>agenda TDMA, ACK"]
    GM --> ST["Memória local<br/>(fila MQTT)"]
    GM --> RF["LTE-M/NB-IoT<br/>ou LoRa"]
    SOL["Painel solar + MPPT<br/>+ bateria"] --> GM
    GN["GNSS"] --> GM
  end
  B1 <-- "ORLA-AP<br/>acústico" --> H
  B2 <-- " " --> H
  B3 <-- " " --> H
  RF --> BR["Broker MQTT<br/>(Eclipse Mosquitto)"]
  BR --> ING["Ingestão + validação"] --> DB[("Base de dados<br/>séries temporais")]
  DB --> API["API REST"] --> DASH["Dashboard<br/>mapa, histórico, alertas"]
  D["ORLA Drift<br/>(superfície)"] -- "LoRa + GNSS" --> RF2["Gateway LoRa / GW"] --> BR
  classDef n fill:#cfe3f5,stroke:#333
```

Princípios:

1. **Registar primeiro, transmitir depois.** Cada medição é gravada na flash da garrafa antes de entrar na
   fila de envio; a comunicação é oportunista e confirmada (ACK cumulativo + seletivo).
2. **Protocolo independente da camada física.** A ORLA-AP (docs/04) funciona sobre o modem ahoi, sobre uma
   PHY própria ou, em bancada, sobre UART; isto permite começar com hardware de referência e baixar o custo depois.
3. **A gateway coordena; as garrafas obedecem.** Beacon periódico com tempo, parâmetros do superciclo e ACKs:
   as garrafas só ouvem o beacon e transmitem no seu slot, ficando a dormir o resto do tempo.
4. **Mecânica modular por interfaces normalizadas.** Um casco, duas tampas com o mesmo padrão de furação
   (6× M4 a Ø88) e passa-cascos M10; os módulos exteriores (gargalo, cabeça, lastro, abraçadeiras, colar)
   aparafusam-se a essas interfaces.

## 3. A garrafa: decomposição em módulos

| Módulo | Função | Material / tecnologia | Interface |
|---|---|---|---|
| Gargalo acústico | Protege o transdutor, transparência acústica (janelas) | Impresso ASA/PETG (não estrutural à pressão) | 6× M4 na tampa superior; transdutor por passa-cascos M10 central |
| Gargalo GNSS (Drift) | Cúpula radiotransparente: GNSS, LoRa, farol de recuperação | Impresso + resina; eletrónica em câmara própria | Mesmo padrão 6× M4 |
| Tampa superior | Vedação (2 O-rings radiais), passa-cascos do transdutor e válvula de vácuo | Al 6061-T6 anodizado duro | Bujão Ø91,8 no tubo; 4 parafusos radiais M4 de retenção |
| Câmara estanque | Eletrónica, modem, bateria, dessecante | Tubo Al 6061-T6 Ø100×4×240 | — |
| Compartimento de bateria | Berço amovível para 2 células D (ou pack Li-ion) | Berço impresso PETG; ligação por conector com chave | Desliza no tubo; o berço transporta também a PCB |
| Tampa inferior | Vedação, 4 passa-cascos M10 para sensores | Al 6061-T6 anodizado duro | Idêntica à superior (mesma peça base) |
| Cabeça de sensores | Guarda mecânica dos sensores, suporte anti-incrustante | Impressa ASA + rede de cobre opcional | 6× M4 na tampa inferior |
| Base de lastro (Bottom) | Assentamento no fundo, peso aparente ≥ 5 kg | Aço galvanizado ou betão; berço impresso | Encaixe na cabeça de sensores |
| Abraçadeiras (Column) | Fixação a cabo de amarração | POM ou impressas | Bipartidas, canal para cabo Ø10 + manilha |
| Colar de flutuação (Drift) | Reserva de flutuabilidade e estabilidade vertical | Espuma de células fechadas (PVC reticulado/sintática) | Abraça o tubo junto ao topo |

Cotas e cálculos: docs/07. Ficheiros: `cad/out/`.

## 4. Modos operacionais

| | ORLA Bottom | ORLA Column | ORLA Drift |
|---|---|---|---|
| Posição | Vertical no fundo, gargalo para cima | Presa a linha de amarração a profundidade escolhida | Vertical à superfície, cúpula fora de água |
| Acessórios | Base de lastro (≈ 5,3 kg aço / 8 kg betão [C]) + cabo de recuperação com boia | 2 abraçadeiras + linha + boia subsuperficial + poita | Colar de espuma (≈ 1,1 L [C]) + gargalo GNSS/LoRa + farol |
| Comunicação | Acústica para a GW | Acústica para a GW | LoRa (alcance de linha de vista) ou armazenamento + recuperação; Iridium como opção futura (custo) |
| Posição | Registada na instalação | Registada na instalação | GNSS periódico |
| Recuperação | Cabo + boia de marcação; libertador acústico como opção | Pela amarração | Posição GNSS + farol LED + LoRa |
| Particularidades | Sedimento: cabeça a ≥ 120 mm do fundo | Inclinação medida pelo acelerómetro | Sem acústica: o GNSS não funciona submerso (ADR-008) |

## 5. Eletrónica (resumo — detalhe em docs/08)

```mermaid
flowchart TB
  BAT["Bateria<br/>2× Li-SOCl2 D ou Li-ion"] --> PROT["Proteção: fusível, polaridade,<br/>monitor de bateria (BQ35100 [D])"]
  PROT --> BB["Buck-boost 3,3 V<br/>(classe TPS63900 [D])"]
  PROT --> SC["Supercondensador + limitador<br/>(picos de emissão)"] --> PA["Amplificador de emissão"]
  BB --> MCU["STM32L4 (ADR-001)"]
  MCU <--> FL["Flash NOR 16 MB"]
  MCU <--> RTC["RTC compensado"]
  MCU <--> SEN["I²C: pressão MS5837-30BA, T TSYS01,<br/>HR/T SHT40, acel. LIS2DW12"]
  MCU <--> OPT["Barramento de sensores opcionais<br/>(isolado, comutado)"]
  MCU <--> MOD["Modem acústico<br/>(ahoi [H] ou PHY própria)"]
  PA --> TR["Transdutor"]
  TR --> LNA["Pré-amplificador RX"] --> MOD
  LEAK["Sonda de fuga ×2"] --> MCU
```

## 6. Firmware da garrafa (estados)

```mermaid
stateDiagram-v2
  [*] --> Arranque
  Arranque --> Diagnóstico: autoteste (bateria, fuga, HR, sensores, flash)
  Diagnóstico --> Sono
  Sono --> Amostragem: alarme RTC (período de amostragem)
  Amostragem --> Sono: grava na flash + fila
  Sono --> EscutaBeacon: início do superciclo
  EscutaBeacon --> Emissão: beacon recebido e slot próprio
  EscutaBeacon --> Sono: beacon perdido (não emite; volante de tempo)
  Emissão --> Sono: registos pendentes por ordem, dentro do slot
  Sono --> Alarme: fuga / HR alta / bateria crítica
  Alarme --> Sono: envia STATUS prioritário, reduz atividade
```

Implementado e testado em PC: `firmware/app/orla_node.c` (lógica portável) e `sim/poc_two_devices.py`.

## 7. Comunicações (resumo — detalhe em docs/04 e docs/05)

* Topologia em estrela, gateway única, half-duplex acústico.
* MAC: TDMA coordenada por beacon (superciclo configurável, slot por nó, janelas de contenção para adesão em v0.2).
* Integridade: CRC-16/CCITT por trama; FEC na camada física.
* Fiabilidade: fila store-and-forward na garrafa, ACK cumulativo + seletivo no beacon, deduplicação na GW.
* Fauna: potência de emissão adaptativa (a margem calculada a < 500 m é > 30 dB, docs/04 §2), ciclo de trabalho < 1 %.

## 8. Questões em aberto (a fechar em V0.2)

1. Disponibilidade, preço e licença do hardware/firmware do modem ahoi (fontes TUHH inacessíveis nesta sessão).
2. Transdutor de baixo custo: comprar vs. construir (anel piezocerâmico encapsulado em poliuretano).
3. Medição real de consumo (TX/RX) do modem escolhido: domina o orçamento energético (≥ 80 %).
4. Política de biofouling por sensor e intervalo de manutenção realista.
5. Comunicação do modo Drift fora de alcance LoRa (Iridium SBD vs. só registo + recuperação).
