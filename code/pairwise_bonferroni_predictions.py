import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from design_weighted_autocorrelation import pair_weights, positions_objective, single_prob

src=json.load(open('data/weighted_autocorrelation_designs.json'))
out={}
for ck,c in src.items():
    n=c['parameters']['n'];h=c['parameters']['h'];zeta=c['parameters']['zeta']
    rows=[]
    for name,d in c['designs'].items():
        for hg in c['parameters']['hgs']:
            p=single_prob(n,zeta,h,hg)
            weights=pair_weights(n,zeta,h,hg)
            obj=positions_objective(d['positions'],n,weights)
            s2=p*p*n*(n-1)*obj/2
            upper=min(1,n*p)
            lower=n*p-s2
            ev=d['evaluation']['threshold_results'][str(hg)]['p_any']
            rows.append({'design':name,'hg':hg,'pair_objective':obj,'single_p':p,
              'first_order_np':n*p,'second_order_s2':s2,'bonferroni_lower':lower,
              'union_upper':upper,'mc_p_any':ev,'mc_minus_lower':ev-lower,
              'upper_minus_mc':upper-ev})
    out[ck]=rows
Path('data/pairwise_bonferroni_predictions.json').write_text(json.dumps(out,indent=2))
print('written data/pairwise_bonferroni_predictions.json')
for ck,rows in out.items():
 print(ck)
 for r in rows:
  if r['hg'] in (0,4,5): print(r['design'],r['hg'],'obj',round(r['pair_objective'],4),'lower',round(r['bonferroni_lower'],5),'mc',round(r['mc_p_any'],5),'upper',round(r['union_upper'],5))
