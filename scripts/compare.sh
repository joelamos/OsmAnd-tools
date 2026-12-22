#!/bin/bash
# compare.sh <dist dir> <dir with base.obf, patch.obf, separate.obf and relations.json> <results dir>
set -uo pipefail
s=$(dirname "$0"); m=$2; out=$3; mkdir -p "$out"; status=0
cp "$m/relations.json" "$out"
{
	echo "== Upstream and patch, same extract"
	"$s/run.sh" "$1" ObfCompare.java "$m/base.obf" "$m/patch.obf" "$out/upstream-patch.gz" 2> "$out/err.txt" || status=1
	python3 "$s/explain.py" "$out/relations.json" "$out/upstream-patch.gz" || status=1
	echo
	echo "== Patch, extract with lists and extract with separate relations"
	"$s/run.sh" "$1" ObfCompare.java -separate "$m/patch.obf" "$m/separate.obf" "$out/lists-separate.gz" 2>> "$out/err.txt" || status=1
	[ "$(gzip -dc "$out/lists-separate.gz" | wc -l)" = 0 ] || status=1
	gzip -dc "$out/lists-separate.gz" | cut -c1-1500 | head -40
} | tee "$out/comparison.txt"
# open every one of these routes with the code of the apps
ids() { python3 -c "import json,sys;print(*('O%d'%i for r in json.load(open(sys.argv[1])) for i in $1))" "$out/relations.json"; }
for v in base patch; do
	"$s/run.sh" "$1" OpenRoutes.java "$m/$v.obf" $(ids "[r['id']]") 2>> "$out/err.txt" > "$out/opened-$v.txt" || status=1
done
"$s/run.sh" "$1" OpenRoutes.java "$m/separate.obf" $(ids "[x[2] for x in r['separate']]") 2>> "$out/err.txt" > "$out/opened-separate.txt" || status=1
routes() { grep -v 'not found' "$out/opened-$1.txt" | cut -d'|' -f2- | sort; }
{
	echo; echo "== Routes opened with TravelObfGpxBuilder"
	for v in base patch; do
		echo "$v: $(grep -c 'not found' "$out/opened-$v.txt") of $(cut -d' ' -f1 "$out/opened-$v.txt" | sort -u | wc -l) relations with lists not found, $(routes $v | wc -l) routes opened"
	done
	diff <(routes patch) <(routes separate) && echo "patch and separate: same routes, networks and lengths" || status=1
} | tee -a "$out/comparison.txt"
exit $status
