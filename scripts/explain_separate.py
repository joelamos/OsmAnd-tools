"""Compare the routes of the patch with those of separate relations, and explain what else differs between the two maps.

explain_separate.py <results dir of compare.sh>

OsmAnd loads the members of a relation if a rule in rendering_types.xml matches one of its tags, such as operator or
route=bicycle. No rule matches route=inline_skates, so OsmAnd leaves such a relation out if it has no other matching tag.
In route=bicycle;inline_skates the other mode loads the members, and the patch writes both routes. That is the only
accepted difference: routes of modes without a rule, for which the separate relation gave nothing at all.
"""
import collections
import gzip
import json
import re
import sys

# IndexRouteRelationCreator.FILTERED_TAGS, and those of them for which there is a rule
SUPPORTED = ('hiking bicycle foot mtb piste ski horse running snowmobile fitness_trail canoe canyoning motorboat boat waterway '
             'inline_skates via_ferrata walking ferrata').split()
RULES = {'hiking', 'foot', 'walking', 'bicycle', 'mtb', 'horse', 'running', 'fitness_trail', 'piste', 'ski'}

d = sys.argv[1]
relations = json.load(open(d + '/relations.json'))


def opened(version):
    """Routes by the number in their route_id: [(route_id, everything else)]"""
    res = collections.defaultdict(list)
    for line in open(d + '/opened-%s.txt' % version):
        route_id, _, rest = line.rstrip('\n').partition(' | ')
        res[int(route_id[1:])] += [] if rest == 'not found' else [(route_id, rest)]
    return res


base, patch, separate = opened('base'), opened('patch'), opened('separate')
for name, routes in ('upstream', base), ('patch', patch):
    print('%s: %d of %d relations with lists not found, %d routes opened' % (
        name, sum(not routes[r['id']] for r in relations), len(relations), sum(len(x) for x in routes.values())))
problems, extra = [], {}
for r in relations:
    def untapped(route):  # an extra route is also listed when another one is tapped
        return route[1] if not ids else route[1].partition(' | tap: ')[0]
    alone = [mode for mode, _, id_ in r['separate'] if not separate[id_] and any(mode.startswith(s) or mode.endswith(s) for s in SUPPORTED)]
    ids = [] if not alone else ['?']
    left = collections.Counter(untapped(x) for _, _, id_ in r['separate'] for x in separate[id_])
    more = []
    for route in patch[r['id']]:
        if left[untapped(route)]:
            left[untapped(route)] -= 1
        else:
            more.append(route)
    if +left or len(more) > len(alone) or RULES & set(alone):
        problems.append('%d %s: separate %s, patch %s' % (r['id'], r['route'], dict(+left), more))
    for route_id, rest in more:
        extra[route_id] = rest
        print('only with the list: %s | %s | %s' % (route_id, r['route'], rest))
differences = collections.Counter()
for line in gzip.open(d + '/lists-separate.gz', 'rt', encoding='utf8'):
    fields = line.rstrip('\n').split('\t')
    route = re.sub('^route_id=', '', fields[4]) if len(fields) > 4 else None
    if line[0] == '-' and route in extra:
        differences[fields[0][1:] + ' objects of these routes'] += 1
    else:
        problems.append(line[:1500].rstrip('\n'))
print('patch and separate: %d relations open the same routes, with the same networks and lengths, %d have more; %s' % (
    len(relations) - len({int(x[1:]) for x in extra}), len({int(x[1:]) for x in extra}), dict(differences) or 'no other differences'))
print('NOT EXPLAINED:', len(problems))
for p in problems[:40]:
    print('  ', p)
sys.exit(bool(problems))
