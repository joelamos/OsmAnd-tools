# Evidence for `multi-value-routes`

This branch holds the scripts, workflows and results behind the pull request that makes OsmAndMapCreator read lists in route relations, such as `route=bicycle;foot` + `network=rcn;rwn`. It shares no history with OsmAnd-tools and isn't meant to be merged.

Everything ran on GitHub's hosted runners. The 16 regions were compared with the commits in [`versions-16-regions.txt`](results/versions-16-regions.txt): upstream `master`, the branch based on it, and the OsmAnd and OsmAnd-resources commits that both were built with. The branch was rebased later, and [some checks were repeated](#after-the-rebase) with the commits in [`scripts/versions.sh`](scripts/versions.sh). The extracts are Geofabrik's, dated 2026-12-21.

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

[`render.yml`](.github/workflows/render.yml) also drew the maps with separate relations. Six of eight pictures are identical to those with lists, byte for byte ([hashes](results/pictures.txt)). In the other two, both of Utah, only names and shields that compete for the same place differ. The renderer places those of one view differently each time, even with the same map.

Upstream writes a relation with several modes only if it also has a tag such as `operator`, `colour` or `osmc:symbol`: a rule for that tag then loads its members. It gets one route object, with the first mode in the list.

## Complete maps compared

<!-- maps -->

| Region | Map objects | POIs | Roads | Lists | Not in upstream | Not in patch | Differ from upstream | Unexplained | Differ from separate relations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| niedersachsen | 15,552,175 | 1,392,555 | 2,034,608 | 7 | 3 | 0 | 1,754 | 0 | 0 |
| new-york | 14,424,001 | 1,163,059 | 2,161,456 | 94 | 69 | 4 | 9,538 | 0 | 0 |
| michigan | 9,669,751 | 824,820 | 2,288,988 | 99 | 18 | 0 | 5,987 | 0 | 0 |
| slovakia | 8,291,126 | 819,447 | 1,241,064 | 0 | 0 | 0 | 0 | 0 | 0 |
| oberbayern | 7,117,106 | 739,958 | 1,126,978 | 3 | 3 | 0 | 2,916 | 0 | 0 |
| new-south-wales | 7,073,471 | 1,087,077 | 1,337,361 | 8 | 6 | 3 | 10,272 | 0 | 0 |
| east-midlands | 5,336,358 | 438,732 | 798,792 | 12 | 11 | 3 | 5,652 | 0 | 0 |
| utah | 4,090,222 | 413,534 | 835,340 | 59 | 45 | 0 | 11,955 | 0 | 0 |
| schwaben | 3,592,612 | 324,052 | 650,576 | 1 | 1 | 0 | 28 | 0 | 0 |
| unterfranken | 2,791,164 | 268,549 | 413,363 | 3 | 0 | 0 | 535 | 0 | 0 |
| mittelfranken | 2,703,859 | 275,830 | 423,946 | 0 | 0 | 0 | 0 | 0 | 0 |
| niederbayern | 2,635,814 | 225,357 | 392,554 | 0 | 0 | 0 | 0 | 0 | 0 |
| north-east-england | 2,445,454 | 218,162 | 355,036 | 17 | 0 | 0 | 3,057 | 0 | 0 |
| oberpfalz | 2,388,212 | 198,571 | 394,017 | 0 | 0 | 0 | 0 | 0 | 0 |
| oberfranken | 2,314,433 | 240,945 | 366,434 | 0 | 0 | 0 | 0 | 0 | 0 |
| new-hampshire | 1,763,782 | 156,393 | 399,570 | 29 | 24 | 0 | 1,311 | 0 | 0 |

<!-- /maps -->

- *Lists*: route relations with several modes, or with several networks for their mode. *Not in upstream* and *not in patch*: those for which the apps find no route.
- *Differ from upstream*: objects that are only in one of the two maps, so a changed object counts twice. *Unexplained*: those that aren't one of these: a member way or node or a route object of a relation with lists, a road through a member node, a low-zoom line that is only divided in another way, or a street or color that upstream's code changes too when the relations are separate (see below).
- *Not in patch*: these relations can't be opened as separate relations either. Four have no ways as members. For the other six the generator logs that they are incomplete, and OsmAnd leaves out such relations, with lists or without ([`missing.txt`](results/missing.txt)).
- *Differ from separate relations*: differences between the map of this extract and the map of the same extract with one relation per mode.

Of these 332 relations, 305 give at least two routes when they are split into one relation per mode. The other 27 are the ten that are *not in patch* and 17 with fewer than two modes that OsmAnd supports, such as `hiking;biking`. Of the 305, upstream has no route for 167 and only one mode for 138. The patch has every route of all 305 ([`count_routes.py`](scripts/count_routes.py), [result](results/routes.txt)).

