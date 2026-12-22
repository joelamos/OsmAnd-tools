#!/bin/bash
# extract.sh <geofabrik path, such as north-america/us/utah>: download the dated extract into extracts/ and check it.
# england/<region> is cut from Geofabrik's England with the boundary that OsmAnd uses for its map of that region.
set -euo pipefail
. "$(dirname "$0")/versions.sh"
get() { # <geofabrik path>
	n=$(basename "$1").osm.pbf
	[ -s "$n" ] || curl -sSfL --retry 5 -o "$n" "https://download.geofabrik.de/$1-$EXTRACTS.osm.pbf"
	echo "$(curl -sSfL --retry 5 "https://download.geofabrik.de/$1-$EXTRACTS.osm.pbf.md5" | cut -d' ' -f1)  $n" | md5sum -c
}
mkdir -p extracts; cd extracts
case $1 in
*/england/*)
	r=$(basename "$1")
	[ ! -s "$r.osm.pbf" ] || exit 0
	get "$(dirname "$1")"
	curl -sSfL --retry 5 -o "$r.poly" "https://raw.githubusercontent.com/osmandapp/OsmAnd-misc/$MISC/osm-planet/polygons/europe/west-europe/gb-england/$r.poly"
	osmium extract --strategy=smart -p "$r.poly" -o "$r.osm.pbf" england.osm.pbf
	rm england.osm.pbf ;;
*) get "$1" ;;
esac
