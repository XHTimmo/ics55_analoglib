"""Run a reference macro with the upstream BGR's actual transistor deck and fixed trim."""
import csv
from pathlib import Path
from design import ROOT as BGR, design as bgr
from sim import run, LIB

BUILD = Path.cwd()/'build'
with (BGR/'reports/pvt.csv').open() as f:
    CODES={r['corner']:int(r['code']) for r in csv.DictReader(f)}


def simulate(path, c, *, model='tt_tt_tt', supply=3.3, temp=27, code=16, deck=None,
             cmd='dc temp -40 125 5', en='1', cl=5, load='0', clamp='1.2', ramp=None,
             extra='', probe='', feed=None, injection=False):
    current = c.name=='ics55_iref'
    if deck is None: deck=c.cell().spice()
    feedback='sense' if current else 'out'
    if injection:
        # Split only the high-impedance feedback gate connections.
        if deck.count(f' {feedback} tail g nmod')!=2: raise ValueError('Missing feedback gates')
        deck=deck.replace(f' {feedback} tail g nmod',' testfb tail g nmod')
        deck=deck.replace('.ends '+c.name,f'Vloop testfb {feedback} dc 0 ac 1\n.ends '+c.name)
        ramp=f'{supply} ac 0'
        probe=f'v(xu.{feedback}) v(xu.testfb)' if current else 'v(out) v(xu.testfb)'
    models=model.split('_')
    controls=[]
    if en=='1': enable='rail'
    else:
        enable='enable'
        controls.append('Ven enable 0 '+en)
    pins=[]
    if current:
        if code is None:
            controls.append('Vcode code 0 0')
            for i in range(5):
                controls.append(f'B{i} t{i} 0 v=v(rail)*(floor(v(code)/{2**i})-2*floor(v(code)/{2**(i+1)}))')
                pins.append(f't{i}')
        else:
            if not 0<=code<=31: raise ValueError(code)
            pins=['rail' if code & (1<<i) else '0' for i in range(5)]
        controls.append(f'Vsink out 0 {clamp}')
    else:
        controls.extend([f'Cload out 0 {cl}p',f'Isink out 0 {load}'])
    controls.extend(['Vpower rail local 0', 'Vin ref input 0',
                     ' '.join(['Xu','local','0',feed or 'input',enable,'out',*pins,c.name]),extra])
    if not probe:
        value='i(vsink)' if current else 'v(out)'
        probe=f'v(rail) v(ref) {value} i(vpower) i(vin)'
    return run(BUILD/path,cmd=cmd,voltage=supply,temp=temp,code=CODES[model],corner=(*models,models[2]),
               deck=bgr().cell().spice()+deck,ramp=ramp,probes=probe,extra='\n'.join(controls))
