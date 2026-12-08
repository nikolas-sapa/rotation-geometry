import json
import math
import time
from pathlib import Path

import numpy as np


def pair_count(N,z,h,hg,c):
    total=0
    zc=z-c
    outside=N-2*z+c
    for u in range(min(c,hg)+1):
        for a in range(min(zc,hg-u)+1):
            for b in range(min(zc,hg-u)+1):
                d=h-u-a-b
                if 0<=d<=outside:
                    total += math.comb(c,u)*math.comb(zc,a)*math.comb(zc,b)*math.comb(outside,d)
    return total


def single_prob(N,z,h,hg):
    return sum(math.comb(z,x)*math.comb(N-z,h-x) for x in range(hg+1))/math.comb(N,h)


def pair_weights(N,z,h,hg):
    p=single_prob(N,z,h,hg)
    den=math.comb(N,h)
    return np.array([pair_count(N,z,h,hg,c)/(den*p*p) for c in range(z+1)],dtype=np.float64)


def binary_array(pos,n):
    x=np.zeros(n,dtype=np.float64)
    x[np.asarray(pos,dtype=np.int64)]=1.0
    return x


def fft_autocorr(x):
    f=np.fft.rfft(x)
    return np.rint(np.fft.irfft(f*np.conj(f),len(x))).astype(np.int32)


def weighted_objective(c,weights):
    return float(np.mean(weights[c[1:]]))


def positions_objective(pos,n,weights):
    return weighted_objective(fft_autocorr(binary_array(pos,n)),weights)


def optimize_weighted(n,z,weights,iterations=60000,seed=9,restarts=4):
    rng=np.random.default_rng(seed)
    best_global=None
    t0=time.time()
    for restart in range(restarts):
        pos=set(rng.choice(n,size=z,replace=False).tolist())
        x=binary_array(sorted(pos),n)
        c=fft_autocorr(x)
        cur=weighted_objective(c,weights)
        best=(cur,sorted(pos),c.copy())
        temp0=max(cur*0.002,1e-5)
        for it in range(iterations):
            frac=it/max(iterations-1,1)
            temp=temp0*(0.0005**frac)
            rem=int(rng.choice(tuple(pos)))
            add=int(rng.integers(0,n))
            if add in pos:
                continue
            pos.remove(rem);pos.add(add)
            x[rem]=0.0;x[add]=1.0
            cc=fft_autocorr(x)
            val=weighted_objective(cc,weights)
            delta=val-cur
            if delta<=0 or rng.random()<math.exp(-delta/max(temp,1e-12)):
                cur=val;c=cc
                if val<best[0]:
                    best=(val,sorted(pos),cc.copy())
            else:
                pos.remove(add);pos.add(rem)
                x[add]=0.0;x[rem]=1.0
        if best_global is None or best[0]<best_global[0]:
            best_global=best
        print('restart',restart,'objective',best[0],flush=True)
    return {'positions':best_global[1],'objective':best_global[0],
            'profile':best_global[2].astype(int).tolist(),'seconds':time.time()-t0}


def fast_mc_hit_counts(n,k,h,trials,row_positions,seed=41):
    rng=np.random.default_rng(seed)
    mins=[]
    t0=time.time()
    N=n*k
    rows=[np.asarray(x,dtype=np.int64) for x in row_positions]
    for _ in range(trials):
        hp=rng.choice(N,size=h,replace=False)
        counts=np.zeros(n,dtype=np.int64)
        for row in range(k):
            inrow=hp[(hp//n)==row]%n
            if len(inrow):
                d=(inrow[:,None]-rows[row][None,:])%n
                counts += np.bincount(d.ravel(),minlength=n).astype(np.int64)
        mins.append(int(counts.min()))
    return np.asarray(mins,dtype=np.int64),time.time()-t0


def evaluate_positions(n,k,h,zeta,hgs,trials,positions,seed=41):
    if k!=1:
        raise NotImplementedError('weighted optimizer currently evaluates k=1 exactly')
    mins,seconds=fast_mc_hit_counts(n,k,h,trials,[positions],seed)
    N=n*k
    out={'trials':trials,'seconds':seconds,'mean_min_count':float(mins.mean()),'threshold_results':{}}
    for hg in hgs:
        hits=int(np.sum(mins<=hg))
        pany=hits/trials
        p=single_prob(N,zeta,h,hg)
        pindep=1-(1-p)**n
        out['threshold_results'][str(hg)]={
          'hits':hits,'p_any':pany,'se':math.sqrt(pany*(1-pany)/trials),
          'p_single':p,'p_indep':pindep,'union_upper_bound':min(1,n*p),
          'bit_correction':math.log2(pindep/pany) if pany else None,
          'upper_headroom_bits':math.log2(min(1,n*p)/pany) if pany else None
        }
    return out


def run_case(n,h,zeta,hgs,trials,iterations):
    N=n
    case={'parameters':{'n':n,'k':1,'h':h,'zeta':zeta,'hgs':hgs,'trials':trials},'designs':{}}
    rng=np.random.default_rng(77)
    random_positions=sorted(rng.choice(n,size=zeta,replace=False).tolist())
    case['designs']['random']={'positions':random_positions,
      'objective':positions_objective(random_positions,n,pair_weights(n,zeta,h,hgs[0])),
      'evaluation':evaluate_positions(n,1,h,zeta,hgs,trials,random_positions)}
    for hg in hgs:
        weights=pair_weights(n,zeta,h,hg)
        opt=optimize_weighted(n,zeta,weights,iterations=iterations)
        opt['evaluation']=evaluate_positions(n,1,h,zeta,hgs,trials,opt['positions'],seed=43)
        opt['weight_overlap_ratios']=[None if x==0 else round(float(x),8) for x in weights[:min(len(weights),90)]]
        case['designs'][f'weighted-hg{hg}']=opt
        print('case',n,zeta,h,hg,'optimized',opt['objective'],flush=True)
    return case

if __name__=='__main__':
    out={}
    out['n256-hg0']=run_case(256,16,64,[0],30000,20000)
    out['n1024-hg4-5']=run_case(1024,64,256,[4,5],30000,30000)
    Path('data/weighted_autocorrelation_designs.json').write_text(json.dumps(out,indent=2))
    print('written data/weighted_autocorrelation_designs.json')
