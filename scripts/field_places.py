"""The quantum map's places and fields as the news figures read them: every place by id, and the field a place lies in."""
import json


def _places(root):
    """(the six fields, every place by id, the crosswalk) from the map's sources."""
    qm = root / 'content/quantum-map'
    world = json.loads((qm / 'world.json').read_text())
    places = {w['id']: w for w in world}
    for f in sorted((qm / 'places').glob('*.json')):
        for p in json.loads(f.read_text()):
            places[p['id']] = p
    return world, places, json.loads((qm / 'crosswalk.json').read_text())


def _field(places, i):
    """The field (a place without a parent) that place i lies in."""
    while i in places and places[i].get('parent'):
        i = places[i]['parent']
    return places.get(i)
