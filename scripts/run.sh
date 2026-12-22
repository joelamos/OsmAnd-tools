#!/bin/bash
# run.sh <dist dir> <Tool.java> <args>: run one of the tools here with the classes of a build
d=$1; t=$2; shift 2
d=$(cd "$d" && pwd); s=$(cd "$(dirname "$0")" && pwd); c=${CLASSES:-/tmp/obf-tools-classes}; mkdir -p "$c"
[ "$c/${t%.java}.class" -nt "$s/$t" ] || javac -nowarn -d "$c" -cp "$d/OsmAndMapCreator.jar:$d/lib/*" "$s"/*.java
exec java -Xmx${HEAP:-4g} -cp "$c:$d/OsmAndMapCreator.jar:$d/lib/*" "${t%.java}" "$@"
