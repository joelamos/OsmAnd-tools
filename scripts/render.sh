#!/bin/bash
# render.sh <folder with map.obf> <name>: draw the two trails with OsmAnd's default style and its cycling and hiking
# overlays, using eyepiece, the command line build of the renderer in the apps. Like the apps, it loads the routes add-on
# next to the default style.
set -euo pipefail
. "$(dirname "$0")/versions.sh"
mkdir -p images styles
[ -s styles/routes.addon.render.xml ] || curl -sSfL --retry 5 -o styles/routes.addon.render.xml \
	"https://raw.githubusercontent.com/osmandapp/OsmAnd-resources/$RESOURCES/rendering_styles/routes.addon.render.xml"
eyepiece() { # <map> <image> <lat:lon> <zoom> <width> <height> <style settings...>
	m=$1; i=$2; p=$3; z=$4; w=$5; h=$6; shift 6
	./eyepiece -obfsPath="$m" -stylesPath=styles -styleName=default "${@/#/-styleSetting:}" -latLon="$p" -zoom="$z" -locale=en \
		-outputRasterWidth="$w" -outputRasterHeight="$h" -displayDensityFactor=1.5 -referenceTileSize=384 \
		-outputImageFilename="images/$i" -outputImageFormat=png -verbose >> eyepiece.log 2>&1
}
draw() { eyepiece "$@"; }
. "$(dirname "$0")/views.sh"
views "$1" "$2"
