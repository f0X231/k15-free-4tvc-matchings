# Computer-Assisted Verification for Perfect Matchings in \(K_{1,5}\)-free \(4\)-Total Domination Vertex Critical Graphs

This repository contains the verification scripts accompanying the paper:
> **Perfect matchings in \(K_{1,5}\)-free \(4\)-total domination vertex critical graphs**  
> Apichai Siripitakchai and Pawaton Kaemawichanurat  
> Department of Mathematics, Faculty of Science, King Mongkut's University of Technology Thonburi

## Overview

In **Lemma 3.5 (Claim 12)**, we classify all candidate induced subgraphs \(H = G[S]\) on \(\vert{}S\vert{} = 8\) vertices that can arise in a minimal counterexample to the main theorem. The script `lemma35_graph_classification.py` implements **Algorithm 1** from the paper to exhaustively filter all non-isomorphic \(8\)-vertex graphs through four necessary structural conditions:

1. **(\(\mathcal{F}_1\)) Degree & Clique Bound:** \(\Delta(H) \le 4\) and \(H\) is \(K_4\)-free (\(2368\) graphs).
2. **(\(\mathcal{F}_2\)) Distinct \(D_s\) Families:** Existence of pairwise distinct connected \(3\)-subsets \(D_s \subseteq V(H) \setminus N_H[s]\) dominating \(V(H) \setminus \{s\}\) for all \(s \in V(H)\), checked via bipartite matching (\(30\) graphs).
3. **(\(\mathcal{F}_3\)) Connected Dominating Triples:** \(\vert{}\mathcal{D}(H)\vert{} \ge 10\), where \(\mathcal{D}(H)\) is the family of connected dominating \(3\)-sets of \(H\) (\(16\) graphs).
4. **(\(\mathcal{F}_4\)) Close-Pair Avoidance:** Existence of a valid tuple \((D_0, \dots, D_7)\) such that no \(D_s\) and at least \(10\) sets in \(\mathcal{D}(H)\) contain a forbidden *close pair* (\(3\) graphs: \(H_1, H_2, H_3\)).

## Requirements & Installation

- **Python 3.9+**
- **NetworkX** (`pip install -r requirements.txt`)
- *(Optional)* **nauty** (`nauty-geng`) for fast graph generation. If `nauty-geng` is not detected in the system `PATH`, the script automatically falls back to a built-in pure-Python isomorphism-checked generator.

### Quick Setup

```bash
git clone https://github.com<your-username>/k15-free-4tvc-matchings.git
cd k15-free-4tvc-matchings

python3 -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

Run the classification script from the root directory:

```bash
python scripts/lemma35_graph_classification.py
```

- **Execution time:** ~1 second with `nauty-geng` installed, or ~15–30 seconds using the pure-Python fallback.

## Expected Output

The script verifies the exact reduction sequence ($2368 \to 30 \to 16 \to 3$), confirms isomorphism with the target graphs $H_1, H_2, H_3$ defined in Claim 12, and outputs a canonical valid witness $\{D_{s_0}, \dots, D_{s_7}\}$ for each:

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

## License

This project is licensed under the MIT License.
