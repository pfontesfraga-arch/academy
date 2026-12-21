#!/usr/bin/env bash
# ORLA P02.1 — regenera TODOS os resultados a partir de p02/p02_params.py (ordem importa).
# Uso: bash p02/run_all.sh [--render]     (requer python com numpy, matplotlib, cadquery; --render requer node + playwright)
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PYTHON:-python3}
RES=p02/docs/resultados
mkdir -p "$RES" p02/out
make -s -C firmware test navlib
$PY p02/p02_naval.py --md --estudo > "$RES/p02_1_naval.md"
$PY p02/cad/orla_p02_1.py > "$RES/p02_1_cad_pecas.md"
$PY p02/cad/drawing_p02_1.py
$PY p02/hardware/bom_p02_1.py > "$RES/p02_1_bom.md"
$PY p02/cad/pack_print_p02_1.py > /dev/null   # zip das peças impressas (STL + STEP + LEIA-ME)
(cd p02 && $PY p02_station_keeping.py > docs/resultados/p02_1_station_keeping.md)
$PY p02/pitch/export_pitch_data.py   # dados e modelo 3D do pitch interativo (p02/pitch)
if [[ "${1:-}" == "--render" ]]; then
  R=p02/cad/render
  (cd $R && [ -d node_modules/three ] || npm install --silent)
  cp p02/out/ORLA_P02_1_conjunto.glb p02/out/ORLA_P02_1_explodida.glb $R/
  (cd $R && (python3 -m http.server 8765 >/dev/null 2>&1 & echo $! > .srv.pid) && sleep 1 &&
   node shot.js '[["f=ORLA_P02_1_explodida.glb&az=40&el=18&zoom=2.2&bg=%23ffffff","expl.png"],
     ["f=ORLA_P02_1_conjunto.glb&az=38&el=14&zoom=2.3&wl=234&bg=%23ffffff","iso_wl.png"],
     ["f=ORLA_P02_1_conjunto.glb&az=20&el=55&zoom=2.0&bg=%23ffffff","top.png"],
     ["f=ORLA_P02_1_conjunto.glb&az=-145&el=25&zoom=2.3&bg=%23ffffff","rear.png"]]';
   kill "$(cat .srv.pid)" 2>/dev/null || true; rm -f .srv.pid *.glb)
  $PY p02/cad/exploded_sheet_p02_1.py $R/expl.png $R/expl.png.json
  cp $R/iso_wl.png p02/out/render_p02_1_linha_agua.png
  cp $R/top.png p02/out/render_p02_1_tampa_solar.png
  cp $R/rear.png p02/out/render_p02_1_re.png
  rm -f $R/*.png $R/*.png.json
fi
echo "P02.1: resultados regenerados em $RES e p02/out"
