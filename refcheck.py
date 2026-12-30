"""Characterize a regulated reference with a transistor-level BGR upstream."""
import cmath
import csv
import itertools
import math
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from refbench import BUILD, CODES, LIB, simulate
from reference import design
from mismatch import local_models, draw

C=design()
CURRENT=C.name=='ics55_iref'
REPORT=BUILD/'reports'
REPORT.mkdir(exist_ok=True,parents=True)
TT='tt_tt_tt'
CORNERS=[TT,'ff_ff_ff','ss_ss_ss','snfp_ss_ff','fnsp_ff_ss']
RC=['typ','cbest','cworst','rcbest','rcworst']


def run(name, fn, cases):
    out=REPORT/(name+'.csv')
    out.unlink(missing_ok=True)
    with ThreadPoolExecutor(int(os.getenv('JOBS','8'))) as pool:
        rows=[r for result in pool.map(fn,cases) for r in result]
    with out.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader();writer.writerows(rows)
    failures=sum(bool(r['failures']) for r in rows)
    print(name,len(rows),'failed',failures,flush=True)
    if failures: raise SystemExit(1)


def calibrate(path, **kw):
    if not CURRENT: return 0,0
    rows=simulate(path+'/trim',C,code=None,cmd='dc Vcode 0 31 1',**kw)
    if [r[0] for r in rows]!=list(range(32)): raise ValueError(path)
    return min(range(32),key=lambda i:abs(rows[i][3]-10e-6)),min((b[3]-a[3])*1e9 for a,b in zip(rows,rows[1:]))


def value(x): return x*1e6 if CURRENT else x


def check_range(lo,hi):
    return 9.5<=lo<=hi<=10.5 if CURRENT else 1.176<=lo<=hi<=1.224


def dc(path,model,v,code,**kw):
    rows=simulate(path,C,cmd='dc temp -40 125 5',model=model,supply=v,code=code,**kw)
    if [r[0] for r in rows]!=list(range(-40,126,5)): raise ValueError(path)
    vals=[value(r[3]) for r in rows]
    return dict(minimum=min(vals),maximum=max(vals),max_supply_uA=max(r[4]*1e6 for r in rows),
                max_error=max(abs(value(r[3])- (10 if CURRENT else r[2])) for r in rows))


def pvt(model):
    path='pvt/'+model
    code,step=calibrate(path,model=model)
    rows=[]
    for v in (3,3.3,3.6):
        info=dc(f'{path}/{v}',model,v,code)
        passed=check_range(info['minimum'],info['maximum']) and (not CURRENT or step>0)
        rows.append(dict(model=model,vdd=v,bgr_code=CODES[model],code=code,min_step_nA=step,
                         **info,failures='' if passed else 'range_or_trim'))
    return rows


def loop(args):
    model,v,t,cl,load=args
    path=f'ac/{model}_{v}_{t}_{cl}_{load}'
    rows=simulate(path,C,model=model,supply=v,temp=t,code=TRIM[model],injection=True,
                  cl=cl,load=f'{load}u',cmd='ac dec 50 1 1G')
    gains=[(f,-complex(a,b)/complex(c,d)) for f,a,b,c,d in rows]
    crossings=[(p,q) for p,q in zip(gains,gains[1:]) if abs(p[1])>=1>abs(q[1])]
    if not crossings: raise ValueError(path)
    (f1,g1),(f2,g2)=crossings[0]
    alpha=math.log(abs(g1))/math.log(abs(g1/g2))
    phase=180+math.degrees(cmath.phase(g1)+alpha*cmath.phase(g2/g1))
    passed=len(crossings)==1 and 55<=phase<180 and gains[0][1].real>1
    return [dict(model=model,vdd=v,temp=t,cl_pF=cl,load_uA=load,pm_deg=phase,
                 unity_Hz=f1*(f2/f1)**alpha,failures='' if passed else 'phase')]


