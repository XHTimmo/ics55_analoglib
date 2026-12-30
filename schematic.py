"""Generate editable sheets using the community ics55_pr symbol library."""
import os
import subprocess
from pathlib import Path


def placement(line):
    fields = line.split()
    model_index = next(i for i, v in enumerate(fields) if '=' in v) - 1 if '=' in line else len(fields)-1
    name, *nets = fields[:model_index]
    model = fields[model_index]
    params = ' '.join(fields[model_index+1:])
    if model.startswith('al55_'):
        return model, f'name={name}', zip([(-20, 20*j) for j in range(1, len(nets)+1)], nets, strict=True)
    if model == 'mom_3t':
        pins = [(0,-30), (0,30), (20,0)]
        props = ''
        prefix = 'C'
    elif model.startswith('re_'):
        pins = [(0,-30), (0,30), (20,0)]
        props = 'format="@spiceprefix@name @pinlist @model w=@w l=@l mr=1 flag_cc=@flag_cc"'
        prefix = 'R'
    elif model.startswith('vpnp'):
        pins = [(20,-30), (-20,0), (20,30)]
        props = 'format="X@name @pinlist @model"'
        prefix = 'Q'
    else:
        dy = 30 if model.startswith('p') else -30
        pins = [(20,dy), (-20,0), (20,-dy), (20,0)]
        props = 'm=1'
        prefix = 'M'
    return 'ics55_pr/' + model, f'name={prefix}{name[1:]} {params} {props}', zip(pins, nets, strict=True)


def sheet(cell):
    lines = ['v {xschem version=3.4.5 file_version=1.2}', 'G {}', 'K {}', 'V {}', 'S {}', 'E {}',
             f'T {{{cell.name}   /   {cell.function}}} -240 -150 0 0 0.4 0.4 {{layer=4}}']
    for i, pin in enumerate(cell.pins):
        lines.append(f'C {{iopin.sym}} -240 {40*i} 0 0 {{name=P{i} lab={pin}}}')
    for i, device in enumerate(cell.devices):
        model, attrs, connections = placement(device)
        x, y = 400*(i % 4), 220*(i // 4)
        lines.append(f'C {{{model}.sym}} {x} {y} 0 0 {{{attrs}}}')
        for j, ((dx, dy), label) in enumerate(connections):
            px, py = x+dx, y+dy
            if dy == 0 and dx > 0:
                lines.append(f'N {px} {py} {px+155} {py} {{}}')
                px += 155
            lines.append(f'C {{lab_pin.sym}} {px} {py} 0 {int(dx>0)} {{name=L{i}_{j} lab={label}}}')
    return '\n'.join(lines) + '\n'


def check(cells, root=None):
    root = Path(root).resolve() if root else Path(__file__).resolve().parent
    views = root / 'views/xschem'
    out = root / 'build/xschem'
    out.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, XSCHEM_USER_LIBRARY_PATH=str(views))
    for cell in cells:
        netlist = out / (cell.name + '.spice')
        netlist.unlink(missing_ok=True)
        with (out / (cell.name + '.log')).open('w') as log:
            subprocess.run([os.environ.get('XSCHEM', 'xschem'), '-n', '-s', '-q', '-x', '--no_x',
                            '--rcfile', env['XSCHEMRC'], '-o', out, views / (cell.name + '.sch')],
                           cwd=views, env=env, stdout=log, stderr=subprocess.STDOUT, check=True)
        text = netlist.read_text().replace('**.subckt', '.subckt').replace('**.ends', '.ends')
        body = [line.split() for line in text.split('.ends')[0].splitlines()
                if line.strip() and not line.startswith('*')]
        expected = [['.subckt', cell.name, *cell.pins]] + [d.split() for d in cell.devices]
        if (not body or body[0] != expected[0] or
                [row[1:] for row in body] != [row[1:] for row in expected] or any(
                not row[0].lower().startswith('x') for row in body[1:])):
            raise ValueError(f'Pin, model or parameter mismatch in {netlist}')
    print('Xschem netlists verified:', len(cells))


if __name__ == '__main__':
    from analoglib import library
    check(library())
