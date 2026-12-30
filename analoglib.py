"""Generate ICS55 pre-layout circuit views from one ordered pin list per cell."""
import argparse
import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path

from schematic import sheet


@dataclass(frozen=True)
class Params:
    wn_um: float = 4
    wp_um: float = 8
    length_um: float = 1
    mirror_ratio: int = 1
    pnp_ratio: int = 8
    resistor_ratio: int = 4
    rw_um: float = 0.6
    rl_um: float = 20

    def __post_init__(self):
        for name, value in asdict(self).items():
            if name.endswith('_ratio'):
                low = 2 if name == 'pnp_ratio' else 1
                if type(value) is not int or not low <= value <= 64:
                    raise ValueError(f'{name} requires an integer in [{low}, 64]')
            elif type(value) not in (float, int) or not math.isfinite(value) or value <= 0:
                raise ValueError(f'{name} requires a positive finite dimension')


@dataclass(frozen=True)
class Cell:
    name: str
    pins: tuple[str, ...]
    function: str
    devices: tuple[str, ...]

    def spice(self):
        return '\n'.join([f'* {self.function}', f'.subckt {self.name} ' + ' '.join(self.pins),
                          *self.devices, f'.ends {self.name}', ''])

    def symbol(self):
        height = 20 * (len(self.pins) + 1)
        rows = ['v {xschem version=3.4.5 file_version=1.2}', 'G {}',
                'K {type=subcircuit\nformat="@name @pinlist @symname"\ntemplate="name=X1"}',
                'V {}', 'S {}', 'E {}', f'B 4 0 0 260 {height} {{}}',
                'T {@name} 0 -20 0 0 0.25 0.25 {}',
                f'T {{@symname}} 0 {height + 5} 0 0 0.25 0.25 {{}}']
        for i, pin in enumerate(self.pins, 1):
            y = 20 * i
            rows.extend([f'L 4 -20 {y} 0 {y} {{}}',
                         f'B 5 -22.5 {y-2.5} -17.5 {y+2.5} {{name={pin} dir=inout}}',
                         f'T {{{pin}}} 6 {y-6} 0 0 0.23 0.23 {{}}'])
        return '\n'.join(rows) + '\n'


def library(p=Params()):
    cells = []

    def add(name, pins, function, *devices):
        cells.append(Cell('al55_' + name, tuple(pins.split()), function, devices))

    def mos(label, kind, nets):
        w = p.wn_um if kind == 'n' else p.wp_um
        return f'X{label} {nets} {kind}mod3p3_lp w={w}u l={p.length_um}u nf=1 mr=1'

    def resistor(label, a, b):
        return (f'XR{label} {a} {b} sub re_ppo_sab_3t w={p.rw_um}u '
                f'l={p.rl_um}u mr=1 flag_cc=1')

    def series(tag, a, b, count):
        nodes = [a] + [f'r{tag}_{i}' for i in range(1, count)] + [b]
        return [resistor(f'{tag}_{i}', x, y) for i, (x, y) in enumerate(zip(nodes, nodes[1:]))]

    for kind in 'np':
        add(kind + 'mos_mirror', 'ref out src bulk', 'Unit reference, parallel output units',
            mos('ref', kind, 'ref ref src bulk'),
            *(mos(f'out{i}', kind, 'out ref src bulk') for i in range(p.mirror_ratio)))
        add(kind + 'mos_diffpair', 'inp inn dp dn tail bulk', 'External tail bias required',
            mos('p', kind, 'dp inp tail bulk'), mos('n', kind, 'dn inn tail bulk'))

    add('active_load', 'dp dn bias vdd', 'Matched PMOS current-source loads, external gate bias',
        mos('p', 'p', 'dp bias vdd vdd'), mos('n', 'p', 'dn bias vdd vdd'))
    add('transmission_gate', 'a b en enb vdd vss', 'Complementary controls supplied externally',
        mos('n', 'n', 'a en b vss'), mos('p', 'p', 'a enb b vdd'))
    add('pnp_ratio_array', 'e1 en sub', 'Diode-connected vertical PNP units, common substrate',
        'Xunit sub sub e1 vpnp1p2_2x_lp',
        *(f'Xbank{i} sub sub en vpnp1p2_2x_lp' for i in range(p.pnp_ratio)))
    add('resistor_ratio', 'hi tap lo sub', 'Upper to lower segment ratio N:1',
        *series('top', 'hi', 'tap', p.resistor_ratio), resistor('low', 'tap', 'lo'))
    add('ctat_core', 'vbe sub', 'Forward voltage at externally forced current',
        'Xbe sub sub vbe vpnp1p2_2x_lp')
    add('ptat_core', 'unit bank sub', 'Differential delta-VBE at equal external currents',
        'Xpair unit bank sub al55_pnp_ratio_array')
    # Pull up an NMOS bias node while a separate monitor is low. The monitor
    # must remain asserted after startup. A current-limiting resistor is in series.
    add('startup_cell', 'bias ready vdd sub', 'Active-low PMOS startup injection, external ready',
        mos('kick', 'p', 'feed ready vdd vdd'), *series('lim', 'feed', 'bias', 4))
    trim = [resistor('base', 'hi', 's0')]
    for bit, end in enumerate(('s1', 's2', 'lo')):
        trim.extend(series(str(bit), f's{bit}', end, 2 ** bit))
        trim.append(mos(f'bypass{bit}', 'n', f's{bit} b{bit} {end} sub'))
    add('trim_resistor', 'hi lo b0 b1 b2 sub', 'Low-side string, high bits bypass 1/2/4 units', *trim)
    return cells


def generate(dest, params):
    cells = library(params)
    symbols = dest / 'xschem'
    symbols.mkdir(parents=True, exist_ok=True)
    (dest / 'analoglib.sp').write_text('* ICS55 AnalogLib - include models separately\n' +
                                       '\n'.join(c.spice() for c in cells))
    for cell in cells:
        (symbols / (cell.name + '.sym')).write_text(cell.symbol())
        (symbols / (cell.name + '.sch')).write_text(sheet(cell))
    catalog = {'process': 'ICS55', 'stage': 'pre_layout', 'parameters': asdict(params),
               'cells': [{'name': c.name, 'pins': c.pins, 'function': c.function,
                          'symbol': f'xschem/{c.name}.sym', 'schematic': f'xschem/{c.name}.sch'} for c in cells]}
    (dest / 'cells.json').write_text(json.dumps(catalog, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', type=Path, help='JSON overrides of Params defaults')
    parser.add_argument('--out', type=Path, default=Path('build/views'))
    args = parser.parse_args()
    generate(args.out, Params(**json.loads(args.config.read_text())) if args.config else Params())
