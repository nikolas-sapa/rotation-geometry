import json
import time
from pathlib import Path

import numpy as np

import sys
sys.path.insert(0, str(Path(__file__).parent))
from rotation_experiments import mc_guess, overlap_profile, random_guess_masks, rotl_mask


def autocorr(g, n):
    return np.array([(g & rotl_mask(g, d, n)).bit_count() for d in range(n)], dtype=np.int64)


def cost_from_profile(p):
    # Mean sidelobe is fixed by n and zeta; minimize energy/variance and penalize large peaks.
    q = p[1:].astype(float)
    return float(np.sum(q * q) + 1000 * max(0, q.max() - np.mean(q)))


def optimize(n, zeta, iterations=30000, seed=9):
    rng=np.random.default_rng(seed)
    pos=set(rng.choice(n,size=zeta,replace=False).tolist())
    def mask(pp): return sum(1<<x for x in pp)
    p=autocorr(mask(pos),n); c=cost_from_profile(p)
    best=(c,sorted(pos),p.copy())
    t0=time.time()
    for it in range(iterations):
        rem=int(rng.choice(tuple(pos)))
        outside=[x for x in range(n) if x not in pos]
        add=int(rng.choice(outside))
        cand=set(pos); cand.remove(rem); cand.add(add)
        cp=autocorr(mask(cand),n); cc=cost_from_profile(cp)
        if cc <= c or rng.random() < 0.0005:
            pos,c,p=cand,cc,cp
            if cc < best[0]:
                best=(cc,sorted(pos),p.copy())
    return dict(n=n,zeta=zeta,positions=best[1],cost=best[0],profile=best[2].tolist(),seconds=time.time()-t0)


def evaluate_case(n,k,h,zeta,hgs,trials):
    out={}
    rng=np.random.default_rng(77)
    designs={}
    designs['random']=random_guess_masks(rng,n,k,zeta)
    # Optimize one ring row, then copy balanced pieces across module rows for k>1.
    opt=optimize(n, min(zeta, n//2), iterations=12000 if n<=256 else 25000)
    if k==1 or zeta<=n:
        masks=[]
        remaining=zeta
        for row in range(k):
            take=min(len(opt['positions']),remaining)
            if take<=0: break
            # Use disjoint cyclic shifts of the optimized row design for additional rows.
            masks.append(sum(1<<((x+row*17)%n) for x in opt['positions'][:take]))
            remaining-=take
        designs['low-autocorrelation']=masks
    else:
        designs['low-autocorrelation']=random_guess_masks(rng,n,k,zeta)
    for name,gm in designs.items():
        r=mc_guess(n,k,h,zeta,hgs[0],trials,gm,seed=51,hg_list=hgs)
        r['overlap_profile']=overlap_profile(gm,n)
        out[name]=r
    out['design']=opt
    return out

if __name__=='__main__':
    allout={}
    for args in [(256,1,16,64,[0],20000),(1024,1,64,256,[4,5],5000)]:
        key='x'.join(map(str,args[:4]))
        allout[key]=evaluate_case(*args)
        print('done',key,flush=True)
    Path('data/low_autocorrelation_designs.json').write_text(json.dumps(allout,indent=2))
    print('written data/low_autocorrelation_designs.json')