## Effects on other objects

Adding a route to OpenStreetMap can change a few other objects in OsmAnd's map. This change adds routes, so it has the same effects, and so do separate relations with upstream's own code. These are the kinds found in the 16 regions. [Limits](#limits) explains the first and the last.

### Eight POIs get another street in their address

OsmAnd finds the street of a POI from the roads around it, and the result can depend on the POIs before it. The map itself looks the same.

| Before: Parker Lane. After: Barlow Street | Before: 44th Street Southwest. After: none |
| --- | --- |
| <img src="images/effect-street-barlow.png" width="400" alt="A garden at the corner of Parker Lane and Barlow Street"> | <img src="images/effect-street-kent.png" width="400" alt="A small bridge on a trail, a block away from 44th Street Southwest"> |

<sub>Barlow Street Forest in Sydney, and a bridge of the Kent Trails in Michigan, which is about 150 m from that street. The circles were added.</sub>

| POI | Before | After |
| --- | --- | --- |
| Barlow Street Forest, Sydney | Parker Lane | Barlow Street |
| Halvorsen Park, Sydney | Zanana Street | Bundarra Street |
| The Illawarra Grammar School, New South Wales | St Johns Avenue | Western Avenue |
| Caltex Newcastle Terminal, New South Wales | Arthur Street | Mary Street |
| Goodwill Donation Express, New York | Mohawk Avenue | Hoosick Road |
| Bet Yaakov Ateret Torah High School, New York | East 9th Street | Coney Island Avenue |
| Cycling node "Worth Avenue", New York | Vapor Trail | Worth Avenue |
| Kent Trails bridge, Michigan | 44th Street Southwest | none |

### Some lines on overview zooms are divided differently

Below zoom 13, OsmAnd joins touching ways with equal tags into one line. A way that is now part of a route no longer joins its neighbours, so some lines start and end elsewhere. The roads look the same, but a number or name along them can move, appear or disappear.

| Before | After |
| --- | --- |
| <img src="images/effect-lines-before.png" width="400" alt="Gwydir Highway with its number B76 in the middle"> | <img src="images/effect-lines-after.png" width="400" alt="The same road with the number B76 further west"> |

<sub>Gwydir Highway in New South Wales at zoom 10. The Bicentennial National Trail follows a short part of it, so the highway is now three lines, and its number B76 moves.</sub>

### 36 ways get a color tag that isn't drawn

OsmAnd leaves out some color tags until a route in the same map makes the color known. No rendering style of OsmAnd uses the tags in question, `hiking_osmc_waycolor` and `route_hiking_2_colour`, so the trails look the same.

| Before | After |
| --- | --- |
| <img src="images/effect-color-before.png" width="400" alt="River Descent Tracks in blue"> | <img src="images/effect-color-after.png" width="400" alt="The same trails in the same blue"> |

<sub>River Descent Tracks near Canberra with hiking routes on. The two pictures are identical.</sub>

In New South Wales these are 14 ways of the New England Highway hiking relation, nine of River Descent Tracks, four of Dairy Farmers Hill Circuit and three of Doyle Loop and Kunzea Track. In New York they are six ways of History Loop and Red Loop.

[`effects.yml`](.github/workflows/effects.yml) drew each view three times with each map ([hashes](results/effects-pictures.txt)), because the renderer places some labels differently each time. Map data © OpenStreetMap contributors.

## Cost

<!-- cost -->

| Region | Runs each | Upstream | Patch | Patch / upstream, per runner | Peak memory, upstream | Peak memory, patch | File size |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| slovakia | 2 | 2782 (2773–2791) s | 2800 (2777–2823) s | +0.1%, +1.1% | 10.7 (10.6–10.7) GB | 10.7 (10.7–10.7) GB | 741.0 → 741.0 MB (+0.00%) |
| michigan | 4 | 2643 (2601–2676) s | 2653 (2600–2688) s | +0.1%, +0.5% | 10.7 (10.6–10.7) GB | 10.7 (10.6–10.7) GB | 680.4 → 680.8 MB (+0.05%) |
| new-south-wales | 2 | 2296 (1960–2631) s | 2299 (1948–2650) s | +0.7%, -0.6% | 10.7 (10.7–10.7) GB | 10.7 (10.7–10.7) GB | 644.8 → 645.9 MB (+0.18%) |
| oberbayern | 2 | 1987 (1594–2379) s | 2002 (1627–2378) s | +2.0%, -0.0% | 10.7 (10.7–10.7) GB | 10.7 (10.7–10.7) GB | 583.3 → 583.4 MB (+0.03%) |
| east-midlands | 1 | 1302 s | 1288 s | -1.1% | 10.6 GB | 10.6 GB | 361.7 → 362.2 MB (+0.12%) |
| utah | 4 | 1029 (856–1215) s | 1036 (863–1211) s | +0.2%, +0.7% | 10.6 (10.6–10.6) GB | 10.6 (10.5–10.6) GB | 353.8 → 355.0 MB (+0.35%) |
| schwaben | 1 | 925 s | 938 s | +1.4% | 10.6 GB | 10.6 GB | 283.6 → 283.6 MB (-0.00%) |
| unterfranken | 1 | 500 s | 495 s | -1.0% | 10.6 GB | 10.6 GB | 234.1 → 234.1 MB (+0.01%) |
| mittelfranken | 1 | 693 s | 686 s | -1.1% | 10.6 GB | 9.0 GB | 231.6 → 231.6 MB (+0.00%) |
| oberfranken | 1 | 681 s | 680 s | -0.1% | 10.6 GB | 8.8 GB | 218.6 → 218.6 MB (+0.00%) |
| niederbayern | 1 | 679 s | 682 s | +0.4% | 7.4 GB | 8.4 GB | 208.5 → 208.5 MB (+0.00%) |
| oberpfalz | 1 | 655 s | 657 s | +0.2% | 7.6 GB | 9.4 GB | 203.2 → 203.2 MB (+0.00%) |
| north-east-england | 5 | 564 (555–582) s | 569 (562–581) s | +4.6%, +0.5%, -0.4% | 7.3 (6.9–7.4) GB | 7.3 (6.9–7.5) GB | 195.5 → 195.7 MB (+0.13%) |
| new-hampshire | 4 | 426 (419–429) s | 424 (419–434) s | -0.2%, +0.5% | 7.5 (6.3–7.8) GB | 7.8 (7.0–8.5) GB | 139.8 → 139.9 MB (+0.07%) |

<!-- /cost -->

The maps of New York and Niedersachsen, made with a swap file, grow from 1,212.5 to 1,213.1 MB (+0.05%) and from 1,245.6 to 1,245.7 MB (+0.01%).

Seconds and memory are medians with the range. Each runner made the maps of both versions one after the other, and half of the runners started with the patch. North-east England was timed again on two more runners ([`times.yml`](.github/workflows/times.yml)), because the patch took 4.6% longer in the first pair of runs. Peak memory is that of the whole process with a 10 GB heap limit, which Java fills before it collects garbage, so it says little about small differences.

The change needs slightly more memory, which matters if a map only just fits. Niedersachsen, the largest map here, is at the limit of a 13 GB heap: upstream finished once, with 13,306 of 13,312 MiB in use after a garbage collection, while the patch ran out of memory twice and the patch on separate relations once ([logs](results/memory/niedersachsen-13g.txt)). With 18 GB all three finished.

To see how much more it is, [`memory.yml`](.github/workflows/memory.yml) samples the live Java heap while the R-trees of the map are packed, the step in which these runs failed. Java collects all garbage before each sample. [All samples](results/memory) are in bytes:

| Region | Lists | Live heap when the step begins, upstream | Patch | Difference | Highest sample, upstream | Patch |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| niedersachsen | 7 | 12,462 MiB | 12,464 MiB | +1.4 MiB (+0.01%) | 13,183 MiB | 13,163 MiB |
| utah | 59 | 5,185 MiB | 5,191 MiB | +6.1 MiB (+0.12%) | 5,413 MiB | 5,414 MiB |

The samples are up to 19 seconds apart, so the highest ones miss short peaks and differ by chance. They don't show how large the heap must be.

Drawing takes as long as before. [`render_time.sh`](scripts/render_time.sh) drew four views of each trail six times with either map, which includes starting the renderer and reading the map: about 2.0 s for Utah ([times](results/utah/render-times.txt)) and 2.2 s for New Hampshire ([times](results/new-hampshire/render-times.txt)), with medians at most 0.02 s apart, less than the spread of either.

## Tests

[`tests.txt`](results/tests.txt): the test suites of the four Java modules pass with and without the change (23 of their tests are skipped in both). On upstream's code, 66 of the 252 new test results fail.

Two modes of one route type, such as `bicycle;mtb` and `hiking;running`, need different `route_id`s, because the apps join all geometry with the same `route_id` and `route_type`. [`two_modes.sh`](scripts/two_modes.sh) makes small maps with such routes and opens them ([results](results/two-modes/opened.txt)). A route with a name and `ref` opens at twice its length there, with one relation and with two: the apps also join routes that share both. This only happens to lines of a few points, because the apps remove most repeated points.

## After the rebase

The branch was rebased onto a newer upstream `master` after the 16 regions had been compared. The only conflict was in `RelationTagsPropagation`: upstream now also writes the names of areas along their borders, with the tags of the relation, which the change had moved into a loop. The rest of the change is the same.

These checks were repeated with the rebased branch, and with the OsmAnd and OsmAnd-resources of that day ([`rebased.yml`](.github/workflows/rebased.yml), [`tests.yml`](.github/workflows/tests.yml)):

- The test suites of the four modules pass with and without the change, and the same 66 results of the new test fail on upstream's code ([`tests.txt`](results/rebased/tests.txt)).
- New Hampshire, Utah, North-east England and Unterfranken, with 108 of the 332 relations: again no difference between the maps with lists and with separate relations, none that is unexplained against upstream, and the same map, including all ids, from upstream's code on separate relations ([results](results/rebased)).

The other 12 regions, the times and the memory weren't repeated.

## How the comparison works

[`compare.yml`](.github/workflows/compare.yml), [`large.yml`](.github/workflows/large.yml) and [`districts.yml`](.github/workflows/districts.yml) make three complete maps (map, address, POI, transport and routing) of each region. [`compare_again.yml`](.github/workflows/compare_again.yml) then compared all of them with the final scripts:

| Map | Code | Extract |
| --- | --- | --- |
| base | upstream | as downloaded |
| patch | this change | as downloaded |
| separate | this change | every relation with lists rewritten as one relation per mode by [`split_relations.py`](scripts/split_relations.py) |

The regions are divided like OsmAnd's own maps, so Bavaria is seven maps. The maps of Niedersachsen and New York need more than the 16 GB of these runners, so they were made with a swap file and their times aren't listed. The two English regions are cut with OsmAnd's boundaries. One map of all of Bavaria or England is more than a 16 GB runner can make: Java ran out of memory with a 10 GB heap, upstream and patch alike.

[`ObfCompare.java`](scripts/ObfCompare.java) decodes every map object at every zoom level, every POI and every road, with all tags, names and coordinates, and lists those that aren't in both files. Address and transport sections are compared byte for byte.

- **base and patch**: [`explain.py`](scripts/explain.py) checks that every difference comes from a relation with lists. Below zoom 13 OsmAnd joins touching ways with equal tags into one line, and a way that gets route tags no longer joins its neighbours. This part is a heuristic, and the comparison with separate relations is the stricter one. Such lines must be covered completely by lines of the other map with the same main tags and zooms, within the 3 pixels that OsmAnd simplifies lines by. Their other tags may only differ in that one of the lines has fewer, because joined lines keep only the names they have in common, or those of the first way if they share a name in one language. A line may also run along a way of a relation with lists: a line of the patch only if that way has all its tags. Nodes that are members get the tags of the route too, as in any route relation, and OsmAnd stores the tags of a node with the roads through it.
- **patch and separate**: nothing may differ, apart from relation ids and the ids generated for route objects.
- **upstream and patch without lists**: [`ordinary.yml`](.github/workflows/ordinary.yml) makes a map from the separate relations with upstream's code too. Every object must be the same as in the map of the patch, including all ids. That is so in the seven regions tried: New Hampshire, Utah, Michigan, New York, New South Wales, Slovakia and Niedersachsen (`without-lists.txt` in their results). The files still differ in some bytes, as the last line of each result says.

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

Four things in upstream needed care, in both versions alike:

- Java shuffles `Set.of(...)` at every start, and upstream uses the first match in `ClickableWayTags.CLICKABLE_TAGS` for the shield of a way. Two maps from the same code therefore differ on ways with both `mtb:scale` and `piste:type`. [`fixed_order.sh`](scripts/fixed_order.sh) gives Java a fixed order.
- In a clean checkout, `collectMdpiIcons` deletes the `activities.json` that `collectActivities` has just copied, and all routes get `route_type=other`. [`build.sh`](scripts/build.sh) runs the two tasks in the order that keeps it.
- The street in a POI's address can depend on the POIs before it, probably because `IndexPoiCreator` looks up all streets with one `RoutingContext`, which unloads roads when it reaches its memory limit. The change adds POIs for routes, so another POI can get another street or none. This happened to eight POIs in Michigan, New South Wales and New York, one of which has no street now.
- OsmAnd writes some route colors only if another relation in the same map has made them known. A blue `colour` colors a hiking route only if there is also a hiking relation with a blue `osmc:symbol`, and `colour=Purple` counts only if another relation has `colour=purple`. With this change, a relation with lists can be the first such relation. In New South Wales it is the Great Blue Mountains Trail (`bicycle;foot`), which gives 30 ways of other routes the tag for blue. In New York, six ways of other trails get the one for purple. [Neither is drawn](#36-ways-get-a-color-tag-that-isnt-drawn).

`explain.py` counts the last two apart. They are effects of the separate relations too, and upstream's own code makes the same ones from those (see `ordinary.yml` above).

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
