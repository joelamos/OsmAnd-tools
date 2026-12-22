"""Check that every difference found by ObfCompare belongs to a relation with lists.

Below zoom 13 OsmAnd joins touching ways with equal tags into one line. A way that gets the tags of a route no longer
joins its neighbours, so their line is cut there, and the pieces can join in another order. Such lines count as explained
if they touch the end of a way that belongs to a relation with lists, or a line that is explained this way.

explain.py relations.json differences.gz [-show relation_id]
"""
import collections
import gzip
import json
import sys

rels = {r['id']: r for r in json.load(open(sys.argv[1]))}
ways = {w: r['id'] for r in rels.values() for w in r['ways']}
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
        # the OSM id is in the upper bits
        way = int(id_) >> {'map': 7, 'road': 6, 'poi': 1}[kind] if id_ != 'route' else None
        what, ok = kind + ' way', way in ways
        changed[(kind, id_, geo)].setdefault(sign, set()).update(t)
    count[sign + what] += 1
    if not ok:
        unexplained.append(line)
for (kind, id_, geo), c in changed.items():
    for sign, other in ('-', '+'), ('+', '-'):
        for x in c.get(sign, set()) - c.get(other, set()):
            k, _, v = x.partition('=')
            tags[(kind, sign, k, v if k in ('network',) or k.endswith('_network') else '*')] += 1
# low-zoom lines that touch a changed way, directly or through each other
def points(geo):
    return [tuple(int(x) for x in p.split(',')) for p in geo.split('[')[0].split(' ')[1:]]
def near(p):
    x, y = p[0] // 64, p[1] // 64
    return [(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
touched = {(p[0] // 64, p[1] // 64) for kind, id_, geo in changed if kind == 'map' and int(id_) >> 7 in ways
           for p in (points(geo)[0], points(geo)[-1])}
cut, rest, more = [], unexplained, True
while more:
    more, left = False, []
    for line in rest:
        kind, _, t, geo = line[1:].rstrip('\n').split('\t')
        if kind == 'map' and 'route_id=' not in t and int(geo.split(' ')[0].split('-')[1]) < 13 and ' area' not in geo \
                and any(c in touched for p in points(geo) for c in near(p)):
            touched.update((p[0] // 64, p[1] // 64) for p in (points(geo)[0], points(geo)[-1]))
            cut.append(line)
            more = True
        else:
            left.append(line)
    rest = left
unexplained = rest
only = sum(1 for c in changed.values() if len(c) == 1)
print(dict(count))
print('ways with a changed object:', len({(k, i) for k, i, g in changed}), '| objects without a counterpart of the same geometry:', only)
for k, n in sorted(tags.items(), key=lambda x: (x[0][0], x[0][2], x[0][1])):
    print('%6d %s %s%s=%s' % (n, *k))
print('low-zoom lines cut at such a way:', len(cut))
print('NOT EXPLAINED:', len(unexplained))
for u in unexplained[:20]:
    print('  ', u[:400].rstrip())
sys.exit(bool(unexplained))
