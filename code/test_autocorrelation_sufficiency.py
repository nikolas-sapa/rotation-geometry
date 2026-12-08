import json
import sys
from collections import defaultdict
from itertools import combinations
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from optimize_guess_geometry import eval_hits, secret_masks
from rotation_experiments import overlap_profile


def worker(task):
    positions,n,h,hg,secret_list=task
    return positions,eval_hits(list(positions),secret_list,n,hg)


def examine(n,zeta,h,hg,workers=8):
    secrets=secret_masks(n,h)
    sets=list(combinations(range(n),zeta))
    with Pool(workers) as pool:
        rows=pool.map(worker,[(p,n,h,hg,secrets) for p in sets],chunksize=16)
    groups=defaultdict(set)
    counts=defaultdict(int)
    for pos,hits in rows:
        mask=sum(1<<x for x in pos)
        prof=tuple(overlap_profile([mask],n))
        groups[prof].add(hits)
        counts[prof]+=1
    multiple={str(list(k)):sorted(v) for k,v in groups.items() if len(v)>1}
    return {'parameters':{'n':n,'zeta':zeta,'h':h,'hg':hg},
            'sets':len(sets),'profiles':len(groups),
            'profiles_with_multiple_hit_counts':len(multiple),
            'counterexamples':multiple,
            'max_outcomes_per_profile':max(len(v) for v in groups.values())}

if __name__=='__main__':
    cases=[(16,5,5,0),(16,5,5,1)]
    out=[]
    for c in cases:
        r=examine(*c)
        out.append(r)
        print(c,'profiles',r['profiles'],'multiple',r['profiles_with_multiple_hit_counts'],flush=True)
    Path('data/autocorrelation_sufficiency.json').write_text(json.dumps(out,indent=2))
    print('written data/autocorrelation_sufficiency.json')
