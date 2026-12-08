import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from rotation_experiments import contiguous_masks, exact_guess, mc_guess, overlap_profile, random_guess_masks

out=[]
# Exact small contiguous-versus-random comparison.
rng=np.random.default_rng(31)
for n,h,zeta,hg in [(16,6,4,0),(20,7,5,0),(24,8,8,0)]:
    for kind in ['contiguous','random']:
        gm=contiguous_masks(n,1,zeta) if kind=='contiguous' else random_guess_masks(rng,n,1,zeta)
        r=exact_guess(n,1,h,zeta,hg,gm)
        r['geometry']=kind
        r['overlap_profile']=overlap_profile(gm,n)
        out.append(r)
        print('exact',n,kind,r['p_any'],flush=True)
# Attack-scale comparisons.
for n,k,h,zeta,hgs,trials in [
    (1024,1,64,256,[4,5,6],5000),
    (1024,2,64,256,[0,1,2],5000),
    (256,1,16,64,[0,1],20000),
]:
    for kind in ['contiguous','random']:
        gm=contiguous_masks(n,k,zeta) if kind=='contiguous' else random_guess_masks(rng,n,k,zeta)
        r=mc_guess(n,k,h,zeta,hgs[0],trials,gm,seed=41,hg_list=hgs)
        r['geometry']=kind
        r['overlap_profile']=overlap_profile(gm,n)
        out.append(r)
        print('mc',n,k,kind,r['p_any'],flush=True)
Path('data/guess_geometry_comparison.json').write_text(json.dumps(out,indent=2))
print('written data/guess_geometry_comparison.json')
