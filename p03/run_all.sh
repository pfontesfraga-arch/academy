#!/usr/bin/env bash
# ORLA P03 — regenera os resultados a partir de p03/p03_params.py (e de p02/p02_params.py, de onde herda).
# Uso: bash p03/run_all.sh [--render]   (requer python com numpy e cadquery; --render requer node + playwright)
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PYTHON:-python3}
RES=p03/docs/resultados
mkdir -p "$RES" p03/out
$PY p03/p03_voo.py > "$RES/p03_voo.md"
$PY p03/cad/orla_p03.py
if [[ "${1:-}" == "--render" ]]; then
  R=p02/cad/render                      # mesmo visualizador headless do P02.1
  (cd $R && [ -d node_modules/three ] || npm install --silent)
  cp p03/out/ORLA_P03_conceito.glb $R/
  (cd $R && (python3 -m http.server 8765 >/dev/null 2>&1 & echo $! > .srv.pid) && sleep 1 &&
   node shot.js '[["f=ORLA_P03_conceito.glb&az=35&el=14&zoom=2.5&wl=13&bg=%23ffffff","amarada.png"],
     ["f=ORLA_P03_conceito.glb&az=25&el=30&zoom=2.4&bg=%23ffffff","voo.png"]]';
   kill "$(cat .srv.pid)" 2>/dev/null || true; rm -f .srv.pid *.glb)
  cp $R/amarada.png p03/out/render_p03_amarada.png
  cp $R/voo.png p03/out/render_p03_voo.png
  rm -f $R/*.png $R/*.png.json
fi
echo "P03: resultados regenerados em $RES e p03/out"
