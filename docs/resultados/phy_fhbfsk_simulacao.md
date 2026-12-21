Débito útil ≈ 229 bit/s (400 baud, Hamming 7/4); 150 tramas por ponto; PER = fração de tramas rejeitadas pelo CRC.

| Caso | Eb/N0 6 dB | Eb/N0 8 dB | Eb/N0 10 dB | Eb/N0 12 dB | Eb/N0 14 dB | Eb/N0 16 dB | Eb/N0 20 dB |
|---|---:|---:|---:|---:|---:|---:|---:|
| AWGN, sem saltos | 100.0% | 100.0% | 59.3% | 4.7% | 0.0% | 0.0% | 0.0% |
| Multipercurso, sem saltos (H=1) | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 94.7% | 85.3% |
| Multipercurso, FH H=4 | 100.0% | 100.0% | 100.0% | 100.0% | 88.0% | 32.7% | 0.7% |
| Multipercurso, FH H=16 | 100.0% | 100.0% | 100.0% | 100.0% | 92.7% | 56.7% | 3.3% |
| Multipercurso, FH H=16 + guarda 5 ms (~76 bit/s) | 100.0% | 100.0% | 100.0% | 99.3% | 85.3% | 33.3% | 0.7% |

Trama de teste: 28 B; duração no ar sem guarda ≈ 1.00 s, com guarda 5 ms ≈ 2.96 s.
