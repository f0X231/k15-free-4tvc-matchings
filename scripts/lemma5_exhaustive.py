"""
lemma5_exhaustive.py  --  computer part of Lemma 5 (|S| = 5, seven components).

S = {0,...,4}, H = G[S], C_0,...,C_{m-1} are the components of G - S (m = 7), T_i = N_S(C_i).
The type of a vertex v outside S is N_S(v).  Facts used (all proved by hand in the paper):
  (F1) max degree of H <= 2 and m = 7                                          (Claim 1)
  (F2) every type has at most 3 elements                                       (Claim 2)
  (F3) |T_i| >= 2 (G is 2-connected); every s in S lies in at most 4 sets T_i   (B1)
  (F4) every x in S has a set D_x and every v outside S has a set D_v; each has two or three
       vertices in S, induces a connected graph and dominates S - x, resp. S   (Claims 1, 2)
  (F5) D_x meets all components; D_v meets all components except possibly {v}   (B4)
  (F6) the refined K_{1,5}-condition                                           (Claim 3)
A set D is stored as (Q, t): Q = D & S and t = type of the vertex of D outside S (None if D is in S).

Usage:  python3 lemma5_exhaustive.py        (standard library only, less than one minute)
Expected: 11 graphs -> 7 graphs -> 4 configurations (all for P5) -> 0.
"""
from itertools import combinations, permutations

n, FULL = 5, 31
S = range(n)
bits = lambda A: sum(1 << a for a in A)
size = [bin(t).count('1') for t in range(32)]
TYPES = [t for t in range(32) if size[t] <= 3]


def graphs():
    """All graphs on S with maximum degree <= 2, up to isomorphism (tuples of edges)."""
    seen, out = set(), []
    P = list(combinations(S, 2))
    for r in range(len(P) + 1):
        for E in combinations(P, r):
            if any(sum(v in e for e in E) > 2 for v in S):
                continue
            canon = min(tuple(sorted(tuple(sorted((p[a], p[b]))) for a, b in E)) for p in permutations(S))
            if canon not in seen:
                seen.add(canon); out.append(canon)
    return out


def name(E):
    """Name of H, a disjoint union of paths and cycles."""
    comp, left = [], set(S)
    while left:
        c, st = set(), [left.pop()]
        while st:
            v = st.pop(); c.add(v)
            for e in E:
                if v in e:
                    u = e[0] + e[1] - v
                    if u in left:
                        left.remove(u); st.append(u)
        k, m = len(c), sum(e[0] in c for e in E)
        comp.append((-k, ('K1' if k == 1 else 'K2' if k == 2 else 'P%d' % k) if m == k - 1 else
                     ('K3' if k == 3 else 'C%d' % k)))
    return ' + '.join(x for _, x in sorted(comp))


class Graph:
    def __init__(self, E):
        nb = [bits(u for u in S if tuple(sorted((u, v))) in E) for v in S]
        self.cl = cl = [nb[v] | 1 << v for v in S]                       # closed neighbourhoods
        edge = lambda a, b: bool(nb[a] >> b & 1)
        cands = []                                                       # (Q, t, dominated part of S)
        for a, b, c in combinations(S, 3):
            if edge(a, b) + edge(b, c) + edge(a, c) >= 2:
                cands.append((bits((a, b, c)), None, cl[a] | cl[b] | cl[c]))
        for a, b in combinations(S, 2):
            Q = bits((a, b))
            for t in TYPES:
                if (t & Q if edge(a, b) else t & Q == Q):                # Q + w is connected
                    cands.append((Q, t, cl[a] | cl[b] | t))
        self.QS = [(Q, t) for Q, t, d in cands if d == FULL]             # candidates for D_v, v outside S
        self.Qx = [[(Q, t) for Q, t, d in cands if d | 1 << x == FULL    # candidates for D_x, x in S
                    and not Q & cl[x] and not (t or 0) >> x & 1] for x in S]
        self.star = [(1 << s, bits(I), 4 - r) for s in S for r in (1, 2)
                     for I in combinations([u for u in S if edge(s, u)], r)
                     if r == 1 or not edge(*I)]                          # (s, I, 4 - |I|)


