"""Check a generated PMU support macro. Keep physical artifacts in the local build only."""
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
import tarfile
import tempfile
import xml.etree.ElementTree as ET
from reference import design

BASE=Path('build')
PHY=BASE/'physical'
RC={'typ','cbest','cworst','rcbest','rcworst'}


def require(ok,why):
    if not ok: raise ValueError(why)


def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def check(c,folder):
    dims={'ics55_aon':(104,70,12),'ics55_lsi':(42,33,0)}
    count,nets,erc=dims[c.name]
    with tempfile.TemporaryDirectory() as temp:
        c.write(temp)
        for f in Path(temp).rglob('*'):
            if f.is_file(): require(f.read_bytes()==(Path('views')/f.relative_to(temp)).read_bytes(),f)
    body=(Path('views')/(c.name+'.v')).read_text().split('module '+c.name+'(')[1].split(')')[0]
    ports=re.sub(r'\b(input|output|wire|inout)\b','',body)
    require(tuple(k.strip().lstrip('\\') for k in ports.split(','))==c.ports,'port order')
    metadata=json.loads((folder/'physical.json').read_text())
    require(metadata['schematic_sha256']==digest(Path('views')/(c.name+'.sp')),'schematic digest')
    if c.name=='ics55_aon': require(metadata['boot_sha256']==digest(Path('views/boot.sp')),'boot digest')
    require((metadata['erc'],metadata['lvs'])==(erc,'match'),'physical evidence')
    for name in ('connectivity','reduced'):
        with (folder/(name+'.csv')).open() as f: rows=list(csv.DictReader(f))
        require(len(rows)==5 and {r['corner'].split('.')[0] for r in rows}==RC,name)
        require(all(int(r['devices'])==count and int(r['nets'])==nets for r in rows),name+' topology')
    for name,n in [('pvt',135),('post',5)]+([('numeric',24)] if c.name=='ics55_lsi' else []):
        with (folder/(name+'.csv')).open() as f: rows=list(csv.DictReader(f))
        require(len(rows)==n and all(not r['failures'] for r in rows),name)
        if name=='post':require({r['rc'] for r in rows}==RC,'missing RC corner')
        if name=='pvt':
            require(len({(r.get('corner',r.get('cr')),r['vdd'],r['temp_C'],r['ramp_us']) for r in rows})==n,'duplicate condition')
    print('PASS',c.name,'generated views, ports, evidence and coverage; ERC:',erc)


def package(c):
    reports=BASE/'reports'
    require((PHY/'core.spice').read_text()==c.cell().spice(),'physical source')
    meta=json.loads((PHY/'placement.json').read_text())
    result=dict(schematic_sha256=digest(PHY/'core.spice'),gds_sha256=digest(PHY/'core.gds'),
                width_um=meta['width']/1000,height_um=meta['height']/1000)
    for name,n in [('drc',629),('ant',28)]:
        require(f'{n} rules executed, 0 failed' in (PHY/(name+'.log')).read_text(),name)
        require(not ET.parse(PHY/(name+'.lyrdb')).findall('.//item'),name+' markers')
        result[name+'_rules']=n
    require('Congratulations! Netlists match' in (PHY/'lvs.log').read_text(),'LVS')
    erc=ET.parse(PHY/'lvs.erc.lyrdb').findall('.//item')
    require(all('GROUND && !POWER NOFLOAT' in r.findtext('category') for r in erc),'review ERC')
    result.update(lvs='match',erc=len(erc))
    if c.name=='ics55_aon': result['boot_sha256']=digest(Path('views/boot.sp'))
    (reports/'physical.json').write_text(json.dumps(result,indent=2)+'\n')
    for name in ('connectivity.csv','reduced.csv'):(reports/name).write_text((PHY/name).read_text())
    check(c,reports)
    paths=[PHY/n for n in ('core.gds','core.cdl','core.spice','ports.json','placement.json',c.name+'.lib',c.name+'.lef',
                            'drc.lyrdb','ant.lyrdb','lvs.lvsdb','lvs.erc.lyrdb')]
    paths.extend(PHY/(rc+ext) for rc in sorted(RC) for ext in ('.spice','.reduced.spice'))
    paths.extend(reports/n for n in ('physical.json','connectivity.csv','reduced.csv','pvt.csv','post.csv'))
    if c.name=='ics55_lsi': paths.append(reports/'numeric.csv')
    manifest=BASE/'SHA256SUMS'
    manifest.write_text(''.join(f'{digest(p)}  {p.relative_to(BASE)}\n' for p in paths))
    out=BASE/(c.name+'-'+Path('VERSION').read_text().strip()+'-internal.tar.gz')
    with tarfile.open(out,'w:gz') as archive:
        for f in paths+[manifest]:archive.add(f,arcname=str(f.relative_to(BASE)))
    with tarfile.open(out) as archive:
        for f in paths:require(archive.extractfile(str(f.relative_to(BASE))).read()==f.read_bytes(),f)
    print(out,digest(out))


if __name__=='__main__':
    if sys.argv[1:] == ['test']:check(design(),Path('reports'))
    elif sys.argv[1:] == ['package']:package(design())
    else: raise SystemExit('expected test or package')
