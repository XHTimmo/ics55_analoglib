import unittest
from circuit import Circuit
from regulator import regulator


class RegulatorTests(unittest.TestCase):
    def test_polarity_and_connections(self):
        c=Circuit('buf','vdd g vin en out')
        regulator(c,'out',branches=['out'],width=10,length=1,caps=8,zero=11)
        c.cell()
        parts={d.name:d for d in c.parts}
        self.assertEqual(parts['Xdp0_p'].pins,('diode','out','tail','g'))
        self.assertEqual(parts['Xdp0_n'].pins,('gate','vin','tail','g'))
        self.assertEqual(parts['Xoff'].pins,('gate','en','vdd','vdd'))
        self.assertEqual(parts['XRzero_0'].pins,('miller','out','g'))
        self.assertEqual(sum(d.model=='mom_3t' for d in c.parts),8)
        self.assertTrue(all(d.pins==('gate','miller','g') for d in c.parts if d.model=='mom_3t'))

    def test_matched_pass_branches(self):
        c=Circuit('current','vdd g vin en out')
        regulator(c,'sense',branches=['sense','out'],width=8,length=5,caps=4,zero=20)
        c.string('sense','sense','g','g',3,30)
        c.cell()
        parts={d.name:d for d in c.parts}
        for i in range(2):
            a,b=parts[f'Xpassout{i}'],parts[f'Xpasssense{i}']
            self.assertEqual((a.model,a.pins[1:],a.params),(b.model,b.pins[1:],b.params))
