import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from optimize_guess_geometry import eval_hits, secret_masks
from rotation_experiments import mult_matrix_negacyclic
import numpy as np

failures=[]

def check(name, cond, detail=''):
    if not cond:
        failures.append((name,detail))
    print(('ok' if cond else 'FAIL'), name, detail)

root=Path(__file__).resolve().parents[1]
check('dossier-exists',(root/'RESEARCH_DOSSIER.md').exists())
check('dossier-length',len((root/'RESEARCH_DOSSIER.md').read_text().split())>4000)

# Exact geometry invariant: re-evaluate best and worst published sets.
secrets=secret_masks(16,6)
bh=eval_hits([9,11,14,15],secrets,16,0)
wh=eval_hits([0,4,8,12],secrets,16,0)
check('exact-best-hits',bh==7728,str(bh))
check('exact-worst-hits',wh==3528,str(wh))

# Stored geometry comparison values.
comp=json.load(open(root/'data/guess_geometry_comparison.json'))
def getmc(n,k,geom):
    for r in comp:
        if r.get('mode')=='monte-carlo' and r['n']==n and r['k']==k and r['geometry']==geom:
            return r
r=getmc(1024,1,'contiguous')
check('contiguous-1024-hg4',abs(r['threshold_results']['4']['p_any']-0.0032)<1e-12,str(r['threshold_results']['4']['p_any']))
r=getmc(1024,1,'random')
check('random-1024-hg4',abs(r['threshold_results']['4']['p_any']-0.0664)<1e-12,str(r['threshold_results']['4']['p_any']))

# Decode outputs and covariance-profile consistency.
dec=json.load(open(root/'data/decode_conditional_v2.json'))
check('decode-config-count',len(dec)==15,str(len(dec)))
for row in dec:
    if row['distribution']=='gaussian-sphere' and row['reduction']=='LLL':
        bf=row['beta']/(2*row['n'])
        diffs=[abs((g-bf)/(1-bf)-o) for o,g in zip(row['mean_empcorr'],row['mean_geomcorr'])]
        check(f"covariance-profile-n{row['n']}",sum(diffs)/len(diffs)<0.01,str(round(sum(diffs)/len(diffs),5)))
        q5=row['mean_thresholds'][1]['bit_correction']
        check(f"decode-independence-n{row['n']}",abs(q5)<0.03,str(round(q5,5)))

# Primal q-ary row-lattice relation used in decode tests.
n=8;q=3329
rng=np.random.default_rng(1); a=rng.integers(0,q,size=n); s=rng.integers(-2,3,size=n); z=rng.integers(-2,3,size=n)
A=mult_matrix_negacyclic(a,n,q)
B=np.zeros((2*n,2*n),dtype=np.int64);B[:n,:n]=q*np.eye(n,dtype=np.int64);B[n:,:n]=A.T;B[n:,n:]=np.eye(n,dtype=np.int64)
comb=z@B[:n]+s@B[n:]
check('primal-lattice-relation',np.array_equal(np.mod(comb[:n],q),np.mod((A@s+q*z),q)) and np.array_equal(comb[n:],s))

# Inclusion-exclusion validation and autocorrelation counterexamples.
inc=json.load(open(root/'data/inclusion_exclusion_geometry.json'))
check('inclusion-exclusion-validation',all(v['match'] for v in inc['stats']['validation'].values()))
cex=json.load(open(root/'data/autocorrelation_counterexamples.json'))
check('autocorrelation-counterexamples-present',len(cex)>=4,str(len(cex)))
if cex:
    first=cex[0]
    vals=[]
    for hitcount,examples in first['examples'].items():
        hv=eval_hits(examples[0],secret_masks(16,5),16,0)
        vals.append(hv==int(hitcount))
    check('autocorrelation-counterexample-recomputed',all(vals),str(vals))

# Paired weighted-geometry outcomes.
pair=json.load(open(root/'data/paired_weighted_evaluation.json'))
zrow=pair['n1024-hg4-5']['comparisons'][1]['thresholds']['5']
check('paired-weighted-hg5-significant',zrow['mcnemar_z']>2.5 and zrow['optimized_p']>zrow['random_p'],str((zrow['mcnemar_z'],zrow['optimized_p'],zrow['random_p'])))
check('paired-weighted-hg5-small-gain',zrow['log2_ratio']<0.03,str(zrow['log2_ratio']))
z128=json.load(open(root/'data/z128_regime.json'))
z128row=z128['paired_comparisons'][1]['thresholds']['1']
check('z128-contiguous-catastrophic',z128['designs']['contiguous']['evaluation']['1']['p_any']<0.1,str(z128['designs']['contiguous']['evaluation']['1']['p_any']))
check('z128-weighted-small-gain',z128row['optimized_p']>z128row['random_p'] and z128row['log2_ratio']<0.02,str((z128row['optimized_p'],z128row['random_p'],z128row['log2_ratio'])))


# Production-row implementation audit.
prod=json.load(open(root/'data/production_row_audit.json'))
check('production-row-count',len(prod['rows'])==4,str(len(prod['rows'])))
for row in prod['rows']:
    random_eval=row['designs']['fixed-random']
    contiguous_eval=row['designs']['contiguous-per-block']
    check(f"production-random-close-{row['row']}",abs(random_eval['bit_correction_vs_independence'])<0.06,str(random_eval['bit_correction_vs_independence']))
    check(f"production-contiguous-bad-{row['row']}",contiguous_eval['bit_correction_vs_independence']>2.4,str(contiguous_eval['bit_correction_vs_independence']))

# Sparse bit-count cross-correlation evaluator agrees with brute-force rotations.
from design_weighted_autocorrelation import pair_count, single_prob
from rotation_experiments import rotl_mask
rng2=np.random.default_rng(4)
ok=True
for nn,zz,hh in [(64,16,8),(128,32,10)]:
    g=sorted(int(x) for x in rng2.choice(nn,zz,replace=False))
    gm=sum(1<<x for x in g)
    for _ in range(40):
        hp=np.array(sorted(int(x) for x in rng2.choice(nn,size=hh,replace=False)))
        diffs=(hp[:,None]-np.asarray(g)[None,:])%nn
        counts=np.bincount(diffs.ravel(),minlength=nn)
        sm=sum(1<<int(x) for x in hp)
        brute=min((rotl_mask(gm,j,nn)&sm).bit_count() for j in range(nn))
        ok = ok and int(counts.min())==brute
check('fast-hit-counter-matches-bruteforce',ok)

# Pair-law sanity: probabilities finite, nonnegative and single-hit consistent.
p0=single_prob(1024,256,64,5)
pc=pair_count(1024,256,64,5,64)/math.comb(1024,64)
check('pair-law-sanity',0<p0<1 and 0<pc<p0,str((p0,pc)))

if failures:
    print('FAILURES',failures)
    raise SystemExit(1)
print('all verification checks passed')
