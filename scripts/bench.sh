#!/bin/bash
# bench.sh <dir with dist-base and dist-patch> <osm file> <order, such as "base patch patch base">
set -euo pipefail
n=0
for v in $3; do
	n=$((n + 1))
	echo "$n $v $("$(dirname "$0")/gen.sh" "$1/dist-$v" "$2" "bench-$n")"
	rm -rf "bench-$n"
done
