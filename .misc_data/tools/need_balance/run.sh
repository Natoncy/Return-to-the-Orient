# Need balance audit. Usage from Git Bash: bash .misc_data/tools/need_balance/run.sh
# Needs the merged assets from the mod audit: bash .misc_data/tools/mod_audit/out/chain.sh (or run.sh) first.
# Writes out/data.json and the reports out/*.txt. See README.md for the formulas.
set -e
HERE="$(cd "$(dirname "$0")" && pwd -W)"; OUT="$HERE/out"; mkdir -p "$OUT"
S3="$HERE/../mod_audit/out/xt/S3.xml"
[ -f "$S3" ] || { echo "missing $S3 - run the mod_audit chain first"; exit 1; }
cd "$HERE"
node --max-old-space-size=12000 dump.js "$S3" "$OUT/data.json"
node totals.js "$OUT/data.json" > "$OUT/totals_current.txt"
node chains.js "$OUT/data.json" > "$OUT/chains_current.txt"
node --max-old-space-size=12000 stalls.js "$S3" > "$OUT/stalls.txt"
for P in proposal_A proposal_AB; do
  node totals.js "$OUT/data.json" "$P.json" > "$OUT/totals_$P.txt"
  node chains.js "$OUT/data.json" Nomads,Envoys,Scholars "$P.json" > "$OUT/chains_$P.txt"
  node changes.js "$OUT/data.json" "$P.json" > "$OUT/changes_$P.txt"
done
echo "reports in $OUT"; grep -E "^tier|Nomads|Envoys" "$OUT/totals_current.txt"
