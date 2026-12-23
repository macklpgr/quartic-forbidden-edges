# Proof dependencies and replay

[Companion](main.pdf) · [Load note](load/main.pdf) · [Exact replay output](checks/expected.txt)

The arguments assuming a finite computation are identified below. The scripts stop on failed assertions. Run with assertions enabled. The full replay executes one program at a time, compares its output with the transcript and removes its temporary executable. Neither Lean file uses Mathlib, a placeholder proof or native evaluation.

## Quartic graphs

| Location | Evidence | Scope |
|---|---|---|
| §1.1, example | [sparse.py](checks/sparse.py) | Complete check of the 54-vertex example, including a search of the whole allowed graph |
| §§1–3 | [graphs.py](checks/graphs.py) | Direct tour checks, including the digon obstruction, labelled switch and triple constructions |
| §§4–5 | [Window.lean](checks/Window.lean) | The finite three-vertex test after compressing the unmarked paths |
| §§6–7 | [graphs.py](checks/graphs.py) | Four-vertex example, six-label row sums and splices |
| §8, Theorem 10 | [triangles.py](checks/triangles.py), [list 0](checks/beta0.txt), [list 1](checks/beta1.txt) | Exhaustive verification of two parity certificates |
| §9, Proposition 11 | [overlap.cpp](checks/overlap.cpp) | Complete degree-two chord search for each order from 5 to 18 |
| §10, Theorem 12 | [seed.py](checks/seed.py) | The unique spanning path in the 15-vertex graph. The equivalence is a written proof |

