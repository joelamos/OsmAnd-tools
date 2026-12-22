#!/bin/bash
# build.sh <dir made by setup.sh>: build OsmAndMapCreator from both versions into dist-base and dist-patch
set -euo pipefail
cd "$1"
for v in base patch; do
	(cd tools-$v/java-tools && ./gradlew --no-daemon -q :OsmAndMapCreator:buildDistribution)
	mkdir dist-$v
	unzip -qo tools-$v/java-tools/OsmAndMapCreator/build/distributions/*.zip -d dist-$v
done
