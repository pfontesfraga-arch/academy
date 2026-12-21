Pressão manométrica a 50 m: 0.503 MPa (5.03 bar) em água salgada; 0.490 MPa em água doce.
Pressão de ensaio recomendada (1.5× serviço): 0.754 MPa ≈ 75 m.

### Casco cilíndrico — encurvadura e tensão circunferencial

| Material | t (mm) | OD (mm) | P_cr tubo longo (MPa) | P_cr Windenburg (MPa) | SF encurvadura | σ_θ (MPa) | SF cedência | Veredicto |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Al 6061-T6 | 3.0 | 100 | 4.57 | 12.77 | 9.1 | 8.4 | 32.9 | OK |
| Al 6061-T6 | 4.0 | 100 | 11.19 | 26.75 | 22.2 | 6.3 | 43.9 | OK |
| PMMA (acrílico extrudido/fundido) | 5.0 | 100 | 1.01 | 2.13 | 2.0 | 5.0 | 13.9 | Marginal (fluência) |
| PMMA (acrílico extrudido/fundido) | 6.0 | 100 | 1.81 | 3.42 | 3.6 | 4.2 | 16.7 | Marginal (fluência) |
| PVC-U | 4.2 | 110 | 0.44 | 1.18 | 0.9 | 6.6 | 7.6 | Insuficiente |
| PVC-U | 6.6 | 110 | 1.82 | 3.81 | 3.6 | 4.2 | 11.9 | Marginal (fluência) |
| POM-C (acetal) | 6.0 | 100 | 1.66 | 3.15 | 3.3 | 4.2 | 15.5 | Marginal (fluência) |

Notas: P_cr de tubo longo é conservadora (ignora o reforço das tampas). Para polímeros, o módulo a longo prazo (fluência, 6 meses, água) pode ser 1/2–1/3 do valor instantâneo — aplicar o SF a esse módulo. Tubos PVC-U Ø110 (EN 1452) são um formato normalizado; Ø100 não é. Ovalização do tubo reduz P_cr — exigir tolerância.

### Tampas planas (Al 6061-T6, tensão admissível = cedência/3)

Raio livre a = 46 mm; espessura mínima apoiada 3.8 mm, encastrada 2.9 mm. Adotado: flange 10 mm + bujão 24 mm (dominado pelas ranhuras de O-ring e roscas dos passa-cascos, não pela pressão).

### Massa, volume e flutuabilidade (configuração base, casco Al 4 mm, tampas Al)

| Componente | Massa (kg) | z CG (mm) | Origem |
|---|---:|---:|---|
| Tubo Al 6061 Ø100×4×240 | 0.782 | 120 | E |
| Tampa inferior Al | 0.514 | 10 | E |
| Tampa superior Al | 0.514 | 230 | E |
| 2× célula D Li-SOCl2 | 0.200 | 51 | D: confirmar ~100 g |
| PCB principal + modem + suportes impressos | 0.250 | 140 | H |
| Transdutor encapsulado (gargalo) | 0.150 | 275 | H |
| Gaiola do gargalo (ASA impresso) | 0.060 | 275 | H |
| Sensores + guarda da cabeça | 0.150 | -25 | H |
| O-rings, parafusos, dessecante, passa-cascos | 0.100 | 120 | H |
| **Total** | **2.720** | **121** | |

- Água salgada: impulsão 2.185 kg-f, peso aparente +0.535 kg (afunda).
- Água doce: impulsão 2.132 kg-f, peso aparente +0.588 kg (afunda).
- Volume exterior deslocado: 2.13 L; volume interior livre ≈ 1.28 L.

### Requisitos de lastro / flutuação por modo

- **Bottom**: peso aparente alvo ≥ 5 kg (corrente 0.5 m/s, coef. atrito 0.5, área frontal 0.035 m² → arrasto ≈ 4.5 N; força de atrito necessária ≈ 0.9 kg). Lastro em aço (ρ 7850): 5.1 kg de massa seca; em betão (ρ 2400): 7.8 kg.
- **Drift**: colar com 1.3 L de espuma (ρ 200 kg/m³ [H]) para 0.5 kg de reserva; um anel Ø200/Ø100 mm teria altura ≈ 53 mm.
- **Drift — estabilidade (aprox.)**: KB ≈ 185 mm, BM ≈ 27 mm, KG ≈ 173 mm → GM ≈ +39 mm (estável). Baterias na base e lastro inferior aumentam GM.
- **Column**: garrafa ligeiramente negativa (+0.53 kg) presa à linha de amarração por abraçadeiras; flutuabilidade da linha assegurada por boia subsuperficial dimensionada para o conjunto.
