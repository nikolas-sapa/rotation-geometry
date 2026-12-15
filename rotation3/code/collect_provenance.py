import json, os, subprocess
from pathlib import Path

root = Path('/Users/nikolassapalidis/scratch/rotation-iii-worktree/rotation3/upstream')
roles = {
    'enhanced_hybrid_attack': 'rotation-exploiting GPU hybrid attack implementation (Hou-Jiang lineage)',
    'enhanced_lattice-estimator': 'Hou-Jiang enhanced lattice-estimator fork',
    'mlwe-hybrids': 'Ogilvie RotPrimalHybrid estimator and probability simulations',
    'CodedDualAttack': 'dual hybrid attack estimation/optimization code (mlwe-hybrids submodule lineage)',
    'GPUPrimalHybrid': 'Pulles et al. GPU Guess+Verify attack implementation, upstream base of enhanced attack',
    'plvie-LWE_attack': 'public fork/variant of GPU primal hybrid attack',
    'eprint-2025-1002': 'EUROCRYPT 2026 artifact repository pinning GPUPrimalHybrid',
    'hybrid_attacks': 'Curtis conservative hybrid-decoding/hybrid-dual estimators',
    'LatRedHybrid': 'Wunderer/Player hybrid attack cost-estimation lineage',
    'SparseLWE-estimator': 'Son-Cheon sparse LWE estimator',
    'PrimalMeetLWE': 'Primal Meet-LWE estimator and proof-of-concept experiments',
    'ludopulles-lattice-estimator-primal-meet-mlwe': 'lattice-estimator branch: primal meet hybrid over MLWE rotations',
    'ludopulles-lattice-estimator-primal-meet': 'lattice-estimator branch: primal meet hybrid',
    'ludopulles-lattice-estimator-primal-meet-hkls': 'lattice-estimator branch: primal meet hybrid HKLS lineage',
    'rlwe-params': 'RLWE/FHE parameter-selection tables and estimator orchestration',
    'openfhe-lattice-estimator': 'OpenFHE parameter-generation tool built on lattice-estimator',
    'openfhe-development': 'OpenFHE library parameter tables/constants',
    'HElib': 'HElib library security estimation artifacts',
    'lattigo': 'Lattigo library parameter/security guidance artifacts',
    'SEAL': 'Microsoft SEAL library parameter/security artifacts',
    'lattice-estimator': 'community lattice-estimator upstream',
    'g6k_hybrid': 'G6K hybrid attack artifact implementation',
}

def git(repo, *args):
    try:
        return subprocess.check_output(['git','-C',str(repo),*args], text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return None

records=[]
for repo in sorted([p for p in root.iterdir() if (p/'.git').exists()], key=lambda p:p.name):
    head=git(repo,'rev-parse','HEAD')
    branch=git(repo,'branch','--show-current')
    remote=git(repo,'config','--get','remote.origin.url')
    date=git(repo,'log','-1','--format=%cI')
    subject=git(repo,'log','-1','--format=%s')
    submodules=[]
    sm_status=git(repo,'submodule','status','--recursive')
    if sm_status:
        for line in sm_status.splitlines():
            submodules.append(line)
    records.append({
        'name': repo.name,
        'path': str(repo),
        'role': roles.get(repo.name, 'unclassified audit target'),
        'remote': remote,
        'head': head,
        'branch': branch,
        'commit_date': date,
        'commit_subject': subject,
        'submodule_status_lines': submodules,
    })

out={
    'schema':'rotation3.target-provenance.v1',
    'generated_utc': subprocess.check_output(['date','-u','+%Y-%m-%dT%H:%M:%SZ'], text=True).strip(),
    'workspace':'/Users/nikolassapalidis/scratch/rotation-iii-worktree',
    'base_repository':'https://github.com/nikolas-sapa/rotation-geometry',
    'base_commit':'015a3135b6aa95ca72362186ce1a33ddd2b0ab33',
    'targets':records,
    'acquisition_notes':[
        'All rotation3/upstream clones are shallow depth-1 clones at the recorded HEAD unless noted.',
        'mlwe-hybrids was cloned with recursive shallow submodules; PrimalHybrid/lattice_estimator is at 6019056011d10d7e9c30a0d5da2d2f729fbc2eec and DualHybrid at e2104ca50a293ed09b8fcec703cd2b143d21bee8.',
        'hybrid_attacks Bitbucket submodule hybrid_dual was not publicly cloneable in this environment (terminal authentication prompt); the estimator submodule cloned but its exact historical submodule commit fb7deba98e599df10b665eeb6a26332e43fb5004 was not present in the shallow fetch.',
        'eprint-2025-1002 pins GPUPrimalHybrid at 07984853d35e800b29f5201cb48d5d4c948767ed, identical to the direct shallow clone audited here.'
    ]
}
path=Path('/Users/nikolassapalidis/scratch/rotation-iii-worktree/rotation3/data/audit_targets.json')
path.write_text(json.dumps(out, indent=2, sort_keys=True)+'\n')
print(path)
print(len(records),'targets')
