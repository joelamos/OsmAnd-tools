#!/bin/bash
# render_effects.sh <region>: draw places where other objects differ, three times with each of the maps in base/, patch/
# and separate/, and say which pictures are the same
set -euo pipefail
. "$(dirname "$0")/render.sh" /dev/null none
v() { # <name> <lat:lon> <zoom> <style settings...>
	n=$1; p=$2; z=$3; shift 3
	for m in base patch separate; do
		for round in 1 2 3; do eyepiece $m "$n-$m-$round" "$p" "$z" 1000 700 "$@"; done
	done
}
case $1 in
new-south-wales)
	v river-descent-15 -35.2245:148.9695 15 hikingRoutesOSMC=walkingRoutesOSMC
	v river-descent-16 -35.2245:148.9695 16 hikingRoutesOSMC=walkingRoutesOSMC
	v doyle-loop-17 -33.8153:151.1325 17 hikingRoutesOSMC=walkingRoutesOSMC
	v barlow-street-18 -33.880895:151.205183 18
	v gwydir-10 -29.58375:152.19241 10
	v edith-12 -33.81312:149.94534 12 ;;
new-york)
	v history-loop-15 41.0775:-73.7555 15 hikingRoutesOSMC=walkingRoutesOSMC
	v history-loop-16 41.0775:-73.7555 16 hikingRoutesOSMC=walkingRoutesOSMC ;;
michigan)
	v kent-trails-17 42.883284:-85.734424 17
	v kent-trails-18 42.883284:-85.734424 18 ;;
esac
(cd images && sha256sum *.png | sort -k2 | awk '{split($2, a, /\.png/); print substr($1, 1, 16), a[1]}') | tee effects.txt