def dynamic(path,model,v,t,cl,**kw):
    ramp=f'pwl(0 0 10u {v})'
    en=f'pwl(0 0 110u 0 112u {v} 172u {v} 174u 0 210u 0 212u {v})'
    clamp='pwl(0 0 10u 1.2 132u 1.2 133u 0.6 145u 0.6 146u 1.8 158u 1.8 159u 1.2)'
    load='pwl(0 0 132u 0 133u 50u 145u 50u 146u 0 230u 0)'
    rows=simulate(path,C,model=model,supply=v,temp=t,cl=cl,en=en,ramp=ramp,code=TRIM[model],
                  load=load,clamp=clamp,cmd='tran .05u 240u 0 .1u',**kw)
    if rows[-1][0] < 239.99e-6: raise ValueError(path)
    def window(a,b): return [value(r[3]) for r in rows if a<=r[0]*1e6<=b]
    off=window(90,109)+window(198,209)
    steady=window(125,131)+window(140,144)+window(153,157)+window(166,171)+window(230,239)
    peak=window(110,172)+window(210,240)
    idle=max(map(abs,off))
    passed=check_range(min(steady),max(steady)) and idle<(.05 if CURRENT else .02)
    return dict(low=min(steady),high=max(steady),peak=max(peak),minimum=min(peak),off_abs=idle,
                bgr_peak=max(r[2] for r in rows),failures='' if passed else 'dynamic')


def transient(args):
    model,v,t,cl=args
    result=dynamic(f'tran/{model}_{v}_{t}_{cl}',*args)
    return [dict(model=model,vdd=v,temp=t,cl_pF=cl,**result)]


def mismatch(seed):
    path=f'mc/{seed}'
    deck=draw(C,seed,DEFS)
    code,step=calibrate(path,deck=deck)
    info=dc(path+'/temp',TT,3.3,code,deck=deck)
    passed=check_range(info['minimum'],info['maximum']) and (not CURRENT or step>0)
    return [dict(seed=seed,code=code,min_step_nA=step,**info,failures='' if passed else 'mismatch')]


def post(rc):
    path='post/'+rc
    def net(suffix):
        return (BUILD/'physical'/(rc+suffix)).read_text().replace('\\$','zz').replace('$','zz')
    deck=net('.reduced.spice')
    probe='i(vsink)' if CURRENT else 'v(out)'
    comparison=[simulate(path+'/'+kind,C,cmd='dc Vd 3 3.6 .3',deck=view,code=TRIM[TT],probe=probe)
                for kind,view in [('full',net('.spice')),('reduced',deck)]]
    if not all(len(r)==3 for r in comparison): raise ValueError(path)
    delta=max(abs(value(x[1]-y[1])) for x,y in zip(*comparison))
    result=dynamic(path+'/tran',TT,3.3,27,10,deck=deck)
    rows=[]
    for v in (3,3.3,3.6):
        info=dc(path+'/'+str(v),TT,v,TRIM[TT],deck=deck)
        passed=check_range(info['minimum'],info['maximum']) and delta<(.01 if CURRENT else .001)
        rows.append(dict(rc=rc,vdd=v,**info,delta=delta,step_low=result['low'],step_high=result['high'],
                         peak=result['peak'],failures=result['failures'] if passed else 'dc_or_reduction'))
    return rows


if __name__=='__main__':
    target,=sys.argv[1:]
    if target=='pvt': run('pvt',pvt,CODES)
    elif target=='mc':
        DEFS=local_models(LIB,C)
        run('mc',mismatch,range(1,129))
    else:
        with (REPORT/'pvt.csv').open() as f: TRIM={r['model']:int(r['code']) for r in csv.DictReader(f)}
        points=list(itertools.product(CORNERS,[3,3.6],[-40,27,125],[5] if CURRENT else [2,10]))
        if target=='ac': run('ac',loop,[(*point,load) for point in points for load in ([0] if CURRENT else [0,50])])
        elif target=='tran': run('tran',transient,points)
        elif target=='post': run('post',post,RC)
        else: raise ValueError(target)
