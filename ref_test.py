"""Offline consistency checks for a released reference and its public reports."""
import csv
import hashlib
import json
import re
import tempfile
import unittest
from pathlib import Path
from reference import design


def table(name):
    with Path('reports',name+'.csv').open() as f:
        return list(csv.DictReader(f))


class ReferenceTest(unittest.TestCase):
    def setUp(self):
        self.c=design()
        self.current=self.c.name=='ics55_iref'

    def test_views(self):
        with tempfile.TemporaryDirectory() as work:
            self.c.write(work)
            for path in Path(work).rglob('*'):
                if path.is_file(): self.assertEqual(path.read_bytes(),(Path('views')/path.relative_to(work)).read_bytes())
        blackbox=Path('views',self.c.name+'.v').read_text()
        pins=re.sub(r'\b(?:input|output|wire|inout)\b','',blackbox.split('module '+self.c.name+'(')[1].split(')')[0])
        self.assertEqual(tuple(x.strip() for x in pins.split(',')),self.c.ports)
        self.assertEqual([d.pins[1] for d in self.c.parts if 'vin' in d.pins],['vin','vin'])
        self.assertEqual(len(self.c.parts),65 if self.current else 32)

    def test_evidence(self):
        meta=json.loads(Path('reports/physical.json').read_text())
        self.assertEqual(meta['schematic_sha256'],hashlib.sha256(self.c.cell().spice().encode()).hexdigest())
        self.assertEqual(meta['erc'],0)
        self.assertEqual(meta['lvs'],'match')
        for name in ('connectivity','reduced'):
            rows=table(name)
            self.assertEqual(len(rows),5)
            for row in rows:
                self.assertEqual(int(row['devices']),len(self.c.parts))
                self.assertEqual(int(row['nets']),53 if self.current else 13)

    def test_screens(self):
        lo,hi=(9.5,10.5) if self.current else (1.176,1.224)
        for name,total in [('pvt',135),('mc',128),('tran',30 if self.current else 60),
                           ('ac',30 if self.current else 120),('post',15)]:
            rows=table(name)
            self.assertEqual(len(rows),total)
            for r in rows:
                self.assertFalse(r['failures'],r)
                if name=='ac': self.assertTrue(55<=float(r['pm_deg'])<180)
                elif name=='tran': self.assertTrue(lo<=float(r['low'])<=float(r['high'])<=hi)
                else:
                    self.assertTrue(lo<=float(r['minimum'])<=float(r['maximum'])<=hi)
                    if self.current and name!='post': self.assertGreater(float(r['min_step_nA']),0)
                    if name=='post': self.assertTrue(lo<=float(r['step_low'])<=float(r['step_high'])<=hi)
        pvt=table('pvt')
        self.assertEqual(len({(r['model'],r['code'],r['bgr_code']) for r in pvt}),45)
        self.assertEqual(len({(r['model'],r['vdd']) for r in pvt}),135)
        self.assertEqual([int(r['seed']) for r in table('mc')],list(range(1,129)))


if __name__=='__main__': unittest.main(verbosity=2)
