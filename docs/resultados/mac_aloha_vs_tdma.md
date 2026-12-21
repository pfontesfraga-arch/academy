Tempo de ar DATA = 1.69 s, BEACON = 1.41 s (200 bit/s, preâmbulo 0.25 s [H]); PER de canal = 10% [H]; alcance máx. 1000 m; deriva RTC 5 ppm [H]

| Nós | Período (min) | ALOHA entrega | TDMA entrega | Slot TDMA (s) | Ocupação TDMA |
|---:|---:|---:|---:|---:|---:|
| 2 | 5 | 88.6% | 90.5% | 2.46 | 2.1% |
| 2 | 15 | 89.6% | 90.2% | 2.47 | 0.7% |
| 2 | 30 | 90.1% | 90.1% | 2.47 | 0.4% |
| 2 | 60 | 89.9% | 89.9% | 2.49 | 0.2% |
| 5 | 5 | 86.2% | 90.1% | 2.46 | 4.6% |
| 5 | 15 | 88.4% | 90.3% | 2.47 | 1.5% |
| 5 | 30 | 89.4% | 89.7% | 2.47 | 0.8% |
| 5 | 60 | 89.6% | 89.9% | 2.49 | 0.4% |
| 10 | 5 | 81.9% | 90.1% | 2.46 | 8.7% |
| 10 | 15 | 87.1% | 89.9% | 2.47 | 2.9% |
| 10 | 30 | 88.7% | 89.9% | 2.47 | 1.5% |
| 10 | 60 | 89.5% | 89.8% | 2.49 | 0.7% |
| 20 | 5 | 72.1% | 89.8% | 2.46 | 16.9% |
| 20 | 15 | 84.3% | 89.9% | 2.47 | 5.6% |
| 20 | 30 | 87.2% | 90.0% | 2.47 | 2.8% |
| 20 | 60 | 88.4% | 90.1% | 2.49 | 1.4% |
| 40 | 5 | 57.9% | 90.2% | 2.46 | 33.3% |
| 40 | 15 | 77.0% | 89.8% | 2.47 | 11.1% |
| 40 | 30 | 83.7% | 90.0% | 2.47 | 5.6% |
| 40 | 60 | 86.5% | 90.3% | 2.49 | 2.8% |

Leitura: com PER de canal 10%, o teto de entrega numa tentativa é 90%. A TDMA elimina colisões; o ALOHA degrada com N·tempo_de_ar/período. As perdas residuais recuperam-se por retransmissão a partir da fila store-and-forward (ACK agregado no beacon).

Entrega acumulada com retransmissão em ciclos seguintes (PER 10%, TDMA): 1 tentativa(s): 90.0000%, 2 tentativa(s): 99.0000%, 3 tentativa(s): 99.9000%, 4 tentativa(s): 99.9900%
