#!/bin/bash
# build.sh <dir made by setup.sh>: build OsmAndMapCreator from both versions into dist-base and dist-patch
set -euo pipefail
g=$(cd "$(dirname "$0")" && pwd)/gradle.sh
cd "$1"
for v in base patch; do
	# In a clean checkout collectMdpiIcons (a Sync) deletes the activities.json that collectActivities has just copied to
	# the same folder, and all routes get route_type=other. So run it first, and leave it out of the build.
	(cd tools-$v/java-tools && "$g" -q :OsmAndMapCreatorUtilities:collectMdpiIcons &&
		"$g" -q :OsmAndMapCreator:buildDistribution -x :OsmAndMapCreatorUtilities:collectMdpiIcons)
	mkdir dist-$v
	unzip -qo tools-$v/java-tools/OsmAndMapCreator/build/distributions/*.zip -d dist-$v
	unzip -l dist-$v/lib/OsmAndMapCreatorUtilities*.jar | grep resources/activities.json
done
