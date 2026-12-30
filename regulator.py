"""High-side OD33 regulator core shared by voltage and current references."""
from analoglib import Params


def mos(c, name, nets, kind, width, length):
    c.add(name, nets, kind+'mod3p3_lp', f'w={width}u', f'l={length}u', 'nf=1', 'mr=1')


def regulator(c, feedback, *, branches, width, length, caps, zero, bias=60, tail=2):
    # NMOS input stage and PMOS current-mirror load. A higher feedback voltage
    # raises the pass gate. The input reference only drives MOS gates.
    c.use('bias','nmos_mirror','bn tail g g',Params(wn_um=4,length_um=4,mirror_ratio=tail))
    c.string('bias','vdd','bn','g',4,bias)
    for i in range(2):
        c.use(f'dp{i}','nmos_diffpair', f'{feedback} vin diode gate tail g',
              Params(wn_um=10,length_um=4))
        c.use(f'pm{i}','pmos_mirror','diode gate vdd vdd',Params(wp_um=10,length_um=4))
    for net in branches:
        for i in range(2):
            mos(c,f'pass{net}{i}',f'{net} gate vdd vdd','p',width,length)
    # The disable clamp turns off the PMOS outputs. Bias is left on.
    mos(c,'off','gate en vdd vdd','p',6,1)
    c.string('zero', 'miller', feedback, 'g', 1, zero)
    for i in range(caps):
        c.add(f'comp{i}', 'gate miller g','mom_3t','lf=30u','nf=80','bm=1','tm=3','mr=1','shielding=0')
