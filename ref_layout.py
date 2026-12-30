"""OD33 floorplan for high-side reference regulators."""
from collections import defaultdict
from physical import Macro


def build(c):
    m=Macro(c, max(200000, 34000*sum(d.model=='mom_3t' for d in c.parts)+3000),
            52000+round(max(float(d.params[1].split('=')[1][:-1]) for d in c.parts
                            if d.model=='re_ppo_sab_3t')*1000))
    groups=defaultdict(list)
    for d in c.parts:
        if d.model=='re_ppo_sab_3t': groups[d.name.rsplit('_',1)[0]].append(d)
    x=4000
    for prefix in ('Xbias','Xdp','Xpm','Xpass','Xoff','Xsw','Xsink'):
        batch=[d for d in c.parts if d.name.startswith(prefix)]
        if len(batch)==4:
            if prefix=='Xpass': batch=[batch[i] for i in (0,2,3,1)]
            else: batch=[batch[i] for i in (0,1,3,2)]
        for d in batch: x=m.mos(d,x)
    x=3000
    for d in c.parts:
        if d.model=='mom_3t': x=m.mom(d,x)
    x=4500
    for batch in groups.values(): x=m.string(batch,x,48000)
    m.guard(45100)
    m.save('build/physical',bus_y=35000)


if __name__=='__main__':
    from reference import design
    build(design())
