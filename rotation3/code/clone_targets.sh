#!/usr/bin/env bash
set -u
cd /Users/nikolassapalidis/scratch/rotation-iii-worktree/rotation3/upstream
clone() {
  name="$1"; url="$2"; shift 2
  if [ -d "$name/.git" ]; then
    echo "SKIP $name"
    return 0
  fi
  echo "CLONE $name"
  if git clone --depth 1 "$@" "$url" "$name" >"../logs/clone-$name.log" 2>&1; then
    echo "OK $name"
  else
    echo "FAIL $name"
    tail -20 "../logs/clone-$name.log"
  fi
}
clone GPUPrimalHybrid https://github.com/ludopulles/GPUPrimalHybrid.git
clone hybrid_attacks https://github.com/bencrts/hybrid_attacks.git
clone LatRedHybrid https://github.com/lducas/LatRedHybrid.git
clone SparseLWE-estimator https://github.com/yonghaason/SparseLWE-estimator.git
clone PrimalMeetLWE https://github.com/yonghaason/PrimalMeetLWE.git
clone rlwe-params https://github.com/jdumezy/rlwe-params.git
clone openfhe-lattice-estimator https://github.com/openfheorg/openfhe-lattice-estimator.git
clone HElib https://github.com/homenc/HElib.git
clone lattigo https://github.com/tuneinsight/lattigo.git
clone lattice-estimator https://github.com/malb/lattice-estimator.git
clone CodedDualAttack https://github.com/TabOg/CodedDualAttack.git
clone SEAL https://github.com/microsoft/SEAL.git
clone g6k_hybrid https://github.com/ElenaKirshanova/g6k_hybrid.git --branch ac_artifact
printf '\nheads:\n'
for d in */.git; do
  r=${d%/.git}
  printf '%s ' "$r"
  git -C "$r" rev-parse HEAD 2>/dev/null || echo missing
done
