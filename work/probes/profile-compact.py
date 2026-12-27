"""Measure OCM representations without printing or saving credentials."""

if not __debug__:
    raise RuntimeError("Runtime checks require PYTHONOPTIMIZE=0")

import json
import pathlib
import urllib.parse
import urllib.request

from functions.charger_data import to_item


def api_key():
    for line in pathlib.Path('.env').read_text().splitlines():
        if line.startswith('OCM_API_KEY='):
            return line.split('=', 1)[1].strip().strip('\"\'')
    raise RuntimeError('OCM_API_KEY missing')


snapshots = {}
for compact in ('true', 'false'):
    query = urllib.parse.urlencode({
        'countrycode': 'RS', 'maxresults': 10000,
        'compact': compact, 'verbose': 'false', 'output': 'json',
    })
    request = urllib.request.Request(
        'https://api.openchargemap.io/v3/poi/?' + query,
        headers={'X-API-Key': api_key(), 'User-Agent': 'EV-Punjaci-Serbia/1.0'},
    )
    with urllib.request.urlopen(request, timeout=15) as response:
        snapshots[compact] = json.load(response)
    print('compact', compact, 'rows', len(snapshots[compact]))

items = {mode: {str(r['ID']): to_item(r) for r in rows}
         for mode, rows in snapshots.items()}
a, b = items['true'], items['false']
assert a.keys() == b.keys(), 'Charger IDs changed; inspect before continuing'
fields = ('town', 'townRaw', 'townSource', 'townLabel', 'latitude', 'longitude',
          'numberOfConnectors', 'numberOfPoints')
changes = {field: [i for i in a if a[i].get(field) != b[i].get(field)]
           for field in fields}
print('changes', json.dumps(changes))
assert not any(changes.values()), 'Core data changed; inspect before continuing'
for mode, data in items.items():
    values = list(data.values())
    print('coverage', mode, json.dumps({
        'chargers': len(values),
        'anyConnectorName': sum(any(c['type'] for c in i['connections']) for i in values),
        'allConnectorNames': sum(bool(i['connections']) and all(c['type'] for c in i['connections']) for i in values),
        'anyPower': sum(any(c['powerKw'] is not None for c in i['connections']) for i in values),
        'allPower': sum(bool(i['connections']) and all(c['powerKw'] is not None for c in i['connections']) for i in values),
        'providerName': sum(i['dataProviderName'] is not None for i in values),
    }))
print('decision: compact=false; one request, no reference-data request/cache')
