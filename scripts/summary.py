"""Print the tables of the README from the results of compare.yml.

summary.py <dir with a results-* and times-* folder per artifact>
"""
import collections
import glob
import gzip
import json
import os
import re
import statistics
import sys

d = sys.argv[1]
print('| Region | Map objects | POIs | Roads | Lists | Not in upstream | Not in patch | Differ from upstream | Unexplained | Differ from separate relations |')
print('| --- | ' + '---: | ' * 9)
for f in sorted(glob.glob(d + '/results-*/*/comparison.txt'), key=lambda f: -int(re.search(r'map objects: \d+, (\d+)', open(f).read())[1])):
    t, r = open(f).read(), os.path.dirname(f)
    n = {k: int(re.search(k + r' objects: \d+, (\d+)', t)[1]) for k in ('map', 'poi', 'road')}
    lines = sum(1 for _ in gzip.open(r + '/upstream-patch.gz'))
    same = re.findall(r'NOT EXPLAINED: (\d+)', t)[1]
    more = re.search(r', (\d+) have more;', t)[1]
    if more != '0':
        print(os.path.basename(r) + ': relations with more routes than separate relations: ' + more, file=sys.stderr)
    missing = {v: sum('not found' in x for x in open(r + '/opened-%s.txt' % v)) for v in ('base', 'patch')}
    rels = json.load(open(r + '/relations.json'))
    print('| %s | %s | %d | %d | %d | %s | %s | %s |' % (os.path.basename(r), ' | '.join('{:,}'.format(n[k]) for k in ('map', 'poi', 'road')),
          len(rels), missing['base'], missing['patch'], '{:,}'.format(lines), re.search(r'NOT EXPLAINED: (\d+)', t)[1], same))
print()
runs = collections.defaultdict(lambda: collections.defaultdict(list))
swap = []
for f in sorted(glob.glob(d + '/times-*/generation.txt')):
    region = re.match(r'times-(.*)-\d+$', os.path.basename(os.path.dirname(f)))[1]
    pair = collections.defaultdict(list)
    for line in open(f):
        v = dict(x.split('=') for x in line.split() if '=' in x)
        version = line.split()[1]
        runs[region][version].append(v)
        pair[version].append(float(v['seconds']))
        if v['swap_mb'] != '0':
            swap.append(f)
    if pair['base'] and pair['patch']:
        runs[region]['ratio'].append(statistics.mean(pair['patch']) / statistics.mean(pair['base']))
print('| Region | Runs each | Upstream | Patch | Patch / upstream, per runner | Peak memory, upstream | Peak memory, patch | File size |')
print('| --- | ' + '---: | ' * 7)
for region, r in sorted(runs.items(), key=lambda x: -int(x[1]['base'][0]['bytes'])):
    def col(v, k, div=1, digits=0):
        x = [float(i[k]) / div for i in r[v]]
        return '%.*f' % (digits, statistics.median(x)) + (' (%.*f–%.*f)' % (digits, min(x), digits, max(x)) if len(x) > 1 else '')
    b, p = int(r['base'][0]['bytes']), int(r['patch'][0]['bytes'])
    print('| %s | %d | %s s | %s s | %s | %s GB | %s GB | %s → %s MB (%+.2f%%) |' % (region, len(r['base']), col('base', 'seconds'), col('patch', 'seconds'),
          ', '.join('%+.1f%%' % (100 * (x - 1)) for x in r['ratio']) or 'different runners', col('base', 'rss_mb', 1024, 1),
          col('patch', 'rss_mb', 1024, 1), '%.1f' % (b / 1e6), '%.1f' % (p / 1e6), 100 * (p - b) / b))
print('\nRuns that swapped:', swap or 'none')
