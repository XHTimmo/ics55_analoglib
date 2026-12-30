"""Instantiate independent PDK mismatch variables. Adapted from ics55_ecos_por."""
import random
import re


def local_models(lib, circuit):
    definitions = []
    for model in sorted({d.model for d in circuit.parts} - {'mom_3t'}):
        src = ('res/resistor.ckt' if model.startswith('re_') else
               'bjt/pnp12_lp.mdl' if model.startswith('vpnp') else 'model_wrapper1_hsp.lib')
        text = (lib.parent / src).read_text()
        body = re.search(rf'(?ims)^\.subckt {model} .*?^\.ends {model}\b', text)[0]
        body = re.sub(r"(?i)\.inc './mos/", f".inc '{lib.parent}/mos/", body)
        names = sorted(set(re.findall(r'sigma_mis_\w+',body)))
        if not names:
            raise ValueError(model)
        body = body.replace('.subckt '+model,'.subckt mc_'+model).replace('.ends '+model,'.ends mc_'+model)
        body, count = re.subn(r'(?im)^\.PARAM', '+ '+' '.join(n+'=0' for n in names)+'\n.PARAM',body,count=1)
        if count != 1: raise ValueError(model)
        definitions.append(body.replace('sigma_mis_', 'al55_draw_'))
    return '\n'.join(definitions)+'\n'


def draw(circuit, seed, definitions):
    lines = [definitions, f'.subckt {circuit.name} '+ ' '.join(circuit.ports)]
    for d in circuit.parts:
        if d.model=='mom_3t':
            lines.append(d.spice())
            continue
        if d.model.startswith('vpnp'):
            switch,keys='mismod_bjt',['bjt12_a','bjt12_b']
        elif d.model.startswith('re_'):
            switch,keys='resmis_mod',['r']
        else:
            switch='mismod'
            keys=list('abcdef' if d.model.startswith('n') else 'abcd')
        rng=random.Random(f'{circuit.name}:{seed}:{d.name}')
        params = [f'al55_draw_{key}={rng.gauss(0,1):.12g}' for key in keys]
        lines.append(' '.join([d.name,*d.pins,'mc_'+d.model,*d.params,switch+'=1',*params]))
    return '\n'.join(lines+['.ends '+circuit.name,''])
