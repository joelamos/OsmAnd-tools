#!/bin/bash
# extract.sh <geofabrik path, such as north-america/us/utah>: download the dated extract into extracts/ and check it
set -euo pipefail
. "$(dirname "$0")/versions.sh"
f=$1-$EXTRACTS.osm.pbf; n=$(basename "$1").osm.pbf
mkdir -p extracts; cd extracts
[ -s "$n" ] || curl -sSfL --retry 5 -o "$n" "https://download.geofabrik.de/$f"
echo "$(curl -sSfL --retry 5 "https://download.geofabrik.de/$f.md5" | cut -d' ' -f1)  $n" | md5sum -c
