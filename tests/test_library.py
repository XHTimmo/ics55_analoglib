import csv
import hashlib
import itertools
import json
import re
import tempfile
import unittest
from pathlib import Path

from analoglib import Params, generate, library
from characterize import CORNERS, TEMPS, SUPPLIES, read_sweep
from size import estimate


class LibraryTests(unittest.TestCase):
    def test_generated_files(self):
        def files(path):
            return {p.relative_to(path): p.read_bytes() for p in path.rglob('*') if p.is_file()}
        with tempfile.TemporaryDirectory() as tmp:
            generate(Path(tmp), Params())
            self.assertEqual(files(Path(tmp)), files(Path('views')))

    def test_connectivity(self):
        cells = library()
        names = {c.name for c in cells}
        self.assertEqual(len(names), 12)
        arity = {'nmod3p3_lp': 4, 'pmod3p3_lp': 4, 'vpnp1p2_2x_lp': 3, 're_ppo_sab_3t': 3}
        arity.update({c.name: len(c.pins) for c in cells})
        bench = Path('bench.cir').read_text()
        for c in cells:
            self.assertIn(c.name, bench + '\n' + '\n'.join(d for t in cells for d in t.devices))
            self.assertEqual(re.findall(r'B 5 .*?name=(\w+)', c.symbol()), list(c.pins))
            instances, nodes = set(), []
            for d in c.devices:
                inst, *nets, model = [item for item in d.split() if '=' not in item]
                self.assertNotIn(inst.lower(), instances)
                instances.add(inst.lower())
                self.assertEqual(arity[model], len(nets))
                nodes.extend(nets)
            self.assertTrue(set(c.pins) <= set(nodes))
            for net in set(nodes) - set(c.pins):
                self.assertGreater(nodes.count(net), 1, (c.name, net))

    def test_parameters(self):
        cells = {c.name: c for c in library(Params(mirror_ratio=3, resistor_ratio=2, pnp_ratio=5, wn_um=6))}
        self.assertEqual(len(cells['al55_pnp_ratio_array'].devices), 6)
        self.assertEqual(len(cells['al55_resistor_ratio'].devices), 3)
        self.assertEqual(len(cells['al55_nmos_mirror'].devices), 4)
        self.assertIn('w=6u', cells['al55_nmos_diffpair'].spice())
        for invalid in [dict(mirror_ratio=0), dict(pnp_ratio=1), dict(resistor_ratio=1.5),
                        dict(wn_um=-1), dict(length_um=float('nan')), dict(wp_um=True)]:
            with self.assertRaises(ValueError):
                Params(**invalid)

    def test_sizing(self):
        points = [dict(type='n', corner='tt', l_um=1, temp_C=27, vdd_V=3.3,
                       gm_id_invV=x, id_uA_um=y) for x, y in [(10, 5), (15, 2)]]
        self.assertEqual(estimate(points, 'n', 1, 14, 10)['estimated_width_um'], 5)
        for kind, target in [('p', 14), ('n', 20)]:
            with self.assertRaises(ValueError):
                estimate(points, kind, 1, target, 10)

    def test_reject_bad_simulation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'wave'
            for text in ['x y\n1 nan\n2 1', 'x y\n1 2', 'x y\n1 2\n3']:
                path.write_text(text)
                with self.assertRaises(ValueError):
                    read_sweep(path, 2)

    def test_reference_summary(self):
        meta = json.loads(Path('reports/run.json').read_text())
        self.assertEqual(meta['netlist_sha256'], hashlib.sha256(Path('views/analoglib.sp').read_bytes()).hexdigest())
        for name, digest in meta['bench_sha256'].items():
            self.assertEqual(hashlib.sha256(Path(name).read_bytes()).hexdigest(), digest)
        with Path('reports/summary.csv').open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), meta['cases'])
        self.assertEqual(meta['failed'], 0)
        self.assertFalse(any(r['failures'] for r in rows))
        self.assertCountEqual([(r['corner'], int(r['temp_C']), float(r['vdd_V'])) for r in rows],
                              itertools.product(CORNERS, TEMPS, SUPPLIES))
