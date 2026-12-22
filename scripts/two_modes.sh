#!/bin/bash
# two_modes.sh <dir with dist-base and dist-patch> <results dir>
# Make maps of the small extracts of two_modes.py and open their routes as the apps do.
set -euo pipefail
s=$(cd "$(dirname "$0")" && pwd); mkdir -p "$2" two-modes
python3 "$s/two_modes.py" two-modes
ids=$(for i in 1 2 3 4 5 6; do echo O${i}000 O${i}001; done)
for v in "upstream base lists" "patch patch lists" "separate patch separate"; do
	read -r name dist extract <<< "$v"
	"$s/gen.sh" "$1/dist-$dist" "two-modes/$extract.osm" "two-modes/$name" > /dev/null
	echo "== $name"
	"$s/run.sh" "$1/dist-patch" OpenRoutes.java "two-modes/$name"/*.obf $ids 2> /dev/null | grep -v 'O[1-6]001 | not found'
done | tee "$2/opened.txt"
