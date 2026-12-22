#!/bin/bash
# render_time.sh <region>: draw every view of views.sh with the maps in base/ and patch/, alternating which goes first.
# Writes the seconds of each whole eyepiece run, which include reading the map file and the style, to render-times.txt.
set -euo pipefail
. "$(dirname "$0")/render.sh" /dev/null none
draw() {
	i=$2; m=$1; shift 2
	start=$(date +%s.%N); eyepiece "$m" "$i" "$@"
	echo "$i ${m%/} $(python3 -c "import sys; print('%.2f' % (float(sys.argv[2]) - float(sys.argv[1])))" "$start" "$(date +%s.%N)")" >> render-times.txt
}
rm -f render-times.txt
for round in 1 2 3 4 5 6; do
	[ $((round % 2)) = 1 ] && order="base patch" || order="patch base"
	for v in $order; do views "$v" "$1"; done
done
python3 - <<'P'
import collections, statistics
t = collections.defaultdict(lambda: collections.defaultdict(list))
for line in open('render-times.txt'):
    view, version, seconds = line.split()
    t[view][version].append(float(seconds))
for view, v in t.items():
    print(view, ' '.join('%s %.2f s (%.2f-%.2f)' % (k, statistics.median(x), min(x), max(x)) for k, x in sorted(v.items())), 'n=%d' % len(v['base']))
P
