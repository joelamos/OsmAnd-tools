"""Check that every difference found by ObfCompare belongs to a relation with lists.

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
        # OsmAnd keeps the OSM id in the upper bits; map objects use one more bit than roads
        way = int(id_) >> (7 if kind == 'map' else 6) if id_ != 'route' else None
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
only = sum(1 for c in changed.values() if len(c) == 1)
print(dict(count))
print('ways with a changed object:', len({(k, i) for k, i, g in changed}), '| objects without a counterpart of the same geometry:', only)
for k, n in sorted(tags.items(), key=lambda x: (x[0][0], x[0][2], x[0][1])):
    print('%6d %s %s%s=%s' % (n, *k))
print('NOT EXPLAINED:', len(unexplained))
for u in unexplained[:20]:
    print('  ', u[:400].rstrip())
sys.exit(bool(unexplained))
