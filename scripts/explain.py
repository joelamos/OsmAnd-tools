"""Check that every difference found by ObfCompare belongs to a relation with lists: one of its route objects, a way or node
that is a member of it, or a road through such a node, because OsmAnd stores the tags of nodes with the road.

Two other kinds of difference are counted separately. ordinary.yml checks that upstream's code makes the same ones from
the extract with separate relations.
- OsmAnd looks up the nearest street of a POI that has a name but no address. All these searches share a cache of limited
  size, so a few results depend on the POIs before them.
- OsmAnd derives hiking_osmc_waycolor=blue from the colour of a route, but writes it only if the map also has a hiking
  relation with a blue osmc:symbol. A relation with lists can be the first one.

Below zoom 13 OsmAnd joins touching ways with equal tags into one line. A way that gets the tags of a route no longer
joins its neighbours, so their line is cut there, and the pieces can join in another order. Such a line counts as explained
if lines with the same main tags and zooms in the other file cover it completely. Of all other tags, one of the two lines
may have fewer, because joined lines keep only the names they have in common. Only a line of the first file may have parts that are not covered, and only along a way
that belongs to a relation with lists.

explain.py relations.json differences.gz [-show relation_id]
"""
import collections
import gzip
import json
import math
import re
import sys

rels = {r['id']: r for r in json.load(open(sys.argv[1]))}
ways = {w for r in rels.values() for w in r['ways']}
nodes = {int(n): p for r in rels.values() for n, p in r['nodes'].items()}
CELL_NODE = 64 # OsmAnd rounds the coordinates of roads to 16


def tile31(lat, lon):
    n = 1 << 31
    return int((lon + 180) / 360 * n), int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)


