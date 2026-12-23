#!/bin/bash
# render_effects.sh <region>: draw places where other objects differ, with the maps in base/ and patch/
set -euo pipefail
. "$(dirname "$0")/render.sh" /dev/null none
hiking=hikingRoutesOSMC=walkingRoutesOSMC
v() { # <name> <lat:lon> <zoom> <style settings...>
	n=$1; p=$2; z=$3; shift 3
	for m in base patch; do eyepiece $m "$n-$z-$m.png" "$p" "$z" 1000 700 "$@"; done
}
case $1 in
new-south-wales)
	for z in 16 17; do v doyle-loop -33.8153:151.1325 $z $hiking; done
	for z in 15 16; do v river-descent -35.2245:148.9695 $z $hiking; done
	for z in 15 16; do v dairy-farmers -35.2900:149.0655 $z $hiking; done
	v uralla -30.6460:151.4955 15 $hiking
	for z in 18 19; do v barlow-street -33.880895:151.205183 $z; done
	for z in 9 10; do
		v gwydir -29.58375:152.19241 $z
		v jenolan -33.79438:150.02959 $z
		v taralga -34.36265:149.8164 $z
		v sutton -35.03953:149.25857 $z
	done
	for z in 11 12; do
		v taralga -34.33113:149.807 $z
		v edith -33.81312:149.94534 $z
		v goulburn -34.48515:149.52504 $z
		v laggan -34.41407:149.78732 $z
	done ;;
new-york)
	for z in 15 16; do v history-loop 41.0775:-73.7555 $z $hiking; done
	for z in 9 10; do v broadway 41.05404:-73.86146 $z; done
	for z in 11 12; do v munsee 41.20176:-74.22382 $z; v putnam 41.34688:-73.75336 $z; done ;;
esac
