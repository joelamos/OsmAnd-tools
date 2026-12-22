#!/bin/bash
# fixed_order.sh <dir>: classes that make Java iterate Set.of(...) and Map.of(...) in the same order in every run.
# Java shuffles them at each start, and upstream depends on that order: ClickableWayTags.CLICKABLE_TAGS decides whether a
# way with both mtb:scale and piste:type gets a bicycle or a ski shield, so even two maps from the same code differ.
set -euo pipefail
mkdir -p "$1/src" "$1/classes"
unzip -qo -j "$JAVA_HOME/lib/src.zip" java.base/java/util/ImmutableCollections.java -d "$1/src"
grep -q 'System.nanoTime()' "$1/src/ImmutableCollections.java"
sed -i.orig 's/System.nanoTime()/42/' "$1/src/ImmutableCollections.java"
javac -nowarn --patch-module java.base="$1/src" -d "$1/classes" "$1/src/ImmutableCollections.java"
