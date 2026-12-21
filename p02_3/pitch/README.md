# ORLA P02.3 CARAVELA — pitch interativo

Página de lançamento (`index.html`) do redesenho CARAVELA:
* cena acima e abaixo de água;
* o produto em duas metades (à tona / por baixo);
* a inspiração (caravela-portuguesa + caravela) ligada às peças do modelo;
* explorador 3D (rodar, explodir, librés Caravela / Sinal / Grafite, clicar nas peças);
* engenharia (GZ, ganhos e custos face ao P02.1);
* especificações, estado dos ensaios e pedidos.

Todos os números vêm de `data.json`, gerado a partir dos resultados do projeto (`docs/resultados/caravela_*.md`), dos
parâmetros, do CAD e do documento de design.

```bash
python p02_3/pitch/export_pitch_data.py      # gera data.json e modelo_caravela.json (também corre no fim de p02_3/run_all.sh)
cd p02_3/pitch && python -m http.server 8000 # abrir http://localhost:8000
```

`assets/` liga a `../out` (renders do CARAVELA). O three.js 0.170.0 é carregado do jsDelivr. `modelo_caravela.json`
(glTF + binário em base64) não é versionado: gera-se do GLB.
