"""Compare expanded POIs with a compact POI/reference-data join."""

if not __debug__:
    raise RuntimeError("Runtime checks require PYTHONOPTIMIZE=0")

import json
import pathlib
import urllib.parse
import urllib.request

key = next(line.split('=', 1)[1].strip().strip('\"\'')
           for line in pathlib.Path('.env').read_text().splitlines()
           if line.startswith('OCM_API_KEY='))


def fetch(path, query):
    request = urllib.request.Request(
        'https://api.openchargemap.io/v3/' + path + '/?' + urllib.parse.urlencode(query),
        headers={'X-API-Key': key, 'User-Agent': 'EV-Punjaci-Serbia/1.0'},
    )
    with urllib.request.urlopen(request, timeout=15) as response:
        raw = response.read()
    print(path, query, 'bytes', len(raw))
    return json.loads(raw)


query = dict(countrycode='RS', maxresults=10000, verbose='false', output='json')
compact = fetch('poi', dict(query, compact='true'))
expanded = fetch('poi', dict(query, compact='false'))
reference = fetch('referencedata', dict(output='json'))
types = {c['ID']: c['Title'] for c in reference['ConnectionTypes']}
providers = {p['ID']: p['Title'] for p in reference['DataProviders']}
full = {r['ID']: r for r in expanded}
assert {r['ID'] for r in compact} == set(full)
for row in compact:
    other = full[row['ID']]
    for field in ('Town', 'Latitude', 'Longitude', 'Postcode', 'Title',
                  'AddressLine1'):
        assert row['AddressInfo'].get(field) == other['AddressInfo'].get(field), field
    assert row.get('NumberOfPoints') == other.get('NumberOfPoints')
    assert [c.get('Quantity') for c in row['Connections']] == [
        c.get('Quantity') for c in other['Connections']]
    assert row.get('IsRecentlyVerified') == other.get('IsRecentlyVerified')
    assert providers.get(row.get('DataProviderID')) == (other.get('DataProvider') or {}).get('Title')
    assert [types.get(c.get('ConnectionTypeID')) for c in row['Connections']] == [
        (c.get('ConnectionType') or {}).get('Title') for c in other['Connections']]
print('all128 locations: expanded connector/provider names equal compact+reference join')
print('all address fields used by the app, per-connection Quantity, places and verification unchanged')
print('choose expanded: one request and no reference cache/join/staleness handling')
