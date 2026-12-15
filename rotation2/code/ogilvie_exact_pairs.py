import sys, json, math, time
sys.path.insert(0,'rotation2/code')
import numpy as np
from rotation2_cost_model import pair_hit_prob
from hj_replica import prob_drop

# Ogilvie ring_no_mitm exact row: n=8192 zeta=6744 h=31 hg=4 (validated in Docker)
N,Z,H,HG=8192,6744,31,4

def shell_p(n,z,h,hg):
    return sum(prob_drop(n,h,z,f) for f in range(hg+1))

def autocorr(pos,n):
    x=np.zeros(n); x[pos]=1.0
    f=np.fft.rfft(x)
    return np.rint(np.fft.irfft(f*np.conj(f),n)).astype(int)

def analyze(pos,n,z,h,hg,label):
    p=shell_p(n,z,h,hg)
    u_indep=-math.expm1(n*math.log1p(-p))
    ac=autocorr(pos,n)
    # S2 over unordered rotation pairs (i<j), shift d=j-i in 1..n-1, count n-d pairs per shift
    t0=time.time()
    qcache={}
    S2=0.0
    npairs=0
    for d in range(1,n):
        c=int(ac[d])
        if c not in qcache:
            qcache[c]=pair_hit_prob(n,z,h,hg,c)
        mult=n-d
        S2+=mult*qcache[c]
        npairs+=mult
    # unordered pairs total C(n,2); independence S2 uses p^2 per pair
    S2_indep=npairs*p*p
    S1=n*p
    # second-order union estimates (lower bound); independence consistent expansion
    u_geom_2nd=S1-S2
    u_indep_2nd=S1-S2_indep
    u_indep_exact=-math.expm1(n*math.log1p(-p))
    return {
      'label':label,'p_shell':p,'S1_np':S1,
      'S2_geom':S2,'S2_indep':S2_indep,'npairs':npairs,
      'ratio_S2_geom_over_indep':S2/S2_indep,
      'u_indep_exact':u_indep_exact,
      'u_geom_2nd_lower':u_geom_2nd,
      'u_indep_2nd':u_indep_2nd,
      'union_ratio_2ndorder':u_geom_2nd/u_indep_exact,
      'cost_shift_bits_2ndorder':math.log2(u_indep_exact/u_geom_2nd) if u_geom_2nd>0 else math.inf,
      'mean_overlap':float(np.mean(ac[1:])),
      'max_overlap':int(max(ac[1:])),
      'seconds':time.time()-t0,
    }

rng=np.random.default_rng(7)
out={'row':'ogilvie-ship-logn13-logq55-h31-ring_no_mitm','params':{'n':N,'zeta':Z,'h':H,'hg':HG},'designs':{}}
for label in ['random-0','random-1','random-2','contiguous']:
    if label=='contiguous':
        pos=np.arange(Z)
    else:
        pos=np.sort(rng.choice(N,size=Z,replace=False))
    r=analyze(pos,N,Z,H,HG,label)
    out['designs'][label]=r
    print(label,'ratio2nd',round(r['union_ratio_2ndorder'],4),'shift_bits',round(r['cost_shift_bits_2ndorder'],4),'S2ratio',round(r['ratio_S2_geom_over_indep'],4),'u2nd',r['u_geom_2nd_lower'],'uindep',r['u_indep_exact'],flush=True)
json.dump(out,open('rotation2/data/ogilvie_exact_pairs.json','w'),indent=2)
print('DONE')
