import json
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from optimize_guess_geometry import eval_hits, secret_masks
from rotation_experiments import overlap_profile

n=16; h=6; zeta=4; hg=0
secrets=secret_masks(n,h)
groups=defaultdict(lambda: defaultdict(int))
examples={}
for positions in combinations(range(n),zeta):
    hits=eval_hits(list(positions),secrets,n,hg)
    mask=sum(1<<x for x in positions)
    prof=tuple(overlap_profile([mask],n))
    groups[prof][hits]+=1
    examples.setdefault(prof,(hits,list(positions)))

summary=[]
for prof,dist in groups.items():
    energy=sum(x*x for x in prof[1:])
    maxside=max(prof[1:])
    outcomes=len(dist)
    mean=sum(h*c for h,c in dist.items())/sum(dist.values())
    best=max(dist)
    worst=min(dist)
    summary.append((energy,maxside,outcomes,mean,best,worst,len(dist),prof,dict(sorted(dist.items())),examples[prof]))

summary.sort()
out={
 'parameters': {'n':n,'h':h,'zeta':zeta,'hg':hg},
 'num_profiles':len(summary),
 'profiles_with_multiple_outcomes':sum(1 for x in summary if x[2]>1),
 'rows':[
   {'profile':list(prof),'sidelobe_energy':energy,'max_sidelobe':maxside,'outcomes':outcomes,
    'mean_hits':mean,'best_hits':best,'worst_hits':worst,'hit_distribution':dist,'example':ex}
   for energy,maxside,outcomes,mean,best,worst,_,prof,dist,ex in summary
 ]
}
Path('data/exhaustive_autocorrelation_analysis.json').write_text(json.dumps(out,indent=2))
print('profiles',len(summary),'multiple',out['profiles_with_multiple_outcomes'])
print('lowest-energy rows')
for row in out['rows'][:8]:
 print(row['sidelobe_energy'],row['max_sidelobe'],row['outcomes'],row['mean_hits'],row['hit_distribution'],row['example'][1])
print('highest mean')
for row in sorted(out['rows'],key=lambda r:r['mean_hits'],reverse=True)[:5]:
 print(row['sidelobe_energy'],row['max_sidelobe'],row['mean_hits'],row['profile'],row['example'][1])
