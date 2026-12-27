"""Compare the proposed municipal reference with the previous measured version."""

if not __debug__:
    raise RuntimeError("Runtime checks require PYTHONOPTIMIZE=0")

import json
import math
from pathlib import Path
exec(Path('work/probes/geography-profile.py').read_text().split('cities = reference')[0])
ref=json.loads(Path('work/evidence/2026-12-26-32c-municipal-reference.json').read_text())
prior=json.loads(Path('work/evidence/2026-12-26-25-geography-profile.json').read_text())
centres=ref['cities']; aliases=ref['aliases']; limit=15

def key_for(text, row):
    key=basic(text)
    if key=='palilula':
        km,city=min(((distance(row['latitude'],row['longitude'],c),c) for c in centres if c['key'] in {'beograd','nis'}),key=lambda p:(p[0],p[1]['geonameId']))
        return city['key'] if km<=15 else None
    return aliases.get(key,key)

def nearest(row):
    km,city=min(((distance(row['latitude'],row['longitude'],c),c) for c in centres),key=lambda p:(p[0],p[1]['geonameId']))
    return city,km

old={r['id']:r for r in prior['missing']}; changes=[]; unknown=[]; mismatches=[]; missing=[]; matched=0
for row in source['records']:
    city,km=nearest(row)
    current={'id':row['id'],'title':row['title'],'candidate':city['name'],'key':city['key'],'km':km,'assigned':city['key'] if km<=limit else None}
    if usable(row['town']):
        textkey=key_for(row['town'],row)
        if textkey==city['key']:matched+=1
        else:mismatches.append({**current,'sourceTown':row['town'],'textKey':textkey})
    else:
        missing.append(current)
        oldrow=old[row['id']]; previous=oldrow['nearestKey'] if oldrow['distanceKm']<=20 else None
        if previous!=current['assigned']:
            changes.append({**current,'previousTown':oldrow['nearestCity'] if previous else None,'previousKm':oldrow['distanceKm']})
        if not current['assigned']:unknown.append(current)
report={'referencePoints':len(centres),'canonicalTowns':len({c['key'] for c in centres}),'limitKm':15,'missingCount':len(missing),'assigned':sum(r['assigned'] is not None for r in missing),'unknown':unknown,'changesVsPrevious20km':changes,'textAgreement':matched,'textTotal':58,'textMismatches':mismatches}
Path('work/evidence/2026-12-26-33b-municipal-remeasurement.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
def cell(v):return str(v if v is not None else 'Nepoznato').replace('|','\\|')
lines=['# Promene nakon dopune sedišta i prelaska na15km','',f"Provereno proračunom na istom OCM snimku: {report['assigned']}/70 dodeljeno, {len(unknown)} nepoznato. Slaganje teksta {matched}/58. Ranije: lista51 i20km,57/70 dodeljeno,30/58 slaganje. Nova lista167 tačaka/145 kanonskih naziva; zvanični obuhvat posebno proverava municipal-reference-review.md.",'','## Samo promenjene dodele','', '| ID | Naziv | Ranije (20km) | Sada (15km) | km do novog centra |','|---|---|---|---|---:|']
for r in sorted(changes,key=lambda r:r['id']):lines.append(f"| {r['id']} | {cell(r['title'])} | {cell(r['previousTown'])} | {cell(r['candidate'] if r['assigned'] else None)} | {r['km']:.2f} |")
lines+=['','## Preostali nepoznati','', '| ID | Naziv | Najbliži kandidat | km |','|---|---|---|---:|']
for r in sorted(unknown,key=lambda r:r['id']):lines.append(f"| {r['id']} | {cell(r['title'])} | {r['candidate']} | {r['km']:.2f} |")
lines+=['','## Preostala tekstualna neslaganja — tekst ima prednost','', '| ID | Tekst u izvoru | Najbliže sedište | km |','|---|---|---|---:|']
for r in sorted(mismatches,key=lambda r:r['id']):lines.append(f"| {r['id']} | {cell(r['sourceTown'])} | {r['candidate']} | {r['km']:.2f} |")
lines+=['','15km ostaje razumna konzervativna granica najbližeg centra, ne garancija administrativne pripadnosti. Tekst se ne prepisuje na osnovu neslaganja. Svi udaljeniji kandidati ostaju nepoznati.','']
Path('work/municipal-remeasurement.md').write_text('\n'.join(lines))
print(json.dumps(report,ensure_ascii=False,indent=2))
