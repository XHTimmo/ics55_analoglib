"""Flatten parameterized AnalogLib cells for downstream macros and physical views."""
from dataclasses import dataclass
from functools import lru_cache
from math import isfinite
from pathlib import Path
import re
from analoglib import Cell, Params, library
from schematic import sheet


@lru_cache(maxsize=128)
def catalog(params):
    return {cell.name: cell for cell in library(params)}


@dataclass(frozen=True)
class Device:
    name: str
    pins: tuple
    model: str
    params: tuple

    @classmethod
    def parse(cls, line):
        fields = line.split()
        split = next((i for i, token in enumerate(fields) if '=' in token), len(fields))
        return cls(fields[0], tuple(fields[1:split-1]), fields[split-1], tuple(fields[split:]))

    def spice(self):
        return ' '.join((self.name, *self.pins, self.model, *self.params))


class Circuit:
    def __init__(self, name, ports):
        self.name, self.ports = name, tuple(ports.split())
        self.parts = []
        self.names = set()

    def add(self, name, pins, model, *params):
        nets = tuple(pins.split())
        key = 'X' + name
        if not all(re.fullmatch('[A-Za-z][A-Za-z0-9_]*', s) for s in (key, *nets)):
            raise ValueError(f'Invalid identifier in {key} {nets}')
        if key.lower() in self.names:
            raise ValueError(f'Duplicate instance {key}')
        self.names.add(key.lower())
        self.parts.append(Device(key, nets, model, params))

    def use(self, label, cell, pins, params=Params()):
        cells = catalog(params)

        def expand(prefix, model, nodes):
            spec = cells[model]
            mapping = dict(zip(spec.pins, nodes, strict=True))
            for line in spec.devices:
                d = Device.parse(line)
                name = prefix + '_' + d.name[1:]
                nets = [mapping.get(pin, prefix + '_' + pin) for pin in d.pins]
                if d.model in cells:
                    expand(name, d.model, nets)
                else:
                    self.add(name, ' '.join(nets), d.model, *d.params)
        expand(label, 'al55_' + cell, pins.split())

    def string(self, label, hi, lo, sub, count, length, width=0.6):
        if type(count) is not int or count <= 0 or not all(isfinite(x) and x > 0 for x in (width, length)):
            raise ValueError('Invalid resistor string')
        nodes = [hi] + [f'{label}_{i}' for i in range(1, count)] + [lo]
        for i, (a, b) in enumerate(zip(nodes, nodes[1:])):
            self.add(f'R{label}_{i}', f'{a} {b} {sub}', 're_ppo_sab_3t', f'w={width}u',
                     f'l={length}u', 'mr=1', 'flag_cc=1')

    def cell(self):
        used = [net for d in self.parts for net in d.pins]
        if not set(self.ports) <= set(used) or any(used.count(n) < 2 for n in set(used)-set(self.ports)):
            raise ValueError('Missing terminal or floating internal node')
        return Cell(self.name, self.ports, 'ICS55', tuple(d.spice() for d in self.parts))

    def write(self, dest):
        dest = Path(dest)
        sch = dest / 'xschem'
        sch.mkdir(parents=True, exist_ok=True)
        cell = self.cell()
        (dest / (cell.name+'.sp')).write_text(cell.spice())
        (sch / (cell.name+'.sym')).write_text(cell.symbol())
        (sch / (cell.name+'.sch')).write_text(sheet(cell))
