# Evidence for `multi-value-routes`

This branch holds the scripts, workflows and results behind the pull request that makes OsmAndMapCreator read lists in route relations, such as `route=bicycle;foot` + `network=rcn;rwn`. It shares no history with OsmAnd-tools and isn't meant to be merged.

Everything ran on GitHub's hosted runners. The commits are pinned in [`scripts/versions.sh`](scripts/versions.sh): upstream `master`, the branch based on it, and the OsmAnd and OsmAnd-resources commits that both were built with. The extracts are Geofabrik's, dated 2026-12-21.

## What users see

The Bonneville Shoreline Trail ([10657432](https://www.openstreetmap.org/relation/10657432), `route=bicycle;foot`, `network=rcn;rwn`) above Salt Lake City, drawn by OsmAnd's own renderer with the cycling and hiking overlays on:

| Upstream | This change |
| --- | --- |
| ![Map of Salt Lake City without the trail](images/bonneville-before.png) | ![The same map with the trail and its shields](images/bonneville-after.png) |

The Concord–Lake Sunapee Rail Trail ([7300836](https://www.openstreetmap.org/relation/7300836), `route=foot;bicycle`, `network=rcn;rwn`), upstream and with this change:

![Map of Concord without the trail](images/concord-before.png)

![The same map with the parts of the trail between Warner and Concord](images/concord-after.png)

Opened with the code the apps use when a route is tapped or found by search:

| Relation | Upstream | This change |
| --- | --- | --- |
| 10657432 | not found | cycling route, `rcn`, 433.9 km, and hiking route, `rwn`, 433.9 km |
| 7300836 | not found | cycling route, `rcn`, 13.2 km, and hiking route, `rwn`, 13.2 km |

The maps that OsmAnd publishes for these states don't have the two trails either ([`published.txt`](results/published.txt)).

A tap on such a trail lists both routes, as for two relations.

[`render.yml`](.github/workflows/render.yml) also drew the maps with separate relations. Six of eight pictures are identical to those with lists, byte for byte. In the other two, both of Utah, only names and shields that compete for the same place differ. The renderer places those of one view differently each time, even with the same map.

Upstream writes a relation with several modes only if it also has a tag such as `operator`, `colour` or `osmc:symbol`: a rule for that tag then loads its members. It gets one route object, with the first mode in the list.

## Complete maps compared

<!-- maps -->

| Region | Map objects | POIs | Roads | Lists | Not in upstream | Not in patch | Differ from upstream | Unexplained | Differ from separate relations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| utah | 4,090,222 | 413,534 | 835,340 | 59 | 45 | 0 | 11,955 | 0 | 0 |
| new-hampshire | 1,763,782 | 156,393 | 399,570 | 29 | 24 | 0 | 1,311 | 0 | 0 |

<!-- /maps -->

- *Lists*: route relations with several modes, or with several networks for their mode. *Not in upstream* and *not in patch*: those for which the apps find no route.
- *Differ from upstream*: objects that are only in one of the two maps, so a changed object counts twice. *Unexplained*: those that aren't a member way or node or a route object of a relation with lists, or a low-zoom line that is only divided in another way (see below).
- *Differ from separate relations*: differences between the map of this extract and the map of the same extract with one relation per mode.

## Cost

<!-- cost -->

| Region | Runs each | Upstream | Patch | Patch / upstream, per runner | Peak memory, upstream | Peak memory, patch | File size |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| utah | 4 | 1207 (1201–1210) s | 1220 (1207–1232) s | +0.9%, +1.4% | 10.6 (10.5–10.6) GB | 10.5 (10.5–10.6) GB | 353.8 → 355.0 MB (+0.34%) |
| new-hampshire | 4 | 307 (304–312) s | 306 (303–308) s | -1.1%, +0.0% | 8.0 (6.9–8.5) GB | 7.6 (6.9–8.0) GB | 139.8 → 139.9 MB (+0.07%) |

<!-- /cost -->

Seconds and memory are medians with the range. Each runner made the maps of both versions one after the other, and half of the runners started with the patch. Peak memory is that of the whole process with a 10 GB heap limit, which Java fills before it collects garbage, so it says little about small differences.

Drawing takes as long as before. [`render_time.sh`](scripts/render_time.sh) drew four views of each trail six times with either map: about 2.0 s for Utah ([times](results/utah/render-times.txt)) and 2.2 s for New Hampshire ([times](results/new-hampshire/render-times.txt)), with medians at most 0.02 s apart, less than the spread of either.

## Tests

[`tests.txt`](results/tests.txt): all tests of the four Java modules pass with and without the change. On upstream's code, 66 of the 252 new test results fail.

Two modes of one route type, such as `bicycle;mtb` and `hiking;running`, need different `route_id`s, because the apps join all geometry with the same `route_id` and `route_type`. [`two_modes.sh`](scripts/two_modes.sh) makes small maps with such routes and opens them ([results](results/two-modes/opened.txt)). A route with a name and `ref` opens at twice its length there, with one relation and with two: the apps also join routes that share both. This only happens to lines of a few points, because the apps remove most repeated points.

## How the comparison works

[`compare.yml`](.github/workflows/compare.yml), [`large.yml`](.github/workflows/large.yml) and [`districts.yml`](.github/workflows/districts.yml) make three complete maps (map, address, POI, transport and routing) of each region:

| Map | Code | Extract |
| --- | --- | --- |
| base | upstream | as downloaded |
| patch | this change | as downloaded |
| separate | this change | every relation with lists rewritten as one relation per mode by [`split_relations.py`](scripts/split_relations.py) |

The regions are divided like OsmAnd's own maps, so Bavaria is seven maps. The maps of Niedersachsen and New York need more than the 16 GB of these runners, so they were made with a swap file and their times aren't listed. The two English regions are cut with OsmAnd's boundaries. One map of all of Bavaria or England is more than a 16 GB runner can make: Java ran out of memory with a 10 GB heap, upstream and patch alike.

[`ObfCompare.java`](scripts/ObfCompare.java) decodes every map object at every zoom level, every POI and every road, with all tags, names and coordinates, and lists those that aren't in both files. Address and transport sections are compared byte for byte.

- **base and patch**: [`explain.py`](scripts/explain.py) checks that every difference comes from a relation with lists. Below zoom 13 OsmAnd joins touching ways with equal tags into one line, and a way that gets route tags no longer joins its neighbours. Such lines must be covered completely by lines of the other map with the same main tags and zooms, within the 3 pixels that OsmAnd simplifies lines by. Their other tags may only differ in that one of the lines has fewer, because joined lines keep only the names they have in common. Only an upstream line may have uncovered parts, and only along a way of a relation with lists. Nodes that are members get the tags of the route too, as in any route relation, and OsmAnd stores the tags of a node with the roads through it.
- **patch and separate**: nothing may differ, apart from relation ids and the ids generated for route objects.

`split_relations.py` was written from the tagging rules and doesn't use the code under test. It splits relations with `type=route` that have several modes, or several networks of which OsmAnd ranks at least one. Superroutes with lists stay as they are in all three maps, because the change doesn't cover them. The unit test has cases that real data may not have, such as empty and repeated values.

[`OpenRoutes.java`](scripts/OpenRoutes.java) opens every one of these routes with `TravelObfGpxBuilder` from OsmAnd-shared, and lists the routes at that place with `TravelObfHelper`.

A value counts as it would alone, also in two cases that may surprise:

- OsmAnd writes any route whose value starts or ends with a mode it knows, such as `nordic_walking` or `xyzfoot`.
- It loads the members of a relation only if a rule matches one of its tags. There is none for `inline_skates`, `canoe`, `snowmobile` or `nordic_walking`, so OsmAnd leaves such a route out unless the relation has another matching tag, such as `operator` or `place`. In `bicycle;inline_skates` without such a tag, only the cycling route is written.

## Limits

- With a single mode and only networks that OsmAnd doesn't rank, `network` stays as it is, with any repeated values. There is nothing to split, and bus and road networks don't change.
- Every mode has its own `route_id`: `O123`, `O0123`, `O00123`. The apps read them all as relation 123 and keep the zeros when they save a track. The separate converter from GPX files to OBF (`OsmGpxWriteContext`) reads the number and writes `O123` for each.
- A superroute refers to its members as `O123`, so it links to the first mode of a member with lists.
- Not tested: a map of the whole planet, and relations that are completed through Overpass at the border of a map.

Two things in upstream needed care, in both versions alike:

- Java shuffles `Set.of(...)` at every start, and upstream uses the first match in `ClickableWayTags.CLICKABLE_TAGS` for the shield of a way. Two maps from the same code therefore differ on ways with both `mtb:scale` and `piste:type`. [`fixed_order.sh`](scripts/fixed_order.sh) gives Java a fixed order.
- In a clean checkout, `collectMdpiIcons` deletes the `activities.json` that `collectActivities` has just copied, and all routes get `route_type=other`. [`build.sh`](scripts/build.sh) runs the two tasks in the order that keeps it.

## Run it yourself

Needs Linux, JDK 17, Python 3 and about 10 GB of disk for a small state.

```sh
scripts/setup.sh work && scripts/build.sh work
scripts/extract.sh north-america/us/new-hampshire
pip install osmium==4.4.0
scripts/maps.sh work extracts/new-hampshire.osm.pbf maps "base patch separate"
scripts/compare.sh work/dist-patch maps results/new-hampshire
```

## Data

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/). The results here contain extracts of it under the same license.
