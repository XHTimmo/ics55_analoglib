"""Check every extracted terminal after collapsing interconnect resistance only."""
import csv,math,sys
from collections import Counter
import networkx as nx
from pathlib import Path
from circuit import Device


def parse(lines):
    header, = [line.split()[1:] for line in lines if line.lower().startswith('.subckt ')]
    devices = [Device.parse(line) for line in lines if line.startswith(('X','x'))]
    return header, devices


def signature(devices,uf,ports):
    graph=nx.Graph()
    for port in ports:
        graph.add_node(('net',uf[port]),kind=port)
    assert len(graph)==len(ports)
    for index,d in enumerate(devices):
        params=dict(p.lower().split('=') for p in d.params)
        dims=[]
        for k in ('w','l','lf','nf','bm','tm'):
            if k in params and (k!='nf' or d.model=='mom_3t'):
                v=params[k]; scale=1e-6 if v.endswith('u') else 1
                dims.append((k,round(float(v.rstrip('u'))*scale,12)))
        if d.model=='mom_3t': assert float(params.get('shielding',0))==0
        graph.add_node(index,kind=(d.model,tuple(dims)))
        roles=('TTB' if d.model.startswith(('re_','mom')) else 'CBE' if d.model.startswith('vpnp') else 'DGSB')
        assert len(roles)==len(d.pins)
        for role,pin in zip(roles,d.pins):
            node=('net',uf[pin])
            if node not in graph:graph.add_node(node,kind='internal')
            old=graph.get_edge_data(index,node,{}).get('pins','')
            graph.add_edge(index,node,pins=old+role)
    return graph


def verify(path,reference,header):
    text=path.read_text().replace('\\$','zz').replace('$','zz')
    uf=nx.utils.UnionFind(); nets=set();count=Counter(); circuit=[]
    for line in text.replace('\n+',' ').splitlines():
        if line.startswith(('Rext_','Cext_','Rred_','Cred_')):
            label,a,b,v=line.split()
            value=float(v.rstrip('fpnu'))
            assert math.isfinite(value) and value>0
            nets.update([a,b]);count[label[0]]+=1
            if label[0]=='R':uf.union(a,b)
        else:circuit.append(line)
    assert count['R'] and count['C']
    actual,devices=parse(circuit)
    assert actual==header,actual
    graph=signature(devices,uf,header[1:])
    print(path.name,len(devices),len(graph)-len(devices),count,flush=True)
    assert all(('net',uf[n]) in graph for n in nets),'island in interconnect'
    assert nx.is_isomorphic(reference,graph,node_match=lambda x,y:x==y,edge_match=lambda x,y:x==y),path
    return [path.stem,len(devices),len(graph)-len(devices),count['R'],count['C']]


if __name__=='__main__':
    if not __debug__: raise RuntimeError('Run without -O')
    work=Path('build/physical')
    header,parts=parse((work/'core.spice').read_text().splitlines())
    ref=signature(parts,nx.utils.UnionFind(),header[1:])
    corners=sys.argv[1:] or ['typ','cbest','cworst','rcbest','rcworst']
    rows=[verify(work/(c+'.spice'),ref,header) for c in corners]
    if len(rows)==5:
        with (work/'connectivity.csv').open('w',newline='') as f:
            w=csv.writer(f);w.writerow('corner devices nets wire_R wire_C'.split());w.writerows(rows)
