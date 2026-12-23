#!/bin/bash
# live_heap.sh <dist dir> <osm file> <result file>: samples of the live Java heap while the R-trees of the map are packed.
# The peak of a whole run says little, because Java fills the heap before it collects garbage. This makes Java collect all
# garbage and count what is left, when the step before writing the map begins and every few seconds until it ends. Java
# runs out of memory in this step if the heap is too small. Peaks between two samples and memory outside the heap are
# not seen, so this shows how much more one version needs than another, not how large the heap must be.
# The run is stopped after the step. Fails if the step doesn't finish.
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
	"$JAVA_HOME/bin/jcmd" $pid GC.class_histogram > hist.txt || break
	n=$((n + 1))
	echo "$n $(date +%T) $(awk '$1 == "Total" {print $3}' hist.txt)" | tee -a "$out"
	[ $n -gt 1 ] || head -60 hist.txt > "${out%.txt}-classes.txt"
	sleep "${PAUSE:-10}"
done
grep "Size of elmts" gen.log | tee -a "$out" || true
echo "most: $(awk 'NF == 3 && $3 + 0 > m {m = $3 + 0} END {printf "%.1f MB\n", m / 1e6}' "$out")" | tee -a "$out"
if grep -q "pack_rtree_transp started" gen.log; then echo "the step finished" | tee -a "$out"; kill $pid; else echo "THE STEP DIDN'T FINISH" | tee -a "$out"; tail -20 gen.log; exit 1; fi
cd ..; rm -rf "$work"
