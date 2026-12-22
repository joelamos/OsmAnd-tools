#!/bin/bash
# maps.sh <dir with dist-base and dist-patch> <osm file> <out dir> <order, such as "base patch patch base">
# Generate the map again and again in this order. Keeps the first map of each version, and a line of timings for each run.
# "separate" is the patch on an extract in which the relations with lists are split, "separate-upstream" is upstream on it.
set -euo pipefail
s=$(cd "$(dirname "$0")" && pwd); mkdir -p "$3"; n=0
echo "$(lscpu | grep 'Model name' | sed 's/.*: *//'), $(nproc) cores, $(free -m | awk '/Mem/ {print $2}') MB, heap ${HEAP:-4g}" > "$3/machine.txt"
for v in $4; do
	n=$((n + 1)); osm=$2; dist=$1/dist-patch
	[[ $v != base && $v != separate-upstream ]] || dist=$1/dist-base
	if [[ $v = separate* ]]; then
		mkdir -p split; osm=split/$(basename "$2")
		python3 "$s/split_relations.py" "$2" "$osm" -list "$3/relations.json"
	fi
	echo "$n $v $("$s/gen.sh" "$dist" "$osm" "gen-$n") swap_mb=$(free -m | awk '/Swap/ {print $3}')" | tee -a "$3/generation.txt"
	gzip -c "gen-$n/gen.log" > "$3/$n-$v.log.gz"
	[ -e "$3/$v.obf" ] || mv "gen-$n"/*.obf "$3/$v.obf"
	rm -rf "gen-$n"
done
