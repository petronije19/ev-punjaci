"""Research extraction: GeoNames coordinates checked against RZS codes."""

if not __debug__:
    raise RuntimeError("Runtime checks require PYTHONOPTIMIZE=0")

import csv
import hashlib
import json
import zipfile
from pathlib import Path

# This normalization belongs to the research probe, not the application.
exec(Path('work/probes/geography-profile.py').read_text().split('cities = reference')[0].replace("source = json.loads((base/'2026-12-26-24-geography-snapshot.json').read_text())", "source = {}"))
cyrlower='абвгдђежзијклљмнњопрстћуфхцчџш'
latlower=['a','b','v','g','d','đ','e','ž','z','i','j','k','l','lj','m','n','nj','o','p','r','s','t','ć','u','f','h','c','č','dž','š']
letters=dict(zip(cyrlower,latlower))
def latin(text):
    return ''.join(letters.get(ch.lower(),ch).capitalize() if ch.isupper() and ch.lower() in letters else letters.get(ch,ch) for ch in text)

official=json.loads(Path('/tmp/ev-official.json').read_text('utf-8-sig'))
Path('work/evidence/2026-12-26-32-rzs-municipalities.json').write_text(json.dumps({'source':'https://opendata.stat.gov.rs/data/WcfJsonRestService.Service1.svc/dataset/SIFOPS/1/json','accessed':'2026-12-26','records':official},ensure_ascii=False,indent=2)+'\n')
with zipfile.ZipFile('/tmp/ev-geonames.zip') as z:
    rows=[line.split('\t') for line in z.read('RS.txt').decode().splitlines()]
places=[f for f in rows if f[6]=='P']
territorial=[r for r in official if r['IDNSTJ']]
parents={}
for row in territorial:
    code=row['MBOPS']; name=latin(row['nOPS'].strip())
    if row['IDNSTJ']=='RS110': target='Beograd'
    elif code in {'71285','71307','71315','71323','71331','79022'}: target='Niš'
    elif code in {'70947','71340','79049'}: target='Požarevac'
    elif code in {'70432','71358','79057'}: target='Vranje'
    elif code in {'71145','71366','79065'}: target='Užice'
    elif code in {'80284','80519','89010'}: target='Novi Sad'
    else: target=name
    parents[code]=(basic(target),target)

points={}; comparison=[]
for row in territorial:
    code=row['MBOPS']; key,label=parents[code]
    if code.startswith('9'):
        comparison.append({**row,'status':'outside GeoNames RS export','geonameId':None});continue
    name=basic(latin(row['nOPS'].replace('Град ','').strip()))
    candidates=[f for f in places if f[12]==code]
    admin=[f for f in candidates if f[7].startswith('PPLA') or f[7]=='PPLC']
    exact=[f for f in candidates if name in {basic(f[1]),basic(f[2])}]
    selected=admin or exact
    method='administrative seat' if admin else 'matching populated place'
    if not selected:
        selected=[f for f in places if name in {basic(f[1]),basic(f[2])}]
        method='exact name without municipality code'
    # Missing Niš district centroids are represented by the parent city, not guessed coordinates.
    if not selected and key=='beograd':
        selected=[f for f in places if f[7]=='PPLC' and f[1]=='Belgrade'];method='canonical capital name alias'
    if not selected and key=='nis':
        selected=[f for f in places if f[1]=='Niš'];method='canonical parent city centre'
    if not selected:
        comparison.append({**row,'status':'MISSING','geonameId':None});continue
    f=min(selected,key=lambda f:(basic(f[1])!=name,-int(f[14] or 0),int(f[0])))
    point={'geonameId':int(f[0]),'name':label,'key':key,'referenceCentre':f[1], 'latitude':float(f[4]),'longitude':float(f[5]),'municipalityCode':code,'feature':f[7]}
    # Aggregate city rows and their seat rows can refer to exactly the same centre.
    points[(int(f[0]),key)]=point
    comparison.append({**row,'status':method,'geonameId':int(f[0]),'canonicalTown':label,'referenceCentre':f[1]})

aliases={}
for row in territorial:
    if row['MBOPS'].startswith('9'):continue
    raw=basic(latin(row['nOPS'].strip())); key,_=parents[row['MBOPS']]
    if raw.startswith('grad '):raw=raw[5:]
    if raw!=key: aliases[raw]=key
