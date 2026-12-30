"""Physical test coupon for the twelve default cells. No external PADs."""
from circuit import Circuit


def fixture():
    circuits = {
        'nmos_mirror': 'nr no g g', 'pmos_mirror': 'pr po vdd vdd',
        'nmos_diffpair': 'ip inn ndp ndn nt g', 'pmos_diffpair': 'ip inn pdp pdn pt vdd',
        'active_load': 'lp ln pr vdd', 'transmission_gate': 'sa sb en enb vdd g',
        'pnp_ratio_array': 'p1 p8 g', 'resistor_ratio': 'hi tap g g',
        'ctat_core': 'ct g', 'ptat_core': 'unit bank g',
        'startup_cell': 'bias tap vdd g', 'trim_resistor': 'trim g b0 b1 b2 g',
    }
    ports = list(dict.fromkeys(('vdd g '+' '.join(circuits.values())).split()))
    c = Circuit('al55_coupon',' '.join(ports))
    for name, pins in circuits.items(): c.use(name, name, pins)
    return c


def build():
    from physical import Macro
    c = fixture()
    m = Macro(c,160000,88000)
    x=4000
    for d in c.parts:
        if len(d.pins)==4: x=m.mos(d,x)
    for label in ('pnp_ratio_array','ptat_core'):
        m.pnp9([d for d in c.parts if d.name.startswith('X'+label+'_')],x+2000,20000)
        x+=22000
    single=next(d for d in c.parts if d.name.startswith('Xctat_core'))
    for key,_,dx,dy,_ in m.place(single,x,23000):
        m.route(single.pins['CBE'.index(key)],x+dx,23000+dy,x+dx+dict(B=-800,E=0,C=800)[key])
    x=4400
    for d in c.parts:
        if d.model=='re_ppo_sab_3t': x=m.string([d],x,62500)
    m.guard(59500)
    m.save('build/physical',bus_y=38500)


if __name__=='__main__': build()
