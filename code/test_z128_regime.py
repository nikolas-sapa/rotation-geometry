import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from design_weighted_autocorrelation import (fast_mc_hit_counts, optimize_weighted, pair_weights,
    positions_objective, single_prob)

n=1024;h=64;zeta=128;hgs=[0,1];trials=200000
out={'parameters':{'n':n,'h':h,'zeta':zeta,'hgs':hgs,'trials':trials},'designs':{}}
rng=np.random.default_rng(77)
random_positions=sorted(int(x) for x in rng.choice(n,size=zeta,replace=False))
mins_random,_=fast_mc_hit_counts(n,1,h,trials,[random_positions],seed=1234)
out['designs']['random']={'positions':random_positions,'minsummary':{}}
contig=list(range(zeta))
mins_contig,_=fast_mc_hit_counts(n,1,h,trials,[contig],seed=1234)
out['designs']['contiguous']={'positions':contig,'minsummary':{}}
for hg in hgs:
    weights=pair_weights(n,zeta,h,hg)
    opt=optimize_weighted(n,zeta,weights,iterations=25000,restarts=3)
    mins_opt,_=fast_mc_hit_counts(n,1,h,trials,[opt['positions']],seed=1234)
    out['designs'][f'weighted-hg{hg}']={k:v for k,v in opt.items()}
    out['designs'][f'weighted-hg{hg}']['_mins_array']=mins_opt

def summary(arr,hg):
    p=float(np.mean(arr<=hg));ps=single_prob(n,zeta,h,hg);pin=1-(1-p)**n
    return {'p_any':p,'se':math.sqrt(p*(1-p)/len(arr)),'p_indep':pin,'upper':min(1,n*ps),
            'bit_correction':math.log2(pin/p) if p else None}

for name,d in out['designs'].items():
    arr=d.pop('_mins_array',None)
    if arr is None:
        arr=mins_random if name=='random' else mins_contig
    d['evaluation']={str(hg):summary(arr,hg) for hg in hgs}
    d['objectives']={str(hg):positions_objective(d['positions'],n,pair_weights(n,zeta,h,hg)) for hg in hgs}

comparisons=[]
for name,d in out['designs'].items():
    if not name.startswith('weighted'):continue
    arr,_=fast_mc_hit_counts(n,1,h,trials,[d['positions']],seed=1234)
    comp={'design':name,'thresholds':{}}
    for hg in hgs:
        a=arr<=hg;b=mins_random<=hg
        both=int(np.sum(a&b));onlya=int(np.sum(a&~b));onlyb=int(np.sum(b&~a))
        pa=(both+onlya)/trials;pb=(both+onlyb)/trials;disc=onlya+onlyb
        comp['thresholds'][str(hg)]={'optimized_p':pa,'random_p':pb,'difference':pa-pb,
          'only_optimized':onlya,'only_random':onlyb,'mcnemar_z':(onlya-onlyb)/math.sqrt(disc) if disc else 0,
          'log2_ratio':math.log2(pa/pb) if pa and pb else None}
    comparisons.append(comp)
out['paired_comparisons']=comparisons
Path('data/z128_regime.json').write_text(json.dumps(out,indent=2))
print(json.dumps(comparisons,indent=2))
print('written data/z128_regime.json')
