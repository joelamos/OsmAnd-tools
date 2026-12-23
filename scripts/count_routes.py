"""How many relations with lists does OsmAnd read, of those it could read?

count_routes.py <results dir>: counts the relations that give at least two routes when they are split into one relation per
mode (opened-separate.txt). The others can't show a difference between one mode and several: they are incomplete in the
extract, have no ways as members, or have fewer than two modes that OsmAnd supports, such as hiking;biking.
"""
import collections
import glob
import json
import re
import sys


def routes(f):
    """Number of routes that were opened, by relation id"""
    return collections.Counter(int(re.match(r'O0*(\d+)', line)[1]) for line in open(f) if 'not found' not in line and line[0] == 'O')


n = collections.Counter()
for d in sorted(glob.glob(sys.argv[1] + '/*/relations.json')):
    d = d[:-len('relations.json')]
    base, patch, separate = (routes(d + 'opened-%s.txt' % v) for v in ('base', 'patch', 'separate'))
    for r in json.load(open(d + 'relations.json')):
        n['relations with lists'] += 1
        modes = sum(separate[part[2]] for part in r['separate'])
        if modes < 2:
            n['left out here: %s as separate relations' % ('no route' if modes == 0 else 'one route')] += 1
            continue
        n['at least two routes as separate relations'] += 1
        n['    upstream: %s' % ('no route' if base[r['id']] == 0 else 'all routes' if base[r['id']] == modes else 'only %d route' % base[r['id']])] += 1
        n['    patch: %s' % ('all routes' if patch[r['id']] == modes else 'NOT ALL ROUTES')] += 1
for k, v in n.items():
    print('%4d %s' % (v, k))
