"""Build a local-only delivery, keeping technology files and model decks outside."""
import csv
import hashlib
import json
from pathlib import Path
import tarfile
import xml.etree.ElementTree as ET
from reference import design

c=design()
base=Path('build')
phy=base/'physical'
reports=base/'reports'


def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()


if (phy/'core.spice').read_text()!=c.cell().spice(): raise ValueError('Stale layout')
meta=json.loads((phy/'placement.json').read_text())
result={'schematic_sha256':digest(phy/'core.spice'),'gds_sha256':digest(phy/'core.gds'),
        'width_um':meta['width']/1000,'height_um':meta['height']/1000}
for name,rules in [('drc',629),('ant',28)]:
    if ET.parse(phy/(name+'.lyrdb')).findall('.//item') or f'{rules} rules executed, 0 failed' not in (phy/(name+'.log')).read_text():
        raise ValueError(name)
    result[name+'_rules']=rules
if 'Congratulations! Netlists match' not in (phy/'lvs.log').read_text(): raise ValueError('LVS')
result['lvs']='match'
result['erc']=len(ET.parse(phy/'lvs.erc.lyrdb').findall('.//item'))
if result['erc']: raise ValueError('ERC')
(reports/'physical.json').write_text(json.dumps(result,indent=2)+'\n')
paths=[reports/'physical.json']
for name in ('connectivity','reduced'):
    (reports/(name+'.csv')).write_text((phy/(name+'.csv')).read_text())
    paths.append(reports/(name+'.csv'))
for name in ('pvt','mc','ac','tran','post'):
    p=reports/(name+'.csv')
    with p.open() as f: rows=list(csv.DictReader(f))
    if not rows or any(r['failures'] for r in rows): raise ValueError(name)
    paths.append(p)
paths += [phy/n for n in ('core.gds','core.spice','core.cdl','ports.json','placement.json',c.name+'.lib',c.name+'.lef',
                           'lvs.lvsdb','lvs.erc.lyrdb','drc.lyrdb','ant.lyrdb')]
paths += [phy/(k+ext) for k in ('typ','cbest','cworst','rcbest','rcworst') for ext in ('.spice','.reduced.spice')]
manifest=base/'SHA256SUMS'
manifest.write_text(''.join(f'{digest(p)}  {p.relative_to(base)}\n' for p in paths))
archive=base/(c.name+'-'+Path('VERSION').read_text().strip()+'-internal.tar.gz')
with tarfile.open(archive,'w:gz') as tar:
    for p in [*paths,manifest]: tar.add(p,arcname=str(p.relative_to(base)))
with tarfile.open(archive) as tar:
    for p in paths:
        if tar.extractfile(str(p.relative_to(base))).read()!=p.read_bytes(): raise ValueError(p)
print(archive,digest(archive))
