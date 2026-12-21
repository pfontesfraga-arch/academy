# ORLA P02.1 — pitch interativo

Página única (`index.html`) para apresentar o P02.1: modelo 3D, simulador de energia, configurador de custo,
estabilidade e plano de ensaios. Todos os números vêm de `data.json`, gerado a partir dos cálculos do projeto.

```bash
python p02/pitch/export_pitch_data.py      # gera data.json e modelo_p02_1.json (depois de p02/run_all.sh)
cd p02/pitch && python -m http.server 8000 # abrir http://localhost:8000
```

`assets/` é uma ligação para `../out` (renders). O three.js 0.170.0 é carregado do jsDelivr.
