"""Write small extracts with routes that have two modes, and one that has six, once as one relation with lists and once as separate relations.

two_modes.py <dir>

OsmAnd's apps open a route with all geometry that has its route_id and route_type. bicycle;mtb and hiking;running have the
same route_type, so their two modes need different route_ids. The path is a short straight line, because the apps notice
most of the repeated points of a longer one. Every route is there with a name only, and with name and ref: the apps also
join routes that have the same name and ref. OsmAnd has no rule that loads the members of a relation for canoe and
inline_skates, so it leaves these two out, alone and in a list, unless the relation has a tag such as operator.
"""
import sys

ROUTES = [('bicycle;mtb', 'lcn', [('bicycle', 'lcn'), ('mtb', 'lcn')]),
          ('hiking;running', 'rwn', [('hiking', 'rwn'), ('running', None)]),
          ('bicycle;foot', 'rcn;rwn', [('bicycle', 'rcn'), ('foot', 'rwn')]),
          ('bicycle;mtb;foot;horse;running;canoe', None, [(m, None) for m in ('bicycle', 'canoe', 'foot', 'horse', 'mtb', 'running')]),
          ('bicycle;inline_skates', 'rcn', [('bicycle', 'rcn'), ('inline_skates', None)])]


def relation(id_, way, tags):
    return "<relation id='%d' version='1'><member type='way' ref='%d' role=''/>%s</relation>" % (
        id_, way, ''.join("<tag k='%s' v='%s'/>" % t for t in tags.items() if t[1]))


for file in ('lists', 'separate'):
    # the apps skip a map if the tap is outside the box around all its POIs
    nodes = ["<node id='%d' lat='%d' lon='%d' version='1'><tag k='amenity' v='bench'/></node>" % n for n in ((1, 52, -9), (2, 54, -7))]
    ways, relations, ids = [], [], []
    for i, (route, network, modes) in enumerate(ROUTES * 2):
        id_, ref = 1000 * (i + 1), 'R%d' % i if i >= len(ROUTES) else None
        nodes += ["<node id='%d' lat='%.3f' lon='%.4f' version='1'/>" % (id_ + n, 53 + i * .1 + n * .001, -8 + n * .0025) for n in (1, 2, 3)]
        ways.append("<way id='%d' version='1'>%s<tag k='highway' v='path'/></way>" % (id_, ''.join("<nd ref='%d'/>" % (id_ + n) for n in (1, 2, 3))))
        for j, (r, n) in enumerate([(route, network)] if file == 'lists' else modes):
            ids.append('O%d' % (id_ + j))
            relations.append(relation(id_ + j, id_, dict(type='route', route=r, network=n, ref=ref,
                                                         name=route + (' with ref' if ref else ' without ref'))))
    with open(sys.argv[1] + '/' + file + '.osm', 'w') as f:
        f.write('\n'.join(["<?xml version='1.0' encoding='UTF-8'?>\n<osm version='0.6'>"] + nodes + ways + relations + ['</osm>\n']))
    with open(sys.argv[1] + '/' + file + '.ids', 'w') as f:
        f.write(' '.join(ids))
