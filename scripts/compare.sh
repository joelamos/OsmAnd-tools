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
	split=$(python3 -c "
import json, sys
transport = {'bus', 'trolleybus', 'share_taxi', 'funicular', 'subway', 'light_rail', 'monorail', 'train', 'tram', 'ferry'} # IndexTransportCreator
found = [r['id'] for r in json.load(open(sys.argv[1])) if any(x[0] in transport for x in r['separate'])]
if found: print('-transport-split'); print('Public transport among the split relations:', *found, file=sys.stderr)" "$out/relations.json" 2>&1 1> "$out/split" ; cat "$out/split")
	echo "$split" | grep Public; rm "$out/split"
	"$s/run.sh" "$1" ObfCompare.java -separate $(echo "$split" | grep '^-') "$m/patch.obf" "$m/separate.obf" "$out/lists-separate.gz" 2>> "$out/err.txt" || status=1
	exit $status # of this subshell
} | tee "$out/comparison.txt" || status=1
# open every one of these routes with the code of the apps
ids() { python3 -c "import json,sys;print(*('O%d'%i for r in json.load(open(sys.argv[1])) for i in $1))" "$out/relations.json"; }
for v in base patch; do
	"$s/run.sh" "$1" OpenRoutes.java "$m/$v.obf" $(ids "[r['id']]") 2>> "$out/err.txt" > "$out/opened-$v.txt" || status=1
done
"$s/run.sh" "$1" OpenRoutes.java "$m/separate.obf" $(ids "[x[2] for x in r['separate']]") 2>> "$out/err.txt" > "$out/opened-separate.txt" || status=1
{
	echo; echo "== Routes opened with TravelObfGpxBuilder"
	python3 "$s/explain_separate.py" "$out" || status=1
	exit $status
} | tee -a "$out/comparison.txt" || status=1
echo "Exit status: $status" | tee -a "$out/comparison.txt"
exit $status
