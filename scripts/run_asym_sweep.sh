#!/bin/bash
# CSE 599: run the asymmetric fabric sweep.
# For every chunk size, link speed and seed it calls the normal Profile F
# runner. The 10 Gb/s case is the normal (symmetric) fabric.
# The -cap treatments are skipped at 10 Gb/s because there CW-Cap is the
# same as ConWeave (we checked this, the CCTs are equal to the ns).
#
# usage: scripts/run_asym_sweep.sh OUT_DIR [WORKERS]
set -u
out=$1
workers=${2:-2}
seeds=${SEEDS:-"1 2 3 4 5 6 7 8 9 10"}
chunks=${CHUNKS:-"524288 1048576"}
speeds=${SPEEDS:-"10 5 2.5"}

base="dcqcn conweave conweave-symphony conweave-symphony-separated
      conweave-symphony-egress-alpha conweave-symphony-egress-alpha-separated"
cap="conweave-cap conweave-symphony-separated-cap
     conweave-symphony-egress-alpha-separated-cap"

mkdir -p "$out"
for chunk in $chunks; do
  for g in $speeds; do
    if [ "$g" = "10" ]; then
      treatments=$base
      asym=""
    else
      treatments="$base $cap"
      asym="--asym-gbps $g"
    fi
    for seed in $seeds; do
      dir="$out/chunk-$chunk/link-$g/seed-$seed"
      if [ -f "$dir/summary.csv" ]; then
        continue   # already done, lets us restart the sweep
      fi
      rm -rf "$dir"
      mkdir -p "$(dirname "$dir")"
      echo "$(date +%T) chunk=$chunk link=$g seed=$seed"
      python3 -m analysis.run_profile_f --build build --output "$dir" \
        --seed "$seed" --chunk "$chunk" $asym --treatments $treatments \
        --mark-provenance --pilot-detail --compact --no-plots \
        --workers "$workers" > "$dir.log" 2>&1 || echo "  FAILED, see $dir.log"
    done
  done
done
echo "$(date +%T) sweep done"