The proof of transition parity in §4 uses the symplectic argument of the companion’s predecessor, *Second Hamilton cycles from complementary circuits in quartic graphs*, version 2, §2. Its §7 gives the sparse reduction, triple criterion and two residual classes. Here the three-vertex calculation avoids using that manuscript’s general two-mark identity. The six-label argument also derives the decomposition parity it needs, associated with Thomason and described in [Cohen’s paper](https://arxiv.org/abs/1005.2281). [Goedgebeur, Meersman and Zamfirescu, Observation 3.9](https://arxiv.org/abs/1812.05650v2) concerns existence through order 21. The computation here asks for strict half-overlap with every specified tour.

### Additions in version 2

`sparse.py` contains the circuits and the 14 sections as printed. It checks simplicity, degrees, the circuit lengths 5, 5 and 44, the bans and their spacing. The 13-vertex block is tested by direct path search and by all 512 sets of green edges, with the red edges determined by prefix parity. The program then deletes the bans and searches the full 54-vertex graph for tours, without using the block or the cut argument. It finds only the given tour. It also checks the displayed second tour of the quartic graph, and simplicity after closing the sections separately.

`seed.py` tests the 15-vertex graph in the same two ways. Of the 512 chord sets, 18 have the degrees of a path and one is connected. It confirms the neighbours required at each of the six splices. It does not construct the larger graphs.

### Direct tests

The Python search treats parallel copies as distinct edge labels. It counts a tour once by ordering its two labels at vertex zero. In the ten-vertex two-circuit example there are 68 tours, including 35 alternatives through the prescribed edge. All 35 hit the forbidden set. Replacing the digon exclusion by an assumption only about distinct ban endpoints would therefore be invalid.

On a fixed polygon the verifier generates simple complementary circuits starting at the least unused vertex and retaining one traversal direction. It visits 1, 4, 30, 248 and 2,316 complements at orders 5 through 9. It checks the triple’s constructed matching and the parity of tours through the initial edge, with both red incidences enforced at the centre. It also directly tries all 1,740 choices of the third circuit and the two bans in Theorem 10 through order 13, including a coincident pair of bans.

For the exterior lift, the program checks closure under addition of the 15 connectivity rows and the zero row, and all 540 splices obtained by removing a pair meeting two different triangle vertices. The argument identifying actual interior path systems is written. The lifting claim concerns the exterior, including boundary labels. There is no induction on straightness confined to the replacement triangle.

### Transition certificates

Each term specifies marks in order and one nonnegative integer. In the two text files the first field gives four comma-separated vertex numbers. From the low end take two bits per mark. Bit $2j+1$ selects the coordinate of the input pairing. When it is one in that coordinate, bit $2j$ chooses output pairing 1 or 2. Otherwise the whole term vanishes. Local pairing $p$ connects slot $s$ to $s$ XOR $p$.

- `Window.planted` checks the 20-code sum on the given tour. `Window.typeTwo` proves it vanishes for middle pairing 2 regardless of the links. `Window.typeThree` checks all nine choices of endpoint pairings and all nine same-colour matchings for each. Graph compression and the parity extraction are proved in the manuscript.
- The larger certificates are the earlier Claude Opus research term lists, retained unchanged. The new checker first pairs the ten free slots, then assigns two black slots at every vertex, propagating along the pairs. Edge 4–5 is black. Closed trails are counted by the first return to a directed starting slot, after 20 links for the full transition and 10 for the black factor. There are 41,520 configurations per list, including 35,736 bad configurations. All bad values are zero and all 24 planted values per list are one. A negative control omits the final term of the second list. Exactly 1,616 bad configurations then have value one.

### Fixed-cycle enumeration

A full complement is a set of $n$ non-red pairs with degree two at each vertex. The search uses no structural theorems about hypothetical counterexamples. Its only symmetry choice is the minimum sorted pair of neighbour offsets over all origins and both directions. If its first entry is $d$, all edges have circular length at least $d$. Whenever an edge has offset $d$, the other offset at that origin in that direction is at least the selected second entry $t$. The branch loops cover $2\le d<t\le n-d$.

The program records short exchanges as exclusions on sets of at most four chords. For each record it separately guesses the closing red cut, forces successive red cuts by the chord degrees and checks that a connected cycle results. A duplicated chord is rejected. The index check traverses all sorted keys and tests consecutive ranks. Adding a chord activates the exclusions indexed by that chord alone, or together with any one or two earlier chords. For every branch the least remaining neighbour of the chosen deficient vertex determines the branch containing a putative completion. A leaf is accepted only after checking a complete vertex order against the selected chords. At orders 17 and 18 the search reached 863 and 12,049 leaves, respectively. These counts allow symmetry ties. The C++ implementation, its compiler and the written coverage argument remain trusted.

## Load note

The reduction to transversals and the alternating selection rule build on [Liu, Liu and Ning, §§1.1 and 3](https://arxiv.org/abs/2611.06985v1). The external probability input is [Harris, Theorem 2.9 and Proposition 2.14](https://arxiv.org/abs/1610.02420v4) for finite variable alphabets. The note derives its terminal bound by adjoining one independently thinned atom. The choice of atom to resample must not anticipate future draws.

- [loads.py](checks/loads.py) expands all disjoint block covers through length 15. It counts each word in each direction and uses rational arithmetic for every inequality. Decimals printed in the transcript are for reading only. The local calculation checks 2,303 size-14 and 3,249 size-15 profiles, including an endpoint that can force a one without an adjacent required zero. For the balanced average it uses the tighter even-order condition. For the finite-order calculation it drops the forcing restriction altogether, enlarging the search to the counts in §9.
- [selection.py](checks/selection.py) tests the combinatorial interface separately. It encodes all bit assignments as a truth table on two cycles and two paths, trying all sets of the indicated small sizes in both orientations. It compares a direct miss with the zero, forced-one and block conditions. It also checks 854 uses of a singleton in the opposite assignment, including which block endpoints are available and the implication after enlargement. This is a small-model test. The general argument is in §§1 and 8.
- [Bounds.lean](checks/Bounds.lean) uses integers. `Load.denominators` checks positivity after clearing the denominator of $ca^{15}$. `Load.charge` proves the scaled charge bound for any counts at most 15, 30 and 14. `Load.strictLoad` verifies the squared inequality at $T=0.1098$. `Load.missCosts` checks both upward roundings. `Load.threshold` and `Load.outside` distinguish 13,398 from 13,399 for the rounded estimate. The proof of the profile inequalities, probabilistic reduction and degree bounds is outside Lean.

On the recorded toolchain the only axiom dependencies printed are `propext` and `Quot.sound` where indicated. The other declarations report none. No use of the uniform average as a bound on an arbitrary bit is made without the transitivity hypothesis.

## Commands

```sh
sh check.sh quick
sh check.sh full
sh build.sh
```

The recorded environment for version 1 used Lean 4.24.0, Python 3.15.2, Apple Clang 17.0.0 in C++17 mode and pdfTeX 1.40.29 from TeX Live 2026. For version 2 the two new programs and the earlier Python and C++ checks were run with Python 3.10.9 and Apple Clang. The Lean files are unchanged and were not rerun. The full test uses only the Python standard library and the checked-in inputs. PDF hashes can depend on the font and TeX distributions.
