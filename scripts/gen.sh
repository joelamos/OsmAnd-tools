#!/bin/bash
# gen.sh <dist dir> <osm file> <work dir>: one complete OBF generation (map, address, POI, transport, routing).
# Runs with fixed_order.sh's classes, which must be next to the dist dir.
# Prints wall time, peak memory of the process, the most heap in use after a garbage collection, and the file size.
set -euo pipefail
dist=$(cd "$1" && pwd); src=$(cd "$(dirname "$2")" && pwd)/$(basename "$2"); work=$3
mkdir -p "$work"; cd "$work"
ln -sf "$src" "$(basename "$src")"
[ "$(uname)" = Darwin ] && timer="/usr/bin/time -l" || timer="/usr/bin/time -v"
$timer java --patch-module java.base="$dist/../fixed-order/classes" -Xmx${HEAP:-4g} -Xlog:gc:file=gc.log -cp "$dist/OsmAndMapCreator.jar:$dist/lib/*" \
	net.osmand.MainUtilities generate-obf "$(basename "$src")" > gen.log 2>&1
if grep -A3 "Log exception" gen.log; then exit 1; fi
python3 - <<'P'
import glob, os, re
log, gc = open('gen.log', errors='replace').read(), open('gc.log').read()
wall = re.search(r'Elapsed .*: ([\d:.]+)', log)
if wall:
    s = 0
    for x in wall[1].split(':'):
        s = s * 60 + float(x)
    rss = int(re.search(r'Maximum resident set size \(kbytes\): (\d+)', log)[1]) / 1024
else:
    s = float(re.search(r'([\d.]+) real', log)[1])
    rss = int(re.search(r'(\d+)\s+maximum resident', log)[1]) / 1048576
heap = max((int(x) for x in re.findall(r'->(\d+)M\(', gc)), default=0)
obf = glob.glob('*.obf')[0]
print('%s seconds=%.1f rss_mb=%.0f heap_mb=%d bytes=%d' % (obf, s, rss, heap, os.path.getsize(obf)))
P
