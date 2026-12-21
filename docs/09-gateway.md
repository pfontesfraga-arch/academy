# 09 — ORLA Gateway (microboia)

## 1. Funções

1. Coordenar a rede acústica: emitir beacons (tempo, superciclo, ACKs), receber DATA/STATUS, deduplicar.
2. Guardar localmente tudo o que recebe (fila persistente) antes de enviar para terra.
3. Encaminhar para terra por LTE-M/NB-IoT (MQTT sobre TLS) ou LoRa (zonas sem rede celular).
4. Posição GNSS própria (deteção de arrasto da boia) e gestão remota (configuração, atualização de firmware).

## 2. Arquitetura

| Bloco | Proposta V0.1 | Notas |
|---|---|---|
| Controlador | ESP32-S3 | Wi-Fi apenas para manutenção à vista; sono entre superciclos |
| Modem acústico | Mesmo modem/PHY da garrafa; transdutor suspenso 2–5 m abaixo da boia | Desacoplar do movimento da boia (cabo com amortecedor) |
| Celular + GNSS | Quectel BG95-M3 [D] | PSM/eDRX para poupar energia; envio em lotes |
| LoRa (opção) | SX1262 [D] | Ligação a gateway LoRaWAN em terra ou ponto-a-ponto |
| Memória | microSD + flash interna | Fila MQTT persistente (dias de dados) |
| Energia | Painel solar + MPPT + Li-ion (ou LiFePO4) | Dimensionamento a fazer com dados de irradiância do local (PVGIS) e consumo medido |
| Casco | Boia de pequena dimensão com mastro para antenas e luz de sinalização | Regulamentação de sinalização marítima a confirmar por local |

## 3. Software da gateway

* Implementação de referência do protocolo: `gateway/orla_proto.py` (Frame, Beacon, registos, `AckTracker` com ACK
  cumulativo/seletivo e deteção de lacunas). Em produção pode correr em MicroPython/C no ESP32 ou num SBC.
* Ciclo: beacon → janela de receção por slot → validação/deduplicação → gravação → publicação MQTT em lote.
* Gestão remota: tópicos `orla/<instalação>/gw/<gw>/cmd` → comandos para a GW e, retransmitidos por CMD acústico, para as garrafas.

## 4. Orçamento energético da gateway

A fazer na V0.2 com consumos medidos. Termos dominantes esperados [H]: receção acústica contínua durante os slots,
emissão de beacons, modem celular em transmissão. Critério de projeto: 5 dias de autonomia sem sol.
