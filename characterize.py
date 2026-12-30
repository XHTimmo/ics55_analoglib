"""DC screening for the checked-in default views. No third-party Python packages."""
import argparse
import csv
import hashlib
import itertools
import json
import math
import subprocess
from pathlib import Path

from analoglib import Params, generate

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / 'build' / 'dc'
CORNERS = ('tt', 'ss', 'ff')
TEMPS = (-40, 27, 125)
SUPPLIES = (3.0, 3.3, 3.6)


def read_sweep(path, count):
    header, *lines = path.read_text().lower().splitlines()
    rows = [dict(zip(header.split(), map(float, line.split()), strict=True)) for line in lines]
    if len(rows) != count or not all(math.isfinite(x) for row in rows for x in row.values()):
        raise ValueError(f'Incomplete or invalid sweep: {path}')
    return rows


def measure(rows):
    mid = rows[7]
    trim = [-0.1 / r['i(vtrim)'] for r in rows[:8]]
    metrics = {
        'nmirror_uA': -1e6 * mid['i(bnm)'], 'pmirror_uA': 1e6 * mid['i(bpm)'],
        'load_uA': 1e6 * mid['i(vlp)'], 'vbe_mV': 1e3 * mid['v(be)'],
        'delta_vbe_mV': 1e3 * (mid['v(unit)'] - mid['v(bank)']),
        'divider_gain': mid['v(tap)'] / 0.1,
        'trim_max_ohm': trim[0], 'trim_min_ohm': trim[7],
        'switch_on_ohm': -0.01 / rows[1]['i(vsa)'],
        'switch_off_nA': 1e9 * abs(rows[0]['i(vsa)']),
        'startup_on_uA': 1e6 * rows[0]['i(vbias)'],
        'startup_off_nA': 1e9 * abs(rows[1]['i(vbias)']),
    }
    checks = {
        'mirror': all(8 < metrics[k] < 12 for k in ('nmirror_uA', 'pmirror_uA')),
        'load': 8 < metrics['load_uA'] < 12 and abs(mid['i(vlp)'] - mid['i(vln)']) < 1e-9,
        'pnp': 300 < metrics['vbe_mV'] < 1000 and 20 < metrics['delta_vbe_mV'] < 100
               and abs(mid['v(unit)'] - mid['v(be)']) < 1e-5,
        'divider': abs(metrics['divider_gain'] - 0.2) < 0.001,
        'trim': all(a > b > 0 for a, b in zip(trim, trim[1:])),
        'switch': 0 < metrics['switch_on_ohm'] < 1e5 and metrics['switch_off_nA'] < 100,
        'startup': metrics['startup_on_uA'] > 1 and metrics['startup_off_nA'] < 100,
    }
    for kind, sign in [('n', -1), ('p', 1)]:
        pos, neg = f'i(v{kind}dp)', f'i(v{kind}dn)'
        diff = [r[neg] - r[pos] for r in rows]
        metrics[kind + 'pair_gm_uS'] = (diff[8] - diff[6]) * 1e6 / 0.02
        checks[kind + 'pair'] = (abs(diff[7]) < 1e-9 and diff[0] < 0 < diff[-1]
                                 and all(a < b for a, b in zip(diff, diff[1:]))
                                 and abs(sign * (mid[pos] + mid[neg]) - 20e-6) < 1e-7)
    return metrics, [name for name, passed in checks.items() if not passed]


def sizing_deck():
    devices, probes = [], {}
    for i, (kind, length) in enumerate(itertools.product('np', (0.5, 1, 2))):
        source, gate = ('0', 'gate') if kind == 'n' else ('rail', 'pg')
        width = Params().wn_um if kind == 'n' else Params().wp_um
        devices += [f'Vd{i} d{i} 0 {{supply/2}}',
                    f'Xs{i} d{i} {gate} {source} {source} {kind}mod3p3_lp w={width}u l={length}u nf=1 mr=1']
        probes[f'i(vd{i})'] = (kind, length, width)
    return '\n'.join(devices), probes


def lookup(sweep, probes, corner, temp, supply):
    for probe, (kind, length, width) in probes.items():
        ids = [r[probe] * (-1 if kind == 'n' else 1) for r in sweep]
        for i in range(1, len(ids)-1):
            if ids[i] < 1e-9:
                continue
            gm = (ids[i+1] - ids[i-1]) / 0.02
            if gm <= 0:
                raise ValueError(f'Nonpositive gm at {probe}, index {i}')
            yield dict(corner=corner, temp_C=temp, vdd_V=supply, type=kind, l_um=length,
                       w_um=width, vds_abs_V=supply/2, vgs_abs_V=i/100,
                       id_uA_um=ids[i]*1e6/width, gm_id_invV=gm/ids[i])


