import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from design_weighted_autocorrelation import fast_mc_hit_counts, pair_weights, positions_objective, single_prob


def summarize(arr,n,zeta,h,hgs):
    out={}
    for hg in hgs:
        p=(arr<=hg).mean()
        ps=single_prob(n,zeta,h,hg)
        pin=1-(1-ps)**n
        out[str(hg)]={'p_any':float(p),'se':float(math.sqrt(p*(1-p)/len(arr))),
                      'p_indep':pin,'bit_correction':float(math.log2(pin/p)) if p else None,
                      'union_upper_bound':min(1,n*ps)}
    return out


def run_case(n,h,zeta,hgs,trials,num_random,optimized_positions=None):
    rng=np.random.default_rng(991)
    designs=[]
    designs.append(('contiguous',list(range(zeta))))
    if optimized_positions:
        designs.append(('optimized',optimized_positions))
    for i in range(num_random):
        designs.append((f'random-{i}',sorted(int(x) for x in rng.choice(n,size=zeta,replace=False))))
    weights={str(hg):pair_weights(n,zeta,h,hg) for hg in hgs}
    rows=[]
    matrix=[]
    for name,pos in designs:
        arr,sec=fast_mc_hit_counts(n,1,h,trials,[pos],seed=1234)
        matrix.append(arr)
        row={'name':name,'positions':pos,'evaluation':summarize(arr,n,zeta,h,hgs),'seconds':sec}
        row['objectives']={hgkey:positions_objective(pos,n,w) for hgkey,w in weights.items()}
        rows.append(row)
    random_rows=[r for r in rows if r['name'].startswith('random-')]
    dispersion={}
    for hg in hgs:
        vals=[r['evaluation'][str(hg)]['p_any'] for r in random_rows]
        objs=[r['objectives'][str(hg)] for r in random_rows]
        dispersion[str(hg)]={'random_mean':float(np.mean(vals)),'random_sd':float(np.std(vals,ddof=1)),
                             'random_min':min(vals),'random_max':max(vals),
                             'objective_mean':float(np.mean(objs)),'objective_sd':float(np.std(objs,ddof=1)),
                             'objective_min':min(objs),'objective_max':max(objs)}
    return {'parameters':{'n':n,'h':h,'zeta':zeta,'hgs':hgs,'trials':trials,'num_random':num_random},
            'rows':rows,'dispersion':dispersion}

weighted=json.load(open('data/weighted_autocorrelation_designs.json'))
out={}
opt256=weighted['n256-hg0']['designs']['weighted-hg0']['positions']
out['n256']=run_case(256,16,64,[0],100000,24,opt256)
opt1024=weighted['n1024-hg4-5']['designs']['weighted-hg5']['positions']
out['n1024']=run_case(1024,64,256,[4,5],50000,16,opt1024)
Path('data/geometry_dispersion.json').write_text(json.dumps(out,indent=2))
print('written data/geometry_dispersion.json')
for ck,r in out.items():
 print(ck,r['dispersion'],flush=True)
