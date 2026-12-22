#!/bin/bash
# render.sh <folder with map.obf> <name>: draw the two trails with OsmAnd's default style and its cycling and hiking
# overlays, using eyepiece, the command line build of the renderer in the apps.
set -euo pipefail
draw() { # <map> <image> <lat:lon> <zoom> <width> <height> <style settings...>
	m=$1; i=$2; p=$3; z=$4; w=$5; h=$6; shift 6
	./eyepiece -obfsPath="$m" -styleName=default "${@/#/-styleSetting:}" -latLon="$p" -zoom="$z" -locale=en \
		-outputRasterWidth="$w" -outputRasterHeight="$h" -displayDensityFactor=1.5 -referenceTileSize=384 \
		-outputImageFilename="images/$i" -outputImageFormat=png -verbose >> eyepiece.log 2>&1
}
mkdir -p images
. "$(dirname "$0")/views.sh"