def phase1(h):
    """Test (F2) and (F4) on H alone."""
    U = set(TYPES)
    while True:
        bad = {t for t in U if not any(not Q & t and (w is None or w in U) for Q, w in h.QS)}
        if not bad:
            break
        U -= bad
    return bool(U) and all(any(w is None or w in U for Q, w in h.Qx[x]) for x in S)


def configurations(m):
    """All multisets {T_0,...,T_{m-1}} satisfying (F3)."""
    sets, out = [t for t in range(32) if size[t] >= 2], []

    def rec(j0, load, cur):
        if len(cur) == m:
            out.append(tuple(cur)); return
        for j in range(j0, len(sets)):
            l = [load[s] + (sets[j] >> s & 1) for s in S]
            if max(l) <= 4:
                rec(j, l, cur + [sets[j]])
    rec(0, [0] * n, [])
    return out


def prune(h, T, Z=None):
    """Return the lists A_i of types that may occur in C_i, or None if there is a contradiction.
    Z = set of indices of the one-vertex components; Z = None means that Z is not known."""
    m = len(T); ALL = (1 << m) - 1
    met = {Q: bits(i for i in range(m) if T[i] & Q) for Q in range(32) if size[Q] in (2, 3)}
    if not all(any(met[Q] == ALL for Q, _ in h.Qx[x]) for x in S):
        return None
    A = [{t for t in TYPES if t & ~T[i] == 0 and (Z is None or i not in Z or t == T[i])} for i in range(m)]
    while True:
        changed = False
        occ = set().union(*A)
        good = {Q for Q, w in h.QS if w is None or w in occ}
        for i in range(m):                                               # rule (R1)
            for t in list(A[i]):
                single = t == T[i] if Z is None else i in Z
                if not any(not Q & t and (met[Q] == ALL or (single and met[Q] == ALL ^ (1 << i))) for Q in good):
                    A[i].remove(t); changed = True
        for s, I, bound in h.star:                                       # rule (R2)
            J = [i for i in range(m) if T[i] & s and not any(t & s and t & I for t in A[i])]
            if len(J) > bound:
                return None
            if len(J) == bound:
                for i in set(range(m)) - set(J):
                    bad = {t for t in A[i] if t & s and not t & I}
                    if bad:
                        A[i] -= bad; changed = True
        for i in range(m):                                               # T_i is the union of its types
            u = 0
            for t in A[i]:
                u |= t
            if u != T[i] or not A[i]:
                return None
        if not changed:
            break
    occ = set().union(*A)
    if not all(any(met[Q] == ALL and (w is None or w in occ) for Q, w in h.Qx[x]) for x in S):
        return None
    return A


def main(m=7):
    G1 = graphs()
    G2 = [E for E in G1 if phase1(Graph(E))]
    print('|G1| = %d,  |G2| = %d' % (len(G1), len(G2)))
    K = configurations(m)
    print('configurations (T_1,...,T_%d) per graph: %d' % (m, len(K)))
    total = left = 0
    show = lambda T: ' '.join(''.join(str(s) for s in S if t >> s & 1) for t in T)
    for E in G2:
        h = Graph(E)
        L = [T for T in K if prune(h, T) is not None]
        R = [T for T in L if any(prune(h, T, {i for i in range(m) if z >> i & 1}) is not None for z in range(1 << m))]
        total += len(L); left += len(R)
        print('%-14s edges %-24s |L| = %d  |R| = %d' % (name(E), ' '.join('%d%d' % e for e in E), len(L), len(R)))
        if m == 7:
            for T in L:
                print('      ', show(T))
    print('total: |L| = %d, |R| = %d' % (total, left))
    return left


if __name__ == '__main__':
    assert main() == 0
    print('Lemma 5 verified: no configuration survives.')
