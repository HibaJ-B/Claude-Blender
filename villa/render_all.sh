#!/bin/bash
# Final render pass: stills 1536x864 + 360 panoramas 3072x1536
PY=${PY:-python}
OUT=${1:-renders}
cd "$(dirname "$0")"
for r in g_grand_foyer g_formal_living g_formal_dining g_kitchen g_family_living f_master_bedroom f_master_bath f_master_closet f_family_room f_ensuite_bedroom b_home_theater b_games_lounge r_roof_terrace; do
  $PY render.py $r still 64 "$OUT" 0.8 2>&1 | grep RENDERED
done
for r in g_grand_foyer g_formal_living g_formal_dining g_kitchen g_family_living f_master_bedroom f_master_bath f_master_closet f_family_room f_ensuite_bedroom b_home_theater b_games_lounge r_roof_terrace; do
  $PY render.py $r pano 48 "$OUT" 0.75 2>&1 | grep RENDERED
done
echo ALLDONE
