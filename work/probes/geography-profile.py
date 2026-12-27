"""Exploratory calculations, separate from future tested application code."""

if not __debug__:
    raise RuntimeError("Runtime checks require PYTHONOPTIMIZE=0")

import csv
import hashlib
import json
import math
import re
import unicodedata
from pathlib import Path

base = Path('work/evidence')
source = json.loads((base/'2026-12-26-24-geography-snapshot.json').read_text())
reference = json.loads((base/'2026-12-26-23-city-reference.json').read_text())
old = json.loads((base/'2026-12-26-18-ocm-profile.json').read_text())
translation = dict(zip('абвгдђежзијклљмнњопрстћуфхцчџш', ['a','b','v','g','d','dj','e','z','z','i','j','k','l','lj','m','n','nj','o','p','r','s','t','c','u','f','h','c','c','dz','s']))
municipalities = ['Barajevo','Voždovac','Vračar','Grocka','Zvezdara','Zemun','Lazarevac','Mladenovac','Novi Beograd','Obrenovac','Palilula','Rakovica','Savski venac','Sopot','Stari grad','Surčin','Čukarica']

def basic(text):
    text = ''.join(translation.get(c, c) for c in text.strip().casefold()).replace('đ','dj')
    text = ''.join(c for c in unicodedata.normalize('NFKD', text) if not unicodedata.combining(c))
    for phrase in ['urban municipality','municipality','gradska opstina']:
        text = re.sub(r'\b'+re.escape(phrase)+r'\b', ' ', text)
    return ' '.join(text.split())

belgrade = {basic(n) for n in municipalities}
def canonical(text):
    name = basic(text)
    if name in belgrade or name in {'belgrade','belgrad'}:
        return 'beograd'
    return {'indija':'indjija'}.get(name, name)

def distance(lat, lon, city):
    lat1, lat2 = math.radians(lat), math.radians(city['latitude'])
    dlat = lat2-lat1
    dlon = math.radians(city['longitude']-lon)
    a = math.sin(dlat/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2
    return 6371.0088*2*math.asin(math.sqrt(min(1,max(0,a))))

def usable(town):
    return isinstance(town,str) and bool(town.strip()) and len(town.strip()) <= 100 and basic(town) not in {'n/a','na','unknown','nepoznato','none','null','-','?'} and any(c.isalpha() for c in town)

cities = reference['cities']
labels = {canonical(city['name']): city['name'] for city in cities}
labels['beograd'] = 'Beograd'
missing, present = [], []
for row in sorted(source['records'], key=lambda row: row['id']):
    lat, lon = row['latitude'], row['longitude']
    valid = isinstance(lat,(int,float)) and not isinstance(lat,bool) and isinstance(lon,(int,float)) and not isinstance(lon,bool) and math.isfinite(lat) and math.isfinite(lon) and -90<=lat<=90 and -180<=lon<=180
    if not valid:
        raise ValueError('Invalid coordinates in research snapshot')
    km, city = min(((distance(lat,lon,c),c) for c in cities), key=lambda pair:(pair[0],pair[1]['geonameId']))
    key = canonical(city['name'])
    result = {'id':row['id'], 'title':row['title'], 'sourceTown':row['town'], 'nearestCity':labels[key], 'nearestKey':key, 'referenceCentre':city['name'], 'geonameId':city['geonameId'], 'distanceKm':km}
    if usable(row['town']):
        text_key = canonical(row['town'])
        result.update(textKey=text_key, agrees=text_key==key, textInReference=text_key in labels)
        present.append(result)
    else:
        missing.append(result)

thresholds=[]
for limit in [10,15,20,25,30,40,50]:
    mapped = [r for r in missing if r['distanceKm'] <= limit]
    comparable = [r for r in present if r['distanceKm'] <= limit]
    thresholds.append({'km':limit,'missingMapped':len(mapped),'missingUnknown':len(missing)-len(mapped),'textWithinLimit':len(comparable),'textAgreesWithinLimit':sum(r['agrees'] for r in comparable)})
summary = {
    'snapshotCount':len(source['records']), 'sameIdsAsEarlierProfile':source['idSetSha256']==old['requests'][0]['idSetSha256'],
    'referencePoints':len(cities), 'canonicalNames':len(labels), 'missingTown':len(missing), 'usableText':len(present),
    'textAgrees':sum(r['agrees'] for r in present), 'textDiffers':sum(not r['agrees'] for r in present),
    'textOutsideReference':sum(not r['textInReference'] for r in present),
    'thresholds':thresholds,
    'maxMissingKm':max(r['distanceKm'] for r in missing),
    'meaning':'Straight-line nearest reference centre; not a verified municipal boundary or proof that the text is wrong.',
}
report={'summary':summary,'missing':missing,'withText':present}
(base/'2026-12-26-25-geography-profile.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
for suffix,records in [('missing',missing),('with-text',present)]:
    with (base/f'2026-12-26-25-geography-{suffix}.csv').open('w',newline='') as out:
        fields=list(records[0]); writer=csv.DictWriter(out,fields);writer.writeheader();writer.writerows(records)

def cell(value):
    return str(value if value is not None else 'N/A').replace('|','\\|').replace('\n',' ')
lines=['# Merenje predloga grada — 26.12.2026.','', '**Provereno istraživačkim proračunom**, ne aplikativnim kodom. Izvor: GeoNames cities15000 (CC BY 4.0), svih 51 RS tačaka; beogradske opštine kanonizovane u Beograd. Pravolinijska Haversine udaljenost do najbliže referentne tačke; nije administrativna pripadnost. Jedan novi OCM zahtev maxresults10000, isti ID skup kao prethodno merenje. Prag još nije izabran u ovoj tabeli: prikazan je kandidat za svaku lokaciju bez obzira na udaljenost.','', '## Svih '+str(len(missing))+' lokacija bez upotrebljivog grada','', '| ID | Naziv | Predloženi grad | Udaljenost (km) |','|---|---|---|---:|']
for r in missing:
    lines.append(f"| {r['id']} | {cell(r['title'])} | {r['nearestCity']} | {r['distanceKm']:.2f} |")
lines+=['','## Poređenje '+str(len(present))+' lokacija sa tekstom','', '| ID | Grad u izvoru | Najbliži grad | km | Slaganje |','|---|---|---|---:|---|']
for r in present:
    lines.append(f"| {r['id']} | {cell(r['sourceTown'])} | {r['nearestCity']} | {r['distanceKm']:.2f} | {'Da' if r['agrees'] else 'Ne'} |")
lines+=['','## Kandidati za najveću udaljenost','', '| Prag km | Od 70 dobija grad | Ostaje nepoznato | Tekst unutar praga | Slaganje teksta unutar praga |','|---:|---:|---:|---:|---:|']
for r in thresholds:
    lines.append(f"| {r['km']} | {r['missingMapped']} | {r['missingUnknown']} | {r['textWithinLimit']} | {r['textAgreesWithinLimit']} |")
lines+=['','Ukupno slaganje teksta i najbližeg centra: '+str(summary['textAgrees'])+'/'+str(len(present))+'. Razlika nije dokaz netačnog izvornog teksta; tekst ima prednost.','']
Path('work/geography-measurement.md').write_text('\n'.join(lines))
print(json.dumps(summary,ensure_ascii=False,indent=2))
print('\n'.join(lines[:lines.index('## Poređenje '+str(len(present))+' lokacija sa tekstom')]))
