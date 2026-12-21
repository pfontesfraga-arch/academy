# ADR-002 — Rede em estrela, TDMA com beacon, ACK cumulativo + seletivo

Estado: aceite (V0.1) · Data: 21-12-2026

**Contexto.** Canal acústico lento (≈ 200 bit/s), half-duplex, atraso de propagação de 0,67 s/km, energia limitada.

**Opções.** ALOHA puro; ALOHA com ACK imediato; polling pela GW; TDMA com beacon.

**Decisão.** TDMA coordenada por beacon da GW; ACK agregado no beacon seguinte; fila store-and-forward na garrafa.

**Evidência.** `sim/mac_sim.py`: ALOHA cai para 57 % com 40 nós a 5 min; TDMA mantém o teto do canal. PoC-0 (SIL):
* v1 (ACK apenas dos registos do último ciclo + emissão mesmo sem beacon), 1 nó, PER 10 %, apagão de 6 h:
  os registos esgotavam as tentativas durante o apagão (1 lacuna) e houve 48 duplicados.
* v1.5 (só com "não emitir sem beacon"): sem lacunas, mas os duplicados persistiam (66 com 1 nó).
* v2 (atual: ACK cumulativo + seletivo; **não emitir sem beacon do ciclo**; libertar da fila RAM registos esgotados,
  que ficam na flash): 0 lacunas e 0 duplicados com PER 20 % e 4 nós.

**Consequências.** Garrafas só escutam ~2–3 s por superciclo. A GW é ponto único de falha (mitigado pela flash da garrafa).
**Reverter se:** ensaios mostrarem que a perda de beacons é muito superior à de tramas DATA (assimetria) — nesse caso
permitir emissão "cega" com probabilidade limitada.
