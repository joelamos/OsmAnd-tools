#!/bin/bash
# live_heap.sh <dist dir> <osm file> <result file>: how much memory do the objects take that Java can't free?
# The peak of a whole run says little, because Java fills the heap before it collects garbage. This makes Java collect
# all garbage and count what is left, when the last step before writing the map begins and again and again during that
# step, which needs the most memory and is where Java runs out of it. The run is stopped after the step.
set -euo pipefail
dist=$(cd "$1" && pwd); src=$(cd "$(dirname "$2")" && pwd)/$(basename "$2"); mkdir -p "$(dirname "$3")"; out=$(cd "$(dirname "$3")" && pwd)/$(basename "$3")
work=$(mktemp -d -p .); cd "$work"
ln -s "$src" .
java --patch-module java.base="$dist/../fixed-order/classes" -Xmx$HEAP -cp "$dist/OsmAndMapCreator.jar:$dist/lib/*" \
	net.osmand.MainUtilities generate-obf "$(basename "$src")" > gen.log 2>&1 &
pid=$!
until grep -q "pack_rtree_map started" gen.log; do kill -0 $pid || { tail -20 gen.log; exit 1; }; sleep 1; done
n=0
until grep -q "pack_rtree_transp started" gen.log; do
	kill -0 $pid 2> /dev/null || break
	"$JAVA_HOME/bin/jcmd" $pid GC.class_histogram > hist.txt || break
	n=$((n + 1))
	echo "$n $(date +%T) $(awk '$1 == "Total" {print $3}' hist.txt)" | tee -a "$out"
	[ $n -gt 1 ] || head -60 hist.txt > "$out.classes"
done
grep -B1 -A3 OutOfMemory gen.log | tee -a "$out" || true
echo "most: $(awk 'NF == 3 && $3 + 0 > m {m = $3 + 0} END {printf "%.1f MB\n", m / 1e6}' "$out")" | tee -a "$out"
kill $pid 2> /dev/null || true
cd ..; rm -rf "$work"
