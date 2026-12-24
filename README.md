# Computer-Assisted Verification for Perfect Matchings in $`K_{1,5}`$-free $`4`$-Total Domination Vertex Critical Graphs

This repository contains the verification scripts accompanying the paper:
> **A perfect matching in $`K_{1,5}`$-free $`4`$-total domination vertex critical graphs**  
> Apichai Siripitakchai and Pawaton Kaemawichanurat  
> Department of Computer Science, Faculty of Science, Ramkhamhaeng University (A. Siripitakchai)  
> Department of Mathematics, Faculty of Science, King Mongkut's University of Technology Thonburi (P. Kaemawichanurat)  
> Mathematics and Statistics with Applications (MaSA) (P. Kaemawichanurat)

## Overview

Two lemmas of the paper have computer-assisted proofs: **Lemma 5** ($`\vert S\vert = 5`$) and **Lemma 8** ($`\vert S\vert = 8`$). The pseudocode is in Appendices A and B of the paper.

### Lemma 5

**Exhaustive search (`scripts/lemma5_exhaustive.py`):** implements **Algorithm 1** (Claim 4 of Lemma 5). It assumes that $`\vert S\vert = 5`$ and that $`G - S`$ has $`7`$ components, and checks all graphs $`G[S]`$ with maximum degree at most $`2`$ and all $`151652`$ configurations $`(T_1, \dots, T_7)`$, where $`T_i = N_S(C_i)`$. No configuration survives. The script uses only the Python standard library.

### Lemma 8

In **Lemma 8**, we analyze the structure of a cut set $`S`$ of size $`\vert S\vert = 8`$ when $`G - S`$ has at least $`10`$ odd components. Two complementary scripts are used:

1. **Exhaustive Graph Classification (`scripts/lemma35_graph_classification.py`):**  
   Implements **Algorithm 2** (Claim 11) from the paper to exhaustively filter all non-isomorphic $`8`$-vertex graphs through four necessary structural conditions:
   - **($`\mathcal{F}_1`$) Degree & Clique Bound:** $`\Delta(H) \le 4`$ and $`H`$ is $`K_4`$-free ($`2368`$ graphs).
   - **($`\mathcal{F}_2`$) Distinct $`D_s`$ Families:** Existence of pairwise distinct connected $`3`$-subsets $`D_s \subseteq V(H) \setminus N_H[s]`$ dominating $`V(H) \setminus \{s\}`$ for all $`s \in V(H)`$, checked via bipartite matching ($`30`$ graphs).
   - **($`\mathcal{F}_3`$) Connected Dominating Triples:** $`\vert\mathcal{D}(H)\vert \ge 10`$, where $`\mathcal{D}(H)`$ is the family of connected dominating $`3`$-sets of $`H`$ ($`16`$ graphs).
   - **($`\mathcal{F}_4`$) Close-Pair Avoidance:** Existence of a valid tuple $`(D_0, \dots, D_7)`$ such that no $`D_s`$ contains a forbidden *close pair*, and at least $`10`$ sets in $`\mathcal{D}(H)`$ contain no close pair ($`3`$ graphs: $`H_1, H_2, H_3`$).

2. **Component-Level SAT Verification (`scripts/lemma35_counting_check.py`):**  
   Provides an independent cross-check using the `CaDiCaL` SAT solver (`python-sat`) at the level of $`S`$ and the $`10`$ components of $`G - S`$, confirming that none of $`H_1, H_2, H_3`$ can be realized (in agreement with the hand proofs in Claims 12–14).

## Requirements & Installation

- **Python 3.9+**
- **NetworkX** and **python-sat** (`pip install -r requirements.txt`)
- *(Optional)* **nauty** (`nauty-geng`) for fast graph generation. If `nauty-geng` is not detected in the system `PATH`, `lemma35_graph_classification.py` automatically falls back to a built-in pure-Python isomorphism-checked generator.

### Quick Setup

```bash
git clone https://github.com/f0X231/k15-free-4tvc-matchings.git
cd k15-free-4tvc-matchings

python3 -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

Run the scripts from the root directory:

```bash
# 1. Lemma 5: exhaustive search (Claim 4)
python scripts/lemma5_exhaustive.py

# 2. Lemma 8: exhaustive classification of G[S] (Claim 11)
python scripts/lemma35_graph_classification.py

# 3. Lemma 8: independent component-level SAT check (Claims 12-14)
python scripts/lemma35_counting_check.py
```

- **Execution time:** ~20 seconds for `lemma5_exhaustive.py`, ~1 second for `lemma35_graph_classification.py` with `nauty-geng` installed (~15–30 seconds using the pure-Python fallback), and ~1–2 seconds for `lemma35_counting_check.py`.

## Expected Output

### 1. Exhaustive search for Lemma 5 (`lemma5_exhaustive.py`)
Prints the reduction 11 graphs → 7 graphs → 4 configurations → 0:

```text
|G1| = 11,  |G2| = 7
configurations (T_1,...,T_7) per graph: 151652
...
total: |L| = 4, |R| = 0
Lemma 5 verified: no configuration survives.
```

### 2. Graph Classification (`lemma35_graph_classification.py`)
Verifies the exact reduction sequence ($`2368 \to 30 \to 16 \to 3`$), confirms isomorphism with the target graphs $`H_1, H_2, H_3`$ defined in Claim 11, and outputs a canonical valid witness $`\{D_{s_0}, \dots, D_{s_7}\}`$ for each:

```text
Summary Counts: |F1| = 2368, |F2| = 30, |F3| = 16, |F4| = 3

=== H1 (graph6: GEhf`w) ===
Edges: [(0, 3), (0, 4), (0, 6), (1, 3), (1, 5), (1, 6), (2, 4), (2, 5), (2, 6), (2, 7), (3, 6), (3, 7), (4, 7), (5, 7)]
Sample Valid Witness (D_s0 .. D_s7):
  D_s0 = {s1, s5, s7}
  D_s1 = {s0, s4, s7}
  D_s2 = {s0, s1, s3}
  D_s3 = {s2, s4, s5}
  D_s4 = {s1, s5, s6}
  D_s5 = {s0, s4, s6}
  D_s6 = {s4, s5, s7}
  D_s7 = {s0, s1, s6}
Valid close-pair-free sets in D(H): 10 >= 10

=== H2 (graph6: GEhvCw) ===
...

=== H3 (graph6: GEhvSw) ===
...
```

### 3. Component-Level SAT Check (`lemma35_counting_check.py`)
Confirms unsatisfiability for all three candidate graphs:

```text
Running component-level SAT check for H1, H2, H3...
Candidate H1: SAT = False (Expected: False / UNSAT)
Candidate H2: SAT = False (Expected: False / UNSAT)
Candidate H3: SAT = False (Expected: False / UNSAT)

All 3 candidates are UNSATISFIABLE. Claims 12-14 independently confirmed!
```

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
