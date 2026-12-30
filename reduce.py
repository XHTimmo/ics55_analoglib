"""Reduce extracted parasitics and check each result against the physical source."""
import csv
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import networkx as nx
from connectivity import parse, signature, verify


def reduce(corner):
    src = work / (corner+'.spice')
    target = work / (corner+'.reduced.spice')
    target.unlink(missing_ok=True)
    with (work / (corner+'.reduce.log')).open('w') as log:
        subprocess.run([Path(sys.executable).parent/'netlist','reduce',src,'--ticer-tau','1p','-o',target],
                       stdout=log,stderr=subprocess.STDOUT,check=True)
    return verify(target,reference,header)


if __name__=='__main__':
    if not __debug__: raise RuntimeError('Run without -O')
    work=Path('build/physical')
    header,devices=parse((work/'core.spice').read_text().splitlines())
    reference=signature(devices,nx.utils.UnionFind(),header[1:])
    with ThreadPoolExecutor(5) as pool:
        rows=list(pool.map(reduce,sys.argv[1:] or ['typ','cbest','cworst','rcbest','rcworst']))
    with (work/'reduced.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow('corner devices nets wire_R wire_C'.split())
        writer.writerows(rows)
