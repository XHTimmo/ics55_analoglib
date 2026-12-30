import unittest
from analoglib import Params
from circuit import Circuit, Device
from fixture import fixture


class CompositionTests(unittest.TestCase):
    def test_coupon(self):
        c=fixture()
        self.assertEqual(len(c.parts),52)
        self.assertEqual(len(c.ports),32)
        self.assertEqual(len(c.cell().devices),len(c.parts))
        for d in c.parts:
            self.assertEqual(Device.parse(d.spice()),d)
            self.assertFalse(d.model.startswith('al55_'))

    def test_nested_array(self):
        c=Circuit('test','a b g')
        c.use('thermal','ptat_core','a b g',Params(pnp_ratio=4))
        self.assertEqual(len(c.cell().devices),5)
        self.assertEqual([d.pins[-1] for d in c.parts],list('abbbb'))
        with self.assertRaises(ValueError): c.use('THERMAL','ptat_core','a b g')
        with self.assertRaises(ValueError): c.use('bad','ptat_core','a b')

    def test_resistor_nodes(self):
        c=Circuit('test','a b g')
        c.string('s','a','b','g',3,25)
        self.assertEqual(c.parts[1].pins,('s_1','s_2','g'))
        c.add('bad','a open g','re_ppo_sab_3t')
        with self.assertRaises(ValueError): c.cell()
