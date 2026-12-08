import json
import math
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from optimize_guess_geometry import eval_hits, secret_masks
from rotation_experiments import overlap_profile


def rotate_mask(mask, n, j):
    j %= n
    return ((mask << j) | (mask >> (n - j))) & ((1 << n) - 1)


def rotated_masks(positions, n):
    base=sum(1<<x for x in positions)
    return [rotate_mask(base,n,j) for j in range(n)]


def inclusion_hits(positions, n, h, max_order=None):
    rots=rotated_masks(positions,n)
    if max_order is None:
        max_order=n
    total=0
    by_order=[]
    for t in range(1,max_order+1):
        acc=0
        union_size_hist={}
        for subset in combinations(range(n),t):
            u=0
            for j in subset:
                u |= rots[j]
            us=u.bit_count()
            union_size_hist[us]=union_size_hist.get(us,0)+1
            acc += math.comb(n-us,h) if n-us >= h else 0
        signed = acc if t%2==1 else -acc
        total += signed
        by_order.append({'order':t,'unsigned':acc,'signed':signed,'running_total':total,'union_size_hist':union_size_hist})
    return total, by_order


def trunc_scores(positions,n,h,order):
    return inclusion_hits(positions,n,h,max_order=order)[0]

n=16; h=6; zeta=4; hg=0
secrets=secret_masks(n,h)
examples={'best':[0,2,5,12],'worst':[0,4,8,12],'contiguous':[0,1,2,3]}
validation={}
for name,pos in examples.items():
    exact=eval_hits(pos,secrets,n,hg)
    inc,orders=inclusion_hits(pos,n,h)
    validation[name]={
      'positions':pos,'secret_enumeration_hits':exact,'inclusion_exclusion_hits':inc,
      'match':exact==inc,
      'running_totals':[x['running_total'] for x in orders],
      'order_terms':[x['signed'] for x in orders]
    }

rows=[]
for pos in combinations(range(n),zeta):
    pos=list(pos)
    exact=eval_hits(pos,secrets,n,hg)
    t2=trunc_scores(pos,n,h,2)
    t3=trunc_scores(pos,n,h,3)
    mask=sum(1<<x for x in pos)
    prof=overlap_profile([mask],n)
    rows.append({'positions':pos,'exact':exact,'trunc2':t2,'trunc3':t3,
                 'err2':t2-exact,'err3':t3-exact,
                 'sidelobe_energy':sum(x*x for x in prof[1:]),'max_sidelobe':max(prof[1:])})

def corr(xs,ys):
    mx=sum(xs)/len(xs);my=sum(ys)/len(ys)
    vx=sum((x-mx)**2 for x in xs);vy=sum((y-my)**2 for y in ys)
    return sum((x-mx)*(y-my) for x,y in zip(xs,ys))/math.sqrt(vx*vy)

stats={
 'validation':validation,
 'trunc2':{
   'mean_abs_error':sum(abs(r['err2']) for r in rows)/len(rows),
   'max_abs_error':max(abs(r['err2']) for r in rows),
   'correlation_with_exact':corr([r['exact'] for r in rows],[r['trunc2'] for r in rows]),
   'exactly_correct':sum(r['err2']==0 for r in rows)
 },
 'trunc3':{
   'mean_abs_error':sum(abs(r['err3']) for r in rows)/len(rows),
   'max_abs_error':max(abs(r['err3']) for r in rows),
   'correlation_with_exact':corr([r['exact'] for r in rows],[r['trunc3'] for r in rows]),
   'exactly_correct':sum(r['err3']==0 for r in rows)
 },
 'num_sets':len(rows),
 'notes':'exact and truncated values are hit counts out of C(16,6)=8008 for hg=0'
}
out={'parameters':{'n':n,'h':h,'zeta':zeta,'hg':hg},'stats':stats,'rows':rows}
Path('data/inclusion_exclusion_geometry.json').write_text(json.dumps(out,indent=2))
print('validation', {k:v['match'] for k,v in validation.items()})
print('trunc2',stats['trunc2'])
print('trunc3',stats['trunc3'])
