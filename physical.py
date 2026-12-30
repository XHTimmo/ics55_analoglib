"""Flat OD33 macro builder adapted from ics55_ecos_por/layout.py. Units: nm."""
from collections import defaultdict
from pathlib import Path
import json
import klayout.db as k
from ics55_pycell_lib import draw, extra2, layout, tech


def geometry(d):
    return {key: float(value.rstrip('u')) for key,value in (s.split('=') for s in d.params)}


class Macro:
    def __init__(self, circuit, width, height, ground='g'):
        self.c = circuit
        self.width, self.height, self.ground = width, height, ground
        self.ly = k.Layout()
        self.ly.dbu = .001
        self.cell = self.ly.create_cell(circuit.name)
        self.buses = defaultdict(list)
        self.placed = {}
        self.parts = {d.name: d for d in circuit.parts}

    def box(self, layer, x1, y1, x2, y2):
        self.cell.shapes(self.ly.layer(*tech.LAYERS[layer])).insert(k.Box(x1,y1,x2,y2))

    def via(self, x, y, n):
        self.box('VIA'+str(n),x-45,y-45,x+45,y+45)
        for j in (n,n+1):
            w = 150 if j==2 else 95
            self.box('MET'+str(j),x-w,y-95,x+w,y+95)

    def device(self, dev, x, y, **kw):
        _,defaults,check,paint = (draw.DEVICES | extra2.DEVICES)[dev]
        p = defaults(dev)
        p.update(kw,doports=0)
        q = check(dev,p.copy())
        for key in kw:
            if p[key] != q[key]:
                raise ValueError((dev,key,p[key],q[key]))
        unit = self.ly.create_cell('p'+str(self.ly.cells()))
        layout.insert(paint(dev,p),self.ly,unit)
        self.cell.insert(k.CellInstArray(unit.cell_index(),k.Trans(x,y)))
        return [v for v in paint(dev,dict(p,doports=1)).layers()[1] if v[4]]

    def place(self, d, x, y, **kw):
        if d.name in self.placed:
            raise ValueError(d.name)
        self.placed[d.name] = [x,y]
        return self.device(d.model,x,y,**kw)

    def route(self, net, x, y, track, metal='MET1'):
        if metal=='MET1':
            self.via(x,y,1)
        self.box('MET2',min(x,track)-95,y-95,max(x,track)+95,y+95)
        self.via(track,y,2)
        self.buses[net].append((track,y,3))

    def mos(self, d, x, y=23000):
        p = geometry(d)
        w, length = p['w'], p['l']
        if d.model not in ('nmod3p3_lp','pmod3p3_lp') or p['nf'] != 1 or p['mr'] != 1:
            raise ValueError(d)
        points = self.place(d,x,y,w=w,l=length,nf=1,gc='top',guard=0)
        pm = d.model.startswith('p')
        self.device('ntap' if pm else 'ptap',x-1350,y,mv=1)
        for layer in (['NW','TGOX'] if pm else ['TGOX']):
            self.box(layer,x-1500,y-440,x+round(length*1000)+860,y+round(w*1000)+440)
        for key,metal,dx,dy,_ in points+[('B','MET1',-1100,250,None)]:
            offset = dict(B=-1100,S=-600,G=-100,D=max(1550,dx+350))[key]
            self.route(d.pins['DGSB'.index(key)],x+dx,y+dy,x+offset,metal)
        return x+max(4200,round(length*1000)+3400)

    def pnp9(self, parts, x, y):
        # Centre unit surrounded by eight identical parallel devices.
        single,*bank = parts
        if len(bank)!=8 or len({d.pins for d in bank})!=1:
            raise ValueError('Expected 1:8 PNP array')
        for i,d in enumerate(bank[:4]+[single]+bank[4:]):
            if d.model!='vpnp1p2_2x_lp' or d.pins[:2]!=(self.ground,self.ground):
                raise ValueError(d)
            xx,yy=x+6500*(i%3),y+6000*(i//3)
            for key,metal,dx,dy,_ in self.place(d,xx,yy):
                shift = dict(B=-800,C=800,E=400 if i==4 else 0)[key]
                self.route(d.pins['CBE'.index(key)],xx+dx,yy+dy,xx+dx+shift,metal)

    def mom(self, d, x, y=2800):
        p=geometry(d)
        if (p['bm'],p['tm'],p['shielding'],p['mr'])!=(1,3,0,1):
            raise ValueError(d)
        for key,metal,dx,dy,_ in self.place(d,x,y,lf=p['lf'],nf=int(p['nf']),bm=1,tm=3,shielding=0):
            nx=x+dx
            if key=='B':
                yy=y+dy
                self.via(nx,yy,1)
            else:
                yy=y-360
                self.box('MET2',nx-70,yy-95,nx+70,y+50)
            for n in (2,3,4): self.via(nx,yy,n)
            for m in ('MET3','MET4'):
                self.box(m,nx-150,yy-95,nx+150,yy+95)
            self.buses[d.pins[['PLUS','MINUS','B'].index(key)]].append((nx,yy,5))
        return x+round(p['lf']*1000)+3500

    def resistor_pin(self, net, x, y):
        tracks = [a for group in self.buses.values() for a,_,m in group if m==3]
        for j in range(0,2001,5):
            for lane in (x+j,x-j):
                if all(abs(lane-z)>=350 for z in tracks):
                    self.route(net,x,y,lane)
                    return
        raise ValueError(f'No free track at {x}')

    def string(self, parts, x, y):
        # Fold adjacent identical units and connect their alternating ends on M1.
        p=geometry(parts[0])
        pitch = round(p['w']*1000)+900
        for j,d in enumerate(parts):
            if geometry(d)!=p or d.pins[2]!=self.ground or d.model!='re_ppo_sab_3t':
                raise ValueError(d)
            self.place(d,x-round(p['w']*500),y,w=p['w'],l=p['l'],guard=0)
            bot=y-255
            top=y+round(p['l']*1000)+255
            if j==0: self.resistor_pin(d.pins[0],x,bot)
            end=top if j%2==0 else bot
            if j+1==len(parts):
                self.resistor_pin(d.pins[1],x,end)
            else:
                if d.pins[1]!=parts[j+1].pins[0]: raise ValueError(d)
                self.box('MET1',x,end-80,x+pitch,end+80)
            x+=pitch
        return x+700

    def guard(self, y):
        self.device('pguard',1500,y,w=(self.width-3000)/1000,l=(self.height-2000-y)/1000)
        for xx in (1425,self.width-1425): self.route(self.ground,xx,y+500,xx)

    def save(self, dest, bus_y=37000):
        if self.placed.keys()!=self.parts.keys():
            raise ValueError(self.parts.keys()-self.placed.keys())
        self.cell.flatten(True)
        ports = self.c.ports
        order = list(ports)+sorted(set(self.buses)-set(ports))
        pins = {}
        for i,net in enumerate(order):
            y=bus_y+i*480
            pts=self.buses[net]
            for xx,yy,m in pts:
                self.box('MET'+str(m),xx-90,min(yy,y)-90,xx+90,max(yy,y)+90)
                self.via(xx,y,min(m,4))
            lo=400 if net in ports else min(z[0] for z in pts)-150
            self.box('MET4',lo,y-100,max(z[0] for z in pts)+150,y+100)
            if net in ports:
                pins[net]=[500,y-90,1000,y+90]
                self.box('MET4pin',*pins[net])
                self.cell.shapes(self.ly.layer(*tech.LAYERS['MET4'])).insert(k.Text(net,k.Trans(750,y)))
        b=self.cell.bbox()
        if b.left<0 or b.bottom<0 or b.right>self.width or b.top>self.height:
            raise ValueError(b)
        dest=Path(dest)
        dest.mkdir(parents=True,exist_ok=True)
        opts=k.SaveLayoutOptions()
        opts.gds2_write_timestamps=False
        self.ly.write(str(dest/'core.gds'),opts)
        (dest/'core.spice').write_text(self.c.cell().spice())
        (dest/'placement.json').write_text(json.dumps(dict(pins=pins,placed=self.placed,
                    width=self.width,height=self.height,units='nm'),indent=2)+'\n')
        lines=['* ICS55 analog macro',f'.subckt {self.c.name} '+ ' '.join(ports)]
        for d in self.c.parts:
            name='M'+d.name[1:] if len(d.pins)==4 else d.name
            params=[p for p in d.params if not p.startswith(('mr=','nf=' if len(d.pins)==4 else 'flag_cc='))]
            if d.model=='vpnp1p2_2x_lp':
                name='Q'+d.name[1:]
                params=['AREA=4p']
            lines.append(' '.join([name,*d.pins,d.model,*params]))
        (dest/'core.cdl').write_text('\n'.join(lines+[f'.ends {self.c.name}', '.end','']))
        print(len(self.placed),'devices',len(order),'buses',b)