# Canonical settlements, checked against the official Novi Sad settlement list and GeoNames municipality codes.
ns=['Novi Sad','Petrovaradin','Sremska Kamenica','Futog','Begeč','Budisava','Bukovac','Veternik','Kać','Kisač','Kovilj','Ledinci','Rumenka','Stari Ledinci','Stepanovićevo','Čenej']
for name in ns:aliases[basic(name)]='novi sad'
for name in ['Sremčica','Borča','Vrčin']:aliases[basic(name)]='beograd'
for name in ['Crveni Krst','Medijana','Pantelej','Niška Banja']:aliases[basic(name)]='nis'
# Unqualified Palilula must not be a one-city text alias.
aliases.pop('palilula',None)
aliases.update({'belgrade':'beograd','belgrad':'beograd','indija':'indjija','soko banja':'sokobanja'})
for point in points.values():
    raw=basic(point['referenceCentre'])
    if raw!=point['key'] and raw!='palilula': aliases[raw]=point['key']
old=json.loads(Path('work/evidence/2026-12-26-23-city-reference.json').read_text())
audit=[]
for item in old['cities']:
    f=next(f for f in places if int(f[0])==item['geonameId'])
    target=parents.get(f[12]); included=any(k[0]==int(f[0]) for k in points)
    if target and not included:
        aliases[basic(item['name'])]=target[0]
    audit.append({'name':item['name'],'geonameId':item['geonameId'],'inNewReference':included,'canonicalTown':target[1] if target else None})
settlement_review=[]
for raw,geoid in [('Šašinci',3191256),('Zlatibor',3302765),('Konarevo',789345),('Bikovo',3204169),('Željuša',783923),('Baluga',862707)]:
    f=next(f for f in places if int(f[0])==geoid)
    key,label=parents[f[12]]
    aliases[basic(raw)]=key
    settlement_review.append({'sourceTown':raw,'geonameId':geoid,'municipalityCode':f[12],'canonicalTown':label})
report={'coordinateSource':'https://download.geonames.org/export/dump/RS.zip','officialSource':'https://opendata.stat.gov.rs/data/WcfJsonRestService.Service1.svc/dataset/SIFOPS/1/json','accessed':'2026-12-26','coordinateLicense':'CC BY 4.0','archiveSha256':hashlib.sha256(Path('/tmp/ev-geonames.zip').read_bytes()).hexdigest(),'cities':sorted(points.values(),key=lambda p:(p['key'],p['geonameId'])),'aliases':dict(sorted(aliases.items())),'settlementReview':settlement_review,'officialComparison':comparison,'previousListAudit':audit}
Path('work/evidence/2026-12-26-32c-municipal-reference.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
summary={'officialTerritorialRows':len(territorial),'officialAggregateCities':sum(r['nOPS'].startswith('Град ') for r in territorial),'geoNamesAdministrativeSeatRows':sum(f[7].startswith('PPLA') or f[7]=='PPLC' for f in places),'referencePoints':len(points),'canonicalTowns':len({p['key'] for p in points.values()}),'outsideRSExport':sum(r['status']=='outside GeoNames RS export' for r in comparison),'missingInScope':[r for r in comparison if r['status']=='MISSING'],'otherStatuses':dict(__import__('collections').Counter(r['status'] for r in comparison))}
print(json.dumps(summary,ensure_ascii=False,indent=2))
lines=['# Poređenje opštinskih sedišta sa RZS','',json.dumps(summary,ensure_ascii=False),'','Nema tvrdnje o potpunosti celog zvaničnog obuhvata:29 redova je van GeoNames RS izvoza; niški aliasi koriste roditeljski centar gde zaseban nema. Zbirni gradovi nisu dodatna naselja.','', '| Šifra | Zvanični naziv | Status | GeoNames ID | Kanonski grad |','|---|---|---|---|---|']
for r in comparison:lines.append(f"| {r['MBOPS']} | {r['nOPS'].strip()} | {r['status']} | {r.get('geonameId') or 'N/A'} | {r.get('canonicalTown','N/A')} |")
lines+=['','## Pregled cele prethodne liste','', '| Raniji centar | Ostaje referentna tačka | Kanonski grad/opštinsko sedište |','|---|---|---|']
for r in audit:lines.append(f"| {r['name']} | {'Da' if r['inNewReference'] else 'Ne'} | {r['canonicalTown'] or 'N/A'} |")
Path('work/municipal-reference-review.md').write_text('\n'.join(lines)+'\n')
