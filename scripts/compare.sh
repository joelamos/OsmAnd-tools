#!/bin/bash
# compare.sh <dist dir> <prefix of the -base, -patch and -separate folders> <results dir>
set -uo pipefail
s=$(dirname "$0"); m=$2; out=$3; mkdir -p "$out"; status=0
cp "$m-separate/relations.json" "$out"
for v in base patch separate; do echo "$v $(cat "$m-$v/generation.txt")"; done | tee "$out/generation.txt"
{
	echo "== Upstream and patch, same extract"
	"$s/run.sh" "$1" ObfCompare.java "$m-base/map.obf" "$m-patch/map.obf" "$out/upstream-patch.gz" 2> "$out/err.txt" || status=1
	python3 "$s/explain.py" "$out/relations.json" "$out/upstream-patch.gz" || status=1
	echo
	echo "== Patch, extract with lists and extract with separate relations"
	"$s/run.sh" "$1" ObfCompare.java -separate "$m-patch/map.obf" "$m-separate/map.obf" "$out/lists-separate.gz" 2>> "$out/err.txt" || status=1
	gzip -dc "$out/lists-separate.gz" | cut -c1-1500 | head -40
} | tee "$out/comparison.txt"
ids=$(python3 -c "import json,sys;print(*('O%d'%r['id'] for r in json.load(open(sys.argv[1]))))" "$out/relations.json")
for v in base patch; do
	"$s/run.sh" "$1" OpenRoutes.java "$m-$v/map.obf" $ids 2>> "$out/err.txt" > "$out/opened-$v.txt" || status=1
done
exit $status
