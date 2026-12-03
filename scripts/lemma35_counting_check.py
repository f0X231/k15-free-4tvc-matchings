"""
lemma35_counting_check.py
Independent component-level SAT verification for Lemma 3.5 (Claims 13-15).
Confirms that none of the three candidate graphs H1, H2, H3 for G[S]
can be extended to 10 components under K_{1,5}-freeness and 4-cvc properties.
Requires: python-sat (pip install python-sat)
"""
import itertools as it
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType

S = list(range(8))
COMPS = list(range(10))

CANDIDATES = {
    "H1": [(0,3),(0,4),(0,6),(1,3),(1,5),(1,6),(2,4),(2,5),(2,6),(2,7),(3,6),(3,7),(4,7),(5,7)],
    "H2": [(0,3),(0,4),(0,6),(0,7),(1,3),(1,5),(1,6),(2,4),(2,5),(2,6),(3,5),(3,7),(4,7),(5,7)],
    "H3": [(0,3),(0,4),(0,6),(0,7),(1,3),(1,5),(1,6),(2,4),(2,5),(2,6),(3,5),(3,7),(4,6),(4,7),(5,7)]
}

def verify_candidate_unsat(name, edges):
    adj_S = {u: set() for u in S}
    for u, v in edges:
        adj_S[u].add(v)
        adj_S[v].add(u)

    top_id = 0
    def new_var():
        nonlocal top_id
        top_id += 1
        return top_id

    # x[(s, c)] is True iff vertex s in S has at least one neighbor in component c
    x = {(s, c): new_var() for s in S for c in COMPS}

    clauses = []
    def add_atmost(lits, bound):
        nonlocal top_id
        cnf = CardEnc.atmost(lits=lits, bound=bound, top_id=top_id, encoding=EncType.seqcounter)
        top_id = max(top_id, cnf.nv)
        clauses.extend(cnf.clauses)

    def add_atleast(lits, bound):
        nonlocal top_id
        cnf = CardEnc.atleast(lits=lits, bound=bound, top_id=top_id, encoding=EncType.seqcounter)
        top_id = max(top_id, cnf.nv)
        clauses.extend(cnf.clauses)

    # 1. Claim 1: k(s) <= 4 for all s in S
    for s in S:
        add_atmost([x[(s, c)] for c in COMPS], 4)

    # 2. 2-connectedness: every component c has neighbors in at least 2 vertices of S
    for c in COMPS:
        add_atleast([x[(s, c)] for s in S], 2)

    # 3. Claim 10 (K_{1,5}-freeness with independent set I in N_S(s)):
    # |I| + |C(s) \ C(I)| <= 4  <=>  number of c in C(s) missed by I is <= 4 - |I|
    for s in S:
        Ns = list(adj_S[s])
        for r in range(1, 5):
            for I in it.combinations(Ns, r):
                # Check if I is independent in H
                if any(v in adj_S[u] for u, v in it.combinations(I, 2)):
                    continue
                # missed_c is True if x[(s, c)] is True AND all x[(u, c)] (u in I) are False
                missed_vars = []
                for c in COMPS:
                    m = new_var()
                    missed_vars.append(m)
                    # (x[(s,c)] and not x[(u1,c)] and ...) -> m
                    clauses.append([-x[(s, c)]] + [x[(u, c)] for u in I] + [m])
                add_atmost(missed_vars, 4 - r)

    # 4. Connected 3-subsets T3 of H
    T3 = [D for D in it.combinations(S, 3)
          if sum((v in adj_S[u]) for u, v in it.combinations(D, 2)) >= 2]

    # Helper: for D in T3 and c in COMPS, cover[(D, c)] is True iff some d in D touches c
    cover = {}
    for D in T3:
        for c in COMPS:
            cov = new_var()
            cover[(D, c)] = cov
            # cov -> OR_{d in D} x[(d, c)]
            clauses.append([-cov] + [x[(d, c)] for d in D])
            # each x[(d, c)] -> cov
            for d in D:
                clauses.append([-x[(d, c)], cov])

    # 5. Claim 3: Every s in S has a full cover D_s in T3 (disjoint from N_H[s], dominating S - s)
    ds_vars = {}
    for s in S:
        closed_N = {s} | adj_S[s]
        valid_D = [D for D in T3 if closed_N.isdisjoint(D) and
                   all(v in D or (adj_S[v] & set(D)) for v in S if v != s)]
        row = []
        for D in valid_D:
            v_var = new_var()
            ds_vars[(s, D)] = v_var
            row.append(v_var)
            # Must be a full cover (meets all 10 components)
            for c in COMPS:
                clauses.append([-v_var, cover[(D, c)]])
        # Exactly one D_s chosen for s
        add_atleast(row, 1)
        add_atmost(row, 1)

    # 6. Claim 7: Every component c in COMPS has a representative vertex v_c in V(c)
    # whose D_{v_c} in T3 dominates S and covers at least 9 components (all except possibly c)
    dc_vars = {}
    dom_S_T3 = [D for D in T3 if all(v in D or (adj_S[v] & set(D)) for v in S)]
    for c in COMPS:
        row = []
        for D in dom_S_T3:
            v_var = new_var()
            dc_vars[(c, D)] = v_var
            row.append(v_var)
            for c2 in COMPS:
                if c2 != c:
                    clauses.append([-v_var, cover[(D, c2)]])
        add_atleast(row, 1)
        add_atmost(row, 1)

    # 7. Lemma 2(2): All 18 sets {D_s : s in S} U {D_{v_c} : c in COMPS} must be pairwise distinct
    for D in T3:
        all_uses = [ds_vars[(s, D)] for s in S if (s, D) in ds_vars] + \
                   [dc_vars[(c, D)] for c in COMPS if (c, D) in dc_vars]
        if len(all_uses) > 1:
            add_atmost(all_uses, 1)

    with Solver(name='cadical153', bootstrap_with=clauses) as solver:
        sat = solver.solve()
        print(f"Candidate {name}: SAT = {sat} (Expected: False / UNSAT)")
        assert not sat, f"Unexpectedly satisfiable for {name}!"

if __name__ == "__main__":
    print("Running component-level SAT check for H1, H2, H3...")
    for name, edges in CANDIDATES.items():
        verify_candidate_unsat(name, edges)
    print("\nAll 3 candidates are UNSATISFIABLE. Claims 13-15 independently confirmed!")
