#!/bin/bash
# Baghlah (Orient warship 1404009702): rebuilds data/graphics/vehicle/orient/orient_baghlah from the Anno 1404 files.
# Usage (Git Bash):  bash build.sh            build everything into work/stage/
#                    bash build.sh install    ... and copy it into the mod
# Needs: Node, C:\tools\{evegr2toobj,rdm4-bin,texconv}.exe, D:\anno_data\1404, the Dhow's files in the mod (templates).
set -e
HERE="$(cd "$(dirname "$0")" && pwd -W)"; MOD="$(cd "$HERE/../../.." && pwd -W)"
SRC='D:\anno_data\1404\data\graphics\units\ships\south\cannon_warship'
D=stage/data/graphics/vehicle/orient/orient_baghlah
mkdir -p "$HERE/work" && cd "$HERE/work"
W="$(pwd -W)"
mkdir -p obj tex out/death $D/rdm $D/anims $D/maps
rdm4() { C:/tools/rdm4-bin.exe -i "$(cygpath -w "$1")" -o "$(cygpath -w "$2")" "${@:3}" --no_transform --force 2>&1 | grep -E "Vertex count|EndTime|ERROR|panick" || true; }

echo "== 1404 sources -> obj / png"
for f in s_cannon_warship_lod2 s_cannon_warship_sailcloth_mn s_cannon_warship_sailcloth_bck s_cannon_warship_sailcloth_frnt; do
  [ -f obj/$f.obj ] || C:/tools/evegr2toobj.exe "$SRC"'\gr\'"$f.gr2" obj/$f.obj > /dev/null 2>&1
done
for f in diff norm sails_diff sails_norm; do
  [ -f tex/s_cannon_warship_${f}_0.png ] || C:/tools/texconv.exe -nologo -y -ft png -f R8G8B8A8_UNORM -m 1 -o tex "$SRC"'\maps\s_cannon_warship_'"${f}_0.dds" > /dev/null
done

echo "== textures"
(cd tex && node "$HERE/mktex.js" && mkdir -p dds)
enc() { # BC7 with a real mip chain per tier; -sepalpha or the normal maps' mips go dark
  C:/tools/texconv.exe -nologo -y -f BC7_UNORM -m 0 -sepalpha -o tex/dds tex/new/$1.png > /dev/null && mv tex/dds/$1.dds tex/dds/$1_0.dds
  set -- $1 $(node -e "const b=require('fs').readFileSync('tex/dds/$1_0.dds');console.log(b.readUInt32LE(16)+' '+b.readUInt32LE(12))")
  for l in 1 2; do C:/tools/texconv.exe -nologo -y -f BC7_UNORM -m 0 -sepalpha -w $(( $2 >> l )) -h $(( $3 >> l )) -o tex/dds tex/new/$1.png > /dev/null && mv tex/dds/$1.dds tex/dds/$1_$l.dds; done
}
for n in baghlah_diff baghlah_norm baghlah_rig_diff baghlah_rig_norm; do enc $n; done

echo "== hull (+ extra guns), sinking model, sails, cfg/ifo"
node "$HERE/build_hull.js" | tail -2
node -e "const {writeGltf}=require('$HERE/gltfw.js');const d=JSON.parse(require('fs').readFileSync('hull_tris.json','utf8'));writeGltf('out/baghlah_lod0.gltf',d.tris,3,{matNames:['baghlah_deck','baghlah_hull_water','baghlah_rig']});"
rdm4 "$W/out/baghlah_lod0.gltf" "$W/out/baghlah_lod0.rdm" -g P4h_N4b_G4b_B4b_T2h
node "$HERE/build_death.js"
rdm4 "$W/out/baghlah_death_lod0.gltf" "$W/out/death" -g P4h_N4b_G4b_B4b_T2h_I4b -s -a
node "$HERE/build_sails.js" | grep -v "world corners"
node "$HERE/gen_cfg.js"
cp out/baghlah_lod0.rdm out/baghlah_sail_main.rdm out/baghlah_sail_back.rdm out/baghlah_sail_front.rdm $D/rdm/
cp out/death/out.rdm $D/rdm/baghlah_death_lod0.rdm
cp out/death/anim_0.rdm $D/anims/baghlah_death_01.rdm
cp tex/dds/*.dds $D/maps/
node "$MOD/.misc_data/tools/stonewall/fixtbn.js" $D/rdm/baghlah_lod0.rdm

echo "== player logo on the main sail (cloth #2), readable from the bow"
node "$MOD/.misc_data/tools/sail_logo/sail_logo.js" apply "$W/$D/orient_baghlah.cfg" 2 --at "${LOGO_AT:-0.45,0.9}" --size "${LOGO_SIZE:-1.2}" --view +x | tail -2

if [ "$1" = "install" ]; then node "$HERE/install.js"; fi
