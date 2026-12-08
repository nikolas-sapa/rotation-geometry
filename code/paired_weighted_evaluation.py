import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from design_weighted_autocorrelation import fast_mc_hit_counts, single_prob

src=json.load(open('data/weighted_autocorrelation_designs.json'))
out={}
for casekey,case in src.items():
    n=case['parameters']['n'];h=case['parameters']['h'];zeta=case['parameters']['zeta'];hgs=case['parameters']['hgs']
    trials=200000 if n==1024 else 100000
    mins={}
    for name,design in case['designs'].items():
        arr,sec=fast_mc_hit_counts(n,1,h,trials,[design['positions']],seed=1234)
        mins[name]=arr
    rows=[]
    names=list(mins)
    base=names[0]
    for name in names[1:]:
        row={'comparison':f'{name}-vs-{base}','thresholds':{}}
        for hg in hgs:
            a=mins[name]<=hg;b=mins[base]<=hg
            both=int(np.sum(a&b)) if False else None
            # computed below without numpy dependency confusion
            row['thresholds'][str(hg)]={}
        rows.append(row)
    import numpy as np
    comparisons=[]
    for name in names[1:]:
        comp={'design':name,'baseline':base,'thresholds':{}}
        for hg in hgs:
            a=mins[name]<=hg;b=mins[base]<=hg
            both=int(np.sum(a&b)); onlya=int(np.sum(a&~b)); onlyb=int(np.sum(b&~a)); neither=trials-both-onlya-onlyb
            pa=(both+onlya)/trials;pb=(both+onlyb)/trials
            disc=onlya+onlyb
            z=(onlya-onlyb)/math.sqrt(disc) if disc else 0
            comp['thresholds'][str(hg)]={
              'optimized_p':pa,'random_p':pb,'both':both,'only_optimized':onlya,'only_random':onlyb,'neither':neither,
              'difference':pa-pb,'difference_se_independent':math.sqrt(pa*(1-pa)/trials+pb*(1-pb)/trials),
              'mcnemar_z':z,'log2_ratio':math.log2(pa/pb) if pa and pb else None,
              'discordant_pairs':disc
            }
        comparisons.append(comp)
    # absolute summary for baseline
    pmeta={}
    for hg in hgs:
        p=single_prob(n,zeta,h,hg)
        pmeta[str(hg)]={'p_single':p,'p_indep':1-(1-p)**n,'union_upper_bound':min(1,n*p)}
    out[casekey]={'trials':trials,'paired_seed':1234,'baseline':base,'probability_model':pmeta,'comparisons':comparisons}
    print(casekey,comparisons,flush=True)
Path('data/paired_weighted_evaluation.json').write_text(json.dumps(out,indent=2))
print('written data/paired_weighted_evaluation.json')
