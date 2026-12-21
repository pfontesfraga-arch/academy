# ORLA P02.2 GYRINUS — pitch interativo

Página única (`index.html`) para apresentar o redesenho GYRINUS: modelo 3D (rodar, explodir, cor grafite/nevoeiro,
clicar nas peças), biomimética ligada às peças do modelo, princípios e CMF, comparação P02.1 → P02.2, curva GZ,
massas, as 14 peças impressas, riscos e ensaios. Todos os números vêm de `data.json`, gerado a partir dos resultados
do projeto (`docs/resultados/gyrinus_*.md`), dos parâmetros, do CAD e do documento de design.

```bash
python p02_2/pitch/export_pitch_data.py      # gera data.json e modelo_gyrinus.json (também corre no fim de p02_2/run_all.sh)
cd p02_2/pitch && python -m http.server 8000 # abrir http://localhost:8000
```

`assets/` liga a `../out` (renders do GYRINUS) e `p021/` a `../../p02/out` (render do P02.1). O three.js 0.170.0 é
carregado do jsDelivr. `modelo_gyrinus.json` (glTF + binário em base64) não é versionado: gera-se do GLB.
