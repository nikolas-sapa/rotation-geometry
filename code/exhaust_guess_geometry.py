import itertools
import json
import multiprocessing as mp
import time
from pathlib import Path

from optimize_guess_geometry import eval_hits, secret_masks

N=16; H=6; ZETA=4; HG=0
SECRETS=secret_masks(N,H)
SETS=list(itertools.combinations(range(N),ZETA))

def one(g):
    return eval_hits(g,SECRETS,N,HG)

if __name__=='__main__':
    t=time.time()
    with mp.Pool() as pool:
        vals=pool.map(one,SETS,chunksize=10)
    rows=sorted(((h,list(g)) for h,g in zip(vals,SETS)),reverse=True)
    best=rows[0][0]; worst=rows[-1][0]
    out=dict(n=N,h=H,zeta=ZETA,hg=HG,total=len(SECRETS),sets=len(SETS),seconds=time.time()-t,
             best_hits=best,best_p=best/len(SECRETS),best_sets=[x for x in rows if x[0]==best][:20],
             worst_hits=worst,worst_p=worst/len(SECRETS),worst_sets=[x for x in rows if x[0]==worst][:20],
             distribution={str(k):sum(1 for v in vals if v==k) for k in sorted(set(vals))})
    Path('data/guess_geometry_exhaustive.json').write_text(json.dumps(out,indent=2))
    print('best',out['best_hits'],out['best_p'],'worst',out['worst_hits'],out['worst_p'],'seconds',out['seconds'])