places = {(x // CELL_NODE + i, y // CELL_NODE + j) for x, y in (tile31(*p) for p in nodes.values() if p) for i in (-1, 0, 1) for j in (-1, 0, 1)}


def without_node_tags(line):
    """A road without the tags of the nodes that are members, or a POI without its street."""
    kind, id_, t, geo = line[1:].rstrip('\n').split('\t')
    if kind == 'road':
        geo = re.sub(r'(\d+),(\d+)\[[^\]]*\]', lambda m: '%s,%s' % m.groups() if (int(m[1]) // CELL_NODE, int(m[2]) // CELL_NODE) in places else m[0], geo)
    elif kind == 'poi':
        t = '|'.join(x for x in t.split('|') if not x.startswith(('addr_street=', 'addr_housenumber=')))
    return kind, id_, t, geo


show = int(sys.argv[4]) if len(sys.argv) > 4 else None
count, unexplained, changed, tags = collections.Counter(), [], collections.defaultdict(dict), collections.Counter()
for line in gzip.open(sys.argv[2], 'rt', encoding='utf8'):
    sign, (kind, id_, t, geo) = line[0], line[1:].rstrip('\n').split('\t')
    t = t.split('|')
    route = [x[10:] for x in t if x.startswith('route_id=O')]
    if route:
        what, ok = kind + ' route', int(route[0]) in rels
        if show and int(route[0]) == show and kind == 'map':
            print(sign, geo.split(' ')[0], ' '.join(x for x in t if x.split('=')[0] in ('main:route_type', 'route_activity_type', 'network', 'ref', 'shield_text')))
    else:
        # the OSM id is in the upper bits, and the last bit is 0 for a node
        node, osm = id_ != 'route' and int(id_) % 2 == 0, int(id_) >> {'map': 7, 'road': 6, 'poi': 1}[kind] if id_ != 'route' else None
        what, ok = kind + (' node' if node else ' way'), osm in (nodes if node else ways)
        changed[(kind, id_, geo)].setdefault(sign, set()).update(t)
    count[sign + what] += 1
    if not ok:
        unexplained.append(line)
# roads and POIs that are the same otherwise
pairs, streets, colours = collections.defaultdict(set), [], []
for line in unexplained:
    pairs[without_node_tags(line)].add(line[0])
for line in unexplained[:]:
    if line[1:4] != 'map' and pairs[without_node_tags(line)] == {'-', '+'}:
        unexplained.remove(line)
        if line[1:4] == 'poi':
            streets.append(line)
        else:
            count[line[0] + 'road through a node'] += 1
            count[line[0] + 'road way'] -= 1
# ways that only get a colour, if no changed object of the first file has it
WAYCOLOR = 'hiking_osmc_waycolor='
known = {x for line in gzip.open(sys.argv[2], 'rt', encoding='utf8') if line[0] == '-' for x in line.split('\t')[2].split('|') if x.startswith(WAYCOLOR)}
first = {line[1:] for line in unexplained if line[0] == '-' and WAYCOLOR not in line}
for line in unexplained[:]:
    colour = re.search(r'\b' + WAYCOLOR + r'\w+\|', line)
    if line[0] == '+' and line[1:4] == 'map' and colour and colour[0][:-1] not in known:
        without = line.replace(colour[0], '')
        if without[1:] in first:
            unexplained.remove(line)
            unexplained.remove('-' + without[1:])
            colours.append(line)
for (kind, id_, geo), c in changed.items():
    for sign, other in ('-', '+'), ('+', '-'):
        for x in c.get(sign, set()) - c.get(other, set()):
            k, _, v = x.partition('=')
            tags[(kind, sign, k, v if k in ('network',) or k.endswith('_network') else '*')] += 1
# Low-zoom lines: the same kinds of line must be in the same places in both files, except along the changed ways
CELL = 1 << 16


def points(geo):
    return [tuple(int(x) for x in p.split(',')) for p in geo.split('[')[0].split(' ')[1:] if p[0].isdigit()]


class Lines:
    """Finds out if a point is near one of the lines."""
    def __init__(self):
        self.cells = collections.defaultdict(list)

    def add(self, pts):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            for x in range((min(ax, bx) - CELL // 2) // CELL, (max(ax, bx) + CELL // 2) // CELL + 1):
                for y in range((min(ay, by) - CELL // 2) // CELL, (max(ay, by) + CELL // 2) // CELL + 1):
                    self.cells[x, y].append((ax, ay, bx, by))

    def near(self, x, y, limit):
        for ax, ay, bx, by in self.cells.get((x // CELL, y // CELL), ()):
            dx, dy = bx - ax, by - ay
            f = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy))) if dx or dy else 0
            if (ax + f * dx - x) ** 2 + (ay + f * dy - y) ** 2 <= limit ** 2:
                return True
        return False


def low_zoom_line(kind, geo):
    return kind == 'map' and ' area' not in geo and int(geo.split(' ')[0].split('-')[1]) < 13


def main_tags(t):
    return '|'.join(x for x in t.split('|') if x.startswith('main:'))


drawn, others = Lines(), collections.defaultdict(lambda: collections.defaultdict(Lines))
wanted = {(main_tags(t), geo.split(' ')[0]) for _, _, t, geo in (line.rstrip('\n').split('\t') for line in unexplained)}
for line in gzip.open(sys.argv[2], 'rt', encoding='utf8'):
    kind, id_, t, geo = line[1:].rstrip('\n').split('\t')
    if kind == 'map' and id_ != 'route' and int(id_) % 2 and int(id_) >> 7 in ways and ' area' not in geo:
        drawn.add(points(geo))
    if low_zoom_line(kind, geo) and (main_tags(t), geo.split(' ')[0]) in wanted:
        others[line[0], main_tags(t), geo.split(' ')[0]][t].add(points(geo))
cut, rest = [], []
for line in unexplained:
    kind, _, t, geo = line[1:].rstrip('\n').split('\t')
    ok = low_zoom_line(kind, geo) and len(points(geo)) > 1 and 'route_id=' not in t
    if ok:
        zooms, pts, tagset = geo.split(' ')[0], points(geo), set(t.split('|'))
        # OsmAnd leaves out points up to 3 pixels from the line, and rounds coordinates to 32
        limit = (3 << 24 - int(zooms.split('-')[1])) + 64
        # joined lines keep only the names they have in common; names and other tags can't be told apart here
        cover = [v for k, v in others['+' if line[0] == '-' else '-', main_tags(t), zooms].items()
                 if tagset <= set(k.split('|')) or tagset >= set(k.split('|'))]
        if line[0] == '-':
            cover.append(drawn)
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            n = max(abs(bx - ax), abs(by - ay)) // limit + 1
            for i in range(n + 1):
                x, y = int(ax + (bx - ax) * i / n), int(ay + (by - ay) * i / n)
                if not any(c.near(x, y, limit) for c in cover):
                    ok = False
    (cut if ok else rest).append(line)
unexplained = rest
only = sum(1 for c in changed.values() if len(c) == 1)
print(dict(count))
print('ways and nodes with a changed object:', len({(k, i) for k, i, g in changed}), '| objects without a counterpart of the same geometry:', only)
for k, n in sorted(tags.items(), key=lambda x: (x[0][0], x[0][2], x[0][1])):
    print('%6d %s %s%s=%s' % (n, *k))
print('low-zoom lines divided in another way, of the same kind in the same places:', len(cut))
print('POIs with another street:', len({line.split('\t')[1] for line in streets}))
for line in streets:
    print('  ', line[:400].rstrip())
print('ways of other relations with a colour that upstream leaves out:', len({line.split('\t')[1] for line in colours}),
      sorted({x for line in colours for x in line.split('\t')[2].split('|') if x.startswith(WAYCOLOR)}))
print('NOT EXPLAINED:', len(unexplained))
for u in unexplained[:20]:
    print('  ', u[:400].rstrip())
sys.exit(bool(unexplained))