def simulate(ng, dest, name, deck, outputs):
    (dest / (name + '.cir')).write_text(deck)
    for output in outputs:
        (dest / output).unlink(missing_ok=True)
    log = dest / (name + '.log')
    with log.open('w') as out:
        result = subprocess.run([ng, '-b', name + '.cir'], cwd=dest, stdout=out, stderr=subprocess.STDOUT)
    text = log.read_text(errors='replace').lower()
    if result.returncode or 'error:' in text or any(not (dest / file).exists() for file in outputs):
        raise RuntimeError(f'Simulation failed, inspect {log}')
    return text.count('warning:')


def run(ng, model, corner, temp, supply):
    dest = BUILD / f'{corner}_{temp}_{supply}'
    dest.mkdir(parents=True, exist_ok=True)
    (dest / '.spiceinit').write_text('set ngbehavior=hsa\n')
    header = [f".lib '{model}' {corner}_{group}" for group in ('mos', 'bjt', 'res')]
    header += [f".include '{BUILD / 'views/analoglib.sp'}'", f'.temp {temp}', f'.param supply={supply}']
    deck = (ROOT / 'bench.cir').read_text().replace('@PREAMBLE@', '\n'.join(header))
    sizing, probes = sizing_deck()
    deck = deck.replace('@SIZING@', sizing).replace('@PROBES@', ' '.join(probes))
    warnings = simulate(ng, dest, 'cells', deck, ['cells.dat', 'sizing.dat'])
    ota = (ROOT / 'ota_demo.cir').read_text().replace('@PREAMBLE@', '\n'.join(header))
    warnings += simulate(ng, dest, 'ota', ota, ['ota.dat'])
    transfer = read_sweep(dest / 'ota.dat', 21)
    rows = read_sweep(dest / 'cells.dat', 15)
    if [r['v-sweep'] for r in rows] != list(range(15)):
        raise ValueError(f'Unexpected sweep axis in {data}')
    metrics, failed = measure(rows)
    vout = [r['v(out)'] for r in transfer]
    metrics['ota_out_V'] = vout[10]
    metrics['ota_gain_V_V'] = (vout[11]-vout[9])/0.002
    if not (0 < vout[0] < vout[-1] < supply and metrics['ota_gain_V_V'] > 1
            and all(b > a for a, b in zip(vout, vout[1:]))):
        failed.append('ota')
    result = dict(corner=corner, temp_C=temp, vdd_V=supply, **metrics,
                  warnings=warnings, failures=','.join(failed))
    sweep = read_sweep(dest / 'sizing.dat', 201)
    if any(abs(r['v-sweep']-i/100) > 1e-8 for i, r in enumerate(sweep)):
        raise ValueError('Unexpected gate sweep')
    return result, list(lookup(sweep, probes, corner, temp, supply))


def characterize(ng, model):
    model = model.resolve(strict=True)
    generate(BUILD / 'views', Params())
    for artifact in ('summary.csv', 'run.json', 'gm_id.csv'):
        (BUILD / artifact).unlink(missing_ok=True)
    rows, samples = [], []
    for case in itertools.product(CORNERS, TEMPS, SUPPLIES):
        row, points = run(ng, model, *case)
        rows.append(row)
        samples.extend(points)
    with (BUILD / 'gm_id.csv').open('w', newline='') as out:
        writer = csv.DictWriter(out, fieldnames=samples[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(samples)
    for corner, vdd in itertools.product(CORNERS, SUPPLIES):
        group = [r for r in rows if r['corner'] == corner and r['vdd_V'] == vdd]
        for a, b in zip(group, group[1:]):
            for name, sign in [('vbe_mV', -1), ('delta_vbe_mV', 1)]:
                if sign * (b[name] - a[name]) <= 0:
                    b['failures'] += ' ' + name + '_slope'
    with (BUILD / 'summary.csv').open('w', newline='') as out:
        writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    version = subprocess.check_output([ng, '-v'], text=True)
    summary = {'simulator': next(line.strip('* ') for line in version.splitlines() if 'ngspice-' in line),
               'model_entry': model.name, 'entry_sha256': hashlib.sha256(model.read_bytes()).hexdigest(),
               'netlist_sha256': hashlib.sha256((BUILD / 'views/analoglib.sp').read_bytes()).hexdigest(),
               'bench_sha256': {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                                for name in ('bench.cir', 'ota_demo.cir', 'characterize.py')},
               'cases': len(rows), 'failed': sum(bool(r['failures']) for r in rows)}
    (BUILD / 'run.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(summary)
    if summary['failed']:
        raise SystemExit('DC failures, see build/dc/summary.csv')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--ngspice', default='ngspice')
    parser.add_argument('--model', type=Path, required=True)
    args = parser.parse_args()
    characterize(args.ngspice, args.model)
