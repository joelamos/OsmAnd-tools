"""Why do the apps find no route for some relations with lists, even with the patch?

missing.py <dir with a results-* and times-* folder per artifact>: prints for each of them the number of members that are
ways, and what the generator's logs say about it, with upstream, the patch, and the patch on separate relations
"""
import glob
import gzip
import json
import os
import re
import sys

for f in sorted(glob.glob(sys.argv[1] + '/results-*/*/opened-patch.txt')):
    region = os.path.basename(os.path.dirname(f))
    rels = {r['id']: r for r in json.load(open(os.path.dirname(f) + '/relations.json'))}
    missing = [int(re.match(r'O(\d+)', line)[1]) for line in open(f) if 'not found' in line]
    logs = {}
    for log in glob.glob('%s/times-%s-[0-9]*/*.log.gz' % (sys.argv[1], region)) if missing else []:
        logs.setdefault(re.search(r'\d+-(\w+)\.log', log)[1], []).append(gzip.open(log, 'rt', errors='replace').read())
    for i in missing:
        r = rels[i]
        print('%s %d %s, route=%s: %d ways as members' % (region, i, r['name'], r['route'], len(r['ways'])))
        for version in ('base', 'patch', 'separate'):
            for mode, network, part in r['separate'] if version == 'separate' else [(r['route'], r['network'], i)]:
                lines = {line for text in logs.get(version, []) for line in re.findall(r'(?m)^.*\bRoute relation %d is incomplete.*$' % part, text)}
                print('    %-8s %s %s: %s' % (version, part, mode, '; '.join(sorted(lines)) or 'nothing logged'))
