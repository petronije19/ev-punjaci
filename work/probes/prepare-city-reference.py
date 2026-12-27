"""Research data preparation only; application implementation has not begun."""

if not __debug__:
    raise RuntimeError("Runtime checks require PYTHONOPTIMIZE=0")

import hashlib
import json
import zipfile
from pathlib import Path

archive = Path('/tmp/ev-cities15000.zip')
records = []
with zipfile.ZipFile(archive) as source:
    for line in source.read('cities15000.txt').decode('utf-8').splitlines():
        fields = line.split('\t')
        if fields[8] == 'RS':
            records.append({'geonameId': int(fields[0]), 'name': fields[1], 'latitude': float(fields[4]), 'longitude': float(fields[5]), 'feature': fields[7], 'population': int(fields[14]), 'sourceModified': fields[18]})
report = {
    'source': 'https://download.geonames.org/export/dump/cities15000.zip',
    'documentation': 'https://download.geonames.org/export/dump/readme.txt',
    'accessed': '2026-12-26', 'license': 'CC BY 4.0',
    'archiveSha256': hashlib.sha256(archive.read_bytes()).hexdigest(),
    'selection': 'All records whose country code is RS in cities15000; no selection using charger locations.',
    'meaning': 'Reference populated places/centres, not administrative boundaries or complete country coverage.',
    'cities': sorted(records, key=lambda row: row['geonameId']),
}
Path('work/evidence/2026-12-26-23-city-reference.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
print(json.dumps({'source': report['source'], 'license': report['license'], 'sha256': report['archiveSha256'], 'selected': len(records), 'names': [r['name'] for r in report['cities']]}, ensure_ascii=False, indent=2))
