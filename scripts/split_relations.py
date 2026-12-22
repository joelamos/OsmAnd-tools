"""Rewrite an extract so that every route relation with lists becomes one relation per mode.

split_relations.py in.osm.pbf out.osm.pbf [-list relations.json]

This is the control for the comparison: it is written independently of the patch, from the tagging rules alone.
The first mode (in alphabetical order of OsmAnd's name for it) keeps the id. The others get the next free ids, so that
OsmAnd reads them in the same order.
"""
import argparse
import json
import osmium

HIKING = {'foot', 'walking', 'hiking'}
CYCLING = {'bicycle', 'mtb'}
CN = ['icn', 'ncn', 'rcn', 'lcn']
WN = ['iwn', 'nwn', 'rwn', 'lwn']


def values(text):
    return list(dict.fromkeys(v.strip() for v in (text or '').split(';') if v.strip()))


def split(tags):
    """One tag dict per mode, or None if the relation has no lists that matter."""
    if tags.get('type') != 'route' or 'route' not in tags:
        return None
    modes, networks = values(tags['route']), values(tags.get('network'))
    cycling = [n for n in CN if n in networks]
    walking = [n for n in WN if n in networks]
    if ';' not in tags['route']:
        own = cycling if modes[0] in CYCLING else walking if modes[0] in HIKING else []
        if len(networks) < 2 or not own:
            return None
    routes = {}
    for m in modes:
        name = 'hiking' if m in HIKING else m
        if name not in routes or m == name:
            routes[name] = m
    other = list(networks)
    if set(routes) & CYCLING:
        other = [n for n in other if n not in CN]
    if 'hiking' in routes:
        other = [n for n in other if n not in WN]
    result = []
    for name, m in sorted(routes.items()):
        own = cycling if name in CYCLING else walking if name == 'hiking' else []
        t = dict(tags, route=m)
        t.pop('network', None)
        if own or other:
            t['network'] = own[0] if own else ';'.join(other)
        result.append(t)
    return result


class Ids(osmium.SimpleHandler):
    def __init__(self):
        super().__init__()
        self.ids, self.found = set(), []

    def relation(self, r):
        self.ids.add(r.id)
        parts = split({t.k: t.v for t in r.tags})
        if parts:
            self.found.append(dict(id=r.id, route=r.tags['route'], network=r.tags.get('network'), name=r.tags.get('name'),
                                   ways=sorted({m.ref for m in r.members if m.type == 'w'}),
                                   nodes={m.ref: None for m in r.members if m.type == 'n'}, # with their coordinates
                                   separate=[]))


class Write(osmium.SimpleHandler):
    def __init__(self, writer, ids):
        super().__init__()
        self.w, self.ids, self.found = writer, ids.ids, {f['id']: f for f in ids.found}
        self.nodes = [f['nodes'] for f in ids.found]
        self.members = {n for f in self.nodes for n in f}

    def node(self, n):
        self.w.add_node(n)
        if n.id in self.members:
            for f in self.nodes:
                if n.id in f:
                    f[n.id] = [n.location.lat, n.location.lon]

    def way(self, w):
        self.w.add_way(w)

    def relation(self, r):
        parts = split({t.k: t.v for t in r.tags})
        if not parts:
            self.w.add_relation(r)
            return
        rid = r.id
        for i, t in enumerate(parts):
            while i and rid in self.ids:
                rid += 1
            self.ids.add(rid)
            self.found[r.id]['separate'].append([t['route'], t.get('network'), rid])
            self.w.add_relation(r.replace(id=rid, tags=t))


a = argparse.ArgumentParser()
a.add_argument('source')
a.add_argument('target')
a.add_argument('-list')
o = a.parse_args()
ids = Ids()
ids.apply_file(o.source)
writer = osmium.SimpleWriter(o.target, overwrite=True)
Write(writer, ids).apply_file(o.source)
writer.close()
if o.list:
    json.dump(ids.found, open(o.list, 'w'), indent=1, ensure_ascii=False)
print(len(ids.found), 'relations with lists,', sum(len(f['separate']) for f in ids.found), 'separate relations')
