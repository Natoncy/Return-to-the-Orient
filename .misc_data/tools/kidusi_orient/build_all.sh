#!/usr/bin/env bash
# One pass after an edit of build.py / extras.json, without the slow texture step (run build.py without --notex for that).
#   bash build_all.sh "<mod root>" <work dir>     work dir: van/gamedata.xml, van/objects.json, van/guidmap.json, va/<guid>.xml
set -e -o pipefail
M="$1"; T="$2"; K="$M/.misc_data/tools/kidusi_orient"
python "$K/build.py" "$M" "$T/va" --notex | grep -E '!!|assets,|not adapted|->' || true
python "$K/ground.py" "$T/van/rd3d.xml"
[ -f "$K/out/tops.json" ] || node "$K/tops.js" "$M" "$T/van/objects.json" "$T/van/guidmap.json" "$K/out/tops.json"
python "$K/reskin_terrain.py" "$M" "$T/van/rd3d.xml" "$T/rd3d.xml" | grep -v "kept terrain" &
RESKIN=$!
python - "$T" "$K" <<'P'
import json, sys
T, K = sys.argv[1:]
g = json.load(open(T + '/van/guidmap.json')); new = json.load(open(K + '/out/guidmap.json'))
R = ('120297', '128315', '123380')
json.dump({k: g[k] for k in R}, open(K + '/out/old_variations.json', 'w'), indent=1)
l = sorted({c for k in R for c in g[k]} | {c for k in ('1404008290', '1404008291', '1404008292', '1404008296', '1404008201') for c in new[k]})
json.dump(l, open(K + '/out/bbox_list.json', 'w'), indent=1)
g.update(new); g['1404008913'] = g['100689']
json.dump(g, open(T + '/map_all.json', 'w'))
P
node "$K/bbox.js" "$M" "$K/out/bbox_list.json" "$K/out/bbox.json" | grep boxes
python "$K/fit.py" "$T/van/objects.json"
python "$K/patch_island.py" "$T/van/gamedata.xml" "$T/gamedata.xml" | grep -E 'deleted|fitted|owner|new objects|group refs|rigid|adapted|changed'
python "$K/objects.py" "$T/gamedata.xml" "$T/new_objects.json"
wait $RESKIN
# how well each placed model survives being turned instead of mirrored (pack.ps1 / mirror_island.py)
python - "$T" <<'P'
import json, sys
T = sys.argv[1]
o, g = json.load(open(T + '/new_objects.json')), json.load(open(T + '/map_all.json'))
l = sorted({g[str(x['guid'])][x['var']] for x in o if x['var'] < len(g.get(str(x['guid']), []))})
open(T + '/sym_list.txt', 'w', newline='\n').write('\n'.join(l))
P
S=""
for k in 0 1 2 3; do node "$K/symmetry.js" "$M" "$T/sym_list.txt" "$T/extra" "$T/sym_" 4 $k & S="$S $!"; done
wait $S
python - "$T" "$K" <<'P'
import json, sys
T, K = sys.argv[1:]
s = {}
for k in range(4): s.update(json.load(open(T + '/sym_%d.json' % k)))
json.dump(s, open(K + '/out/symmetry.json', 'w'), indent=0)
P
