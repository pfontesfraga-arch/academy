#!/usr/bin/env bash
# ORLA P02.3 CARAVELA — regenera tudo a partir de p02_3/caravela_params.py (+ p02/p02_params.py).
# Uso: bash p02_3/run_all.sh [--render]   (python com build123d, numpy, matplotlib; --render: node + playwright)
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PYTHON:-python3}
RES=p02_3/docs/resultados
mkdir -p "$RES" p02_3/out
$PY p02_3/caravela_hidro.py --md > "$RES/caravela_hidro.md"          # hidrostática a partir do CAD
$PY p02_3/cad/caravela.py > "$RES/caravela_pecas.md"                 # CAD, STEP, GLB, STL, 3MF, cmf.json
$PY p02_3/cad/pack_print_caravela.py > /dev/null                     # zip de impressão + LEIA-ME
if [[ "${1:-}" == "--render" ]]; then
  R=p02_3/render
  [ -e $R/node_modules ] || ln -s ../../p02/cad/render/node_modules $R/node_modules
  cp p02_3/out/CARAVELA_conjunto.glb p02_3/out/CARAVELA_explodida.glb $R/
  (cd $R && (python3 -m http.server 8766 >/dev/null 2>&1 & echo $! > .srv.pid) && sleep 1 &&
   node shot.js '[["f=CARAVELA_conjunto.glb&az=35&el=14&zoom=2.6&edges=1","heroi.png"],
     ["f=CARAVELA_conjunto.glb&az=32&el=8&zoom=1.55&wl=234&dy=0.23&edges=1","linha_agua.png"],
     ["f=CARAVELA_conjunto.glb&az=20&el=50&zoom=1.45&wl=234&dy=0.25&edges=1","topo.png"],
     ["f=CARAVELA_explodida.glb&az=38&el=16&zoom=2.3&edges=1","explodida.png"],
     ["f=CARAVELA_conjunto.glb&az=215&el=12&zoom=2.6&edges=1&bg=light","estudio_claro.png"]]';
   kill "$(cat .srv.pid)" 2>/dev/null || true; rm -f .srv.pid *.glb)
  for v in heroi linha_agua topo explodida estudio_claro; do mv $R/$v.png p02_3/out/render_caravela_$v.png; done
  $PY p02_3/design_board.py                                         # prancha de design (renders + CMF + biomimética)
fi
$PY p02_3/pitch/export_pitch_data.py > /dev/null                   # dados e modelo do pitch interativo
echo "P02.3 CARAVELA: resultados em $RES, p02_3/out e p02_3/pitch"
