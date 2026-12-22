#!/bin/bash
# setup.sh <dir>: check out both versions of OsmAnd-tools, next to the two repositories they build with
set -euo pipefail
. "$(dirname "$0")/versions.sh"
get() { # <repository> <commit> <dir> [folders to leave out]
	git init -q "$3"
	git -C "$3" remote add origin "https://github.com/$1.git"
	[ $# -lt 4 ] || { git -C "$3" sparse-checkout set --no-cone '/*' "${@:4}"; }
	git -C "$3" fetch -q --depth 1 --filter=blob:none origin "$2"
	git -C "$3" checkout -q FETCH_HEAD
	echo "$3: $1 $(git -C "$3" rev-parse HEAD)"
}
mkdir -p "$1"; cd "$1"
get osmandapp/OsmAnd-tools "$BASE" tools-base &
get joelamos/OsmAnd-tools "$PATCH" tools-patch &
get osmandapp/OsmAnd "$ANDROID" android '!/OsmAnd/' '!/test/' '!/plugins/' '!/ui-test-app/' &
get osmandapp/OsmAnd-resources "$RESOURCES" resources '!/voice/' '!/icons/' &
for j in $(jobs -p); do wait "$j"; done
