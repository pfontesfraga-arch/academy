# 10 — Arquitetura de software e dashboard

## 1. Componentes (todos open source)

```mermaid
flowchart LR
  GW["Gateways ORLA"] -- "MQTT/TLS" --> MQ["Eclipse Mosquitto"]
  MQ --> ING["Serviço de ingestão (Python)<br/>valida, deduplica, converte unidades"]
  ING --> DB[("PostgreSQL + TimescaleDB")]
  DB --> API["API REST (FastAPI)<br/>OpenAPI, tokens por instalação"]
  API --> UI["Dashboard web<br/>mapa (Leaflet + OSM), gráficos, alertas"]
  ING --> AL["Motor de alertas"] --> NOT["E-mail / push"]
  API --> EXP["Exportação CSV / NetCDF (CF) / relatório PDF"]
```

## 2. Tópicos MQTT

| Tópico | Conteúdo |
|---|---|
| `orla/<inst>/gw/<gw>/up/raw` | Tramas ORLA em hex + metadados (SNR, hora de receção) — arquivo bruto |
| `orla/<inst>/node/<id>/data` | Registos descodificados (JSON, unidades SI) |
| `orla/<inst>/node/<id>/status` | Diagnóstico da garrafa |
| `orla/<inst>/gw/<gw>/status` | Bateria, GNSS, temperatura, fila, ligação |
| `orla/<inst>/gw/<gw>/cmd` | Comandos (QoS 1, retidos até confirmação) |

O arquivo bruto permite reprocessar tudo se a descodificação mudar (versão do protocolo na trama).

## 3. Modelo de dados (mínimo)

* `installation(id, nome, local, modo, data_instalação, responsável)`
* `device(id, número_série, tipo, firmware, calibrações[])`
* `deployment(device_id, installation_id, início, fim, profundidade, lat, lon)`
* `measurement(time, device_id, seq, variável, valor, flag_qc)` — hipertabela TimescaleDB
* `event(time, device_id, tipo, severidade, detalhe)` — fugas, bateria, perda de comunicação

## 4. Funcionalidades do dashboard

Mapa de dispositivos e gateways; séries temporais por variável e profundidade; estado operacional (último contacto,
fila, HR interna, bateria e autonomia prevista); alertas configuráveis (limiares, ausência de dados, fuga); exportação
CSV/NetCDF; relatórios por instalação (PDF); API documentada (OpenAPI).

## 5. Operação sem comunicação

A resiliência é feita em três níveis: flash da garrafa (meses) → fila persistente da GW (dias) → fila MQTT
persistente/QoS 1 até ao broker. A deduplicação por (dispositivo, seq absoluto) garante que reenvios não duplicam dados.
Implementação do backend: V0.3 (roadmap).
