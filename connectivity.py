"""Screen mapped road corridors for links between disconnected facilities."""
import json
from pathlib import Path
from math import dist
import networkx as nx
from build import PROJECT


def networks(records):
    facilities, roads = nx.Graph(), nx.Graph()
    for kind, name, _, coords in records:
        graph = roads if kind == 'review' else facilities
        vertices = list(map(tuple, coords))
        for a, b in zip(vertices, vertices[1:]):
            if a == b:
                continue
            length = dist(PROJECT.transform(*a[::-1]), PROJECT.transform(*b[::-1]))
            graph.add_edge(a, b, length=length, name=name)
    return facilities, roads


def analyse(records):
    network, roads = networks(records)
    parts = sorted(nx.connected_components(network),
                   key=lambda nodes: network.subgraph(nodes).size(weight='length'), reverse=True)
    lengths = [network.subgraph(nodes).size(weight='length') for nodes in parts]
    group = {node: i for i, nodes in enumerate(parts) for node in nodes}
    anchors = set(group).intersection(roads)
    candidates = {}
    for a in sorted(anchors):
        distances, paths = nx.single_source_dijkstra(roads, a, cutoff=500, weight='length')
        for b, metres in distances.items():
            if b not in anchors or a >= b or group[a] == group[b]:
                continue
            path = paths[b]
            if any(v in anchors for v in path[1:-1]):
                continue
            pair = tuple(sorted((group[a], group[b])))
            if pair in candidates and candidates[pair]['metres'] <= metres:
                continue
            names = dict.fromkeys(roads[u][v]['name'] for u, v in zip(path, path[1:]))
            candidates[pair] = dict(pair=pair, name=' / '.join(names), path=path,
                                    metres=metres, gain=min(lengths[i] for i in pair))
    # One independent project per pair. Keep tiny junctions separate from construction proposals.
    links = [item for item in candidates.values() if item['metres'] >= 20]
    for item in links:
        item['score'] = round(item['gain'] / item['metres'], 3)
        for key in ('metres', 'gain'):
            item[key] = round(item[key], 1)
    return dict(lengths=[round(n, 1) for n in lengths],
                groups=[group.get(tuple(row[3][0])) if row[0] != 'review' else None for row in records],
                links=sorted(links, key=lambda item: (-item['score'], item['metres'])))


if __name__ == '__main__':
    result = analyse(json.loads(Path('data.json').read_text()))
    Path('connectivity.json').write_text(json.dumps(result, ensure_ascii=False))
