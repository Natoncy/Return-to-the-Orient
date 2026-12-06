# Mod audit (2026-11-16). Usage from Git Bash: bash .misc_data/tools/mod_audit/run.sh
# 1. chain.sh   : xmltest in mod-loader.log order -> out/xt/S1..S3.xml + stage logs; prints every warning
# 2. guidcheck  : duplicate GUIDs + undefined GUID refs in new/changed assets of S3.xml -> out/guidcheck.txt
# 3. srccheck   : same on our source XML incl. New Horizons-only ModOps; cond.js shows their Condition
# 4. textonly   : refs that only hit a texts_*.xml LineId + orphan LineIds
# 5. loca/latin : 13-language completeness, same-as-English, [token] and <b> mismatches, half-English CJK/RU
# 6. costaudit  : construction costs vs Orient materials + unlock stage -> out/costs.txt
# 7. guidextra  : definitions (any GUID position, range, vanilla hits), ModOp GUID=/Path targets, AssetData() and 1404xxxxxx in
#                 texts/infotips/lua, .fc GuidVariationList -> out/guidextra.txt
# 8. locaneed   : which of our assets need a text (vanilla rate of their template, shown-in-UI references, AssetData() Text)
#                 and lack one in any of the 13 languages -> out/locaneed.txt (+ locatags.txt)
# Update the submod list in chain.sh from Documents/Anno 1800/log/mod-loader.log when the mod set changes.
set -e
HERE="$(cd "$(dirname "$0")" && pwd -W)"; OUT="$HERE/out"; mkdir -p "$OUT"
cp "$HERE/chain.sh" "$OUT/chain.sh"; bash "$OUT/chain.sh"
W="$(cd "$OUT" && pwd -W)"
node --max-old-space-size=12000 "$HERE/guidcheck.js" "$W" > /dev/null
node --max-old-space-size=12000 "$HERE/srccheck.js" "$W" > /dev/null
node "$HERE/cond.js" "$W" > "$OUT/cond.txt"
node --max-old-space-size=12000 "$HERE/textonly.js" "$W" > /dev/null
node "$HERE/loca.js" "$W" > /dev/null
node --max-old-space-size=12000 "$HERE/costaudit.js" "$W/xt/S3.xml" "$(cd "$HERE/../../.." && pwd -W)" > "$OUT/costs.txt"
node "$HERE/latin.js" "$(cd "$HERE/../../../data/config/gui" && pwd -W)" > "$OUT/latin.txt"
node --max-old-space-size=12000 "$HERE/guidextra.js" "$W" > /dev/null
node --max-old-space-size=12000 "$HERE/locaneed.js" "$W" > /dev/null
echo "reports in $OUT"
