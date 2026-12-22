# Evidence for `multi-value-routes`

This branch holds the scripts, workflows and results behind the pull request that makes OsmAndMapCreator read lists in route relations, such as `route=bicycle;foot` + `network=rcn;rwn`. It shares no history with OsmAnd-tools and isn't meant to be merged.

Everything ran on GitHub's hosted runners. The commits are pinned in [`scripts/versions.sh`](scripts/versions.sh): upstream `master`, the branch based on it, and the OsmAnd and OsmAnd-resources commits that both were built with. The extracts are Geofabrik's, dated 2026-12-21.

@@RESULTS@@

## How the comparison works

[`compare.yml`](.github/workflows/compare.yml) makes three complete maps (map, address, POI, transport and routing) of each region:

| Map | Code | Extract |
| --- | --- | --- |
| base | upstream | as downloaded |
| patch | this change | as downloaded |
| separate | this change | every relation with lists rewritten as one relation per mode by [`split_relations.py`](scripts/split_relations.py) |

[`ObfCompare.java`](scripts/ObfCompare.java) decodes every map object at every zoom level, every POI and every road, with all tags, names and coordinates, and lists those that aren't in both files. Address and transport sections are compared byte for byte.

- **base and patch**: [`explain.py`](scripts/explain.py) checks that every difference is a member way of a relation with lists, or a route object of one.
- **patch and separate**: nothing may differ, apart from relation ids and the ids generated for route objects.

`split_relations.py` was written from the tagging rules and doesn't use the code under test.

[`OpenRoutes.java`](scripts/OpenRoutes.java) then opens every one of these routes with the code the apps use for that, `TravelObfGpxBuilder` from OsmAnd-shared.

## Run it yourself

Needs JDK 17, Python 3 and about 10 GB of disk for a small state.

```sh
scripts/setup.sh work && scripts/build.sh work
scripts/extract.sh north-america/us/new-hampshire
pip install osmium==4.4.0
mkdir -p split m-base m-patch m-separate
python3 scripts/split_relations.py extracts/new-hampshire.osm.pbf split/new-hampshire.osm.pbf -list m-separate/relations.json
scripts/gen.sh work/dist-base  extracts/new-hampshire.osm.pbf base     > m-base/generation.txt     && mv base/*.obf m-base/map.obf
scripts/gen.sh work/dist-patch extracts/new-hampshire.osm.pbf patch    > m-patch/generation.txt    && mv patch/*.obf m-patch/map.obf
scripts/gen.sh work/dist-patch split/new-hampshire.osm.pbf    separate > m-separate/generation.txt && mv separate/*.obf m-separate/map.obf
scripts/compare.sh work/dist-patch m results/new-hampshire
```

## Data

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/). The results here contain extracts of it under the same license.
