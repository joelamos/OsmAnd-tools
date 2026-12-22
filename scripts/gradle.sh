#!/bin/bash
# gradle.sh <args>: run the project's Gradle, and try again if a download is refused
for wait in 60 180 0; do
	./gradlew --no-daemon "$@" && exit 0
	sleep $wait
done
exit 1
