#!/bin/bash
# Turns the ground PNGs from build.js into _0.._2.dds (BC7, own mip chain each), like the vanilla fertiliser works.
# Usage: bash ground.sh <workDir> <command that runs texconv, e.g. "wine /path/texconv.exe">
set -e
W=$(cd "$1" && pwd); TX=$2; M=$(cd "$(dirname "$0")/../../../data/graphics/buildings/colony01/compost_yard/maps" && pwd)
one() { local k=$1 n=compost_yard_01_ground_$1 i s
  for i in 0 1 2; do s=$((1024 >> i)); mkdir -p "$W/$k$i"
    $TX -nologo -y -f BC7_UNORM -bc q -dx10 -w $s -h $s -m 0 -o "Z:$W/$k$i" "Z:$W/$n.png" > "$W/$k$i.log" 2>&1
    cp "$W/$k$i/$n.dds" "$M/${n}_$i.dds"; done; }
for k in diff norm metal height; do one $k & done; wait
ls "$M"
