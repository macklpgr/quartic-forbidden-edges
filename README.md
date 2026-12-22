# Forbidden edges and straight vertices in Hamiltonian quartic graphs

Mack Grenfell, contributor · 22 December 2026 · Version 1

[Paper](main.pdf) · [TeX](main.tex) · [Citation](CITATION.cff) · [Detailed checks](CHECKS.md) · [Transcript](checks/expected.txt) · [SHA-256](SHA256SUMS)

Fix a Hamilton cycle $C$ of a simple quartic graph. A different Hamilton cycle goes **straight** at a vertex if it keeps both incident edges of $C$. Keeping more than half the edges guarantees a straight vertex.

Theorem 1 gives strict half-overlap when the complementary 2-factor has exactly one odd circuit, or when all its circuits are even and some edge of $C$ joins vertices at odd distance on one circuit. This includes a single complementary circuit of either parity. An exhaustive computation gives strict half-overlap for **every** choice of $C$ through order 18.

Corollary 8 finds a straight vertex for at most two complementary circuits. For three, the remaining cases have no consecutive triple meeting all circuits and either three odd circuits or two odd circuits with no edge of $C$ between them. Proposition 9 lifts straightness **outside** a replaced triangle.

The three-circuit reduction would settle Sheehan’s conjecture if the sparse forbidden-edge assertion were proved. Theorem 10 verifies one placement of two triangles and two bans, allowing arbitrary order on the third circuit. Neither the general retention assertion nor Sheehan’s conjecture is established here.

## Separate note on higher degrees

[Resampling for second Hamilton cycles in degrees 12, 14 and 16](load/main.pdf) · [TeX](load/main.tex) · [Citation](load/CITATION.cff)

The order limits for the existence of a second cycle are inclusive.

| Degree | Even order | Odd order |
|---|---:|---:|
| 12 | 184 | 179 |
| 14 | 492 | 479 |
| 16 | 3,986 | 3,921 |

In degree 16 the note also gives sufficient tests at unbounded order. In one alternating assignment it suffices that every weighted bit count is at most 14, or that the affected indexed sets contribute at most 13,398 overlapping four-demand windows. Sections 4–5 define the counts precisely. The symmetry argument in Section 6 uses an average and leaves the general weighted question open.

## Reproduction

Run from this directory with an installed Python 3.10 or later. The quick check verifies the manifest, small selection experiments, profiles and rational constants. The full run also needs Lean 4.24.0 with Std and a C++17 compiler with the GCC or Clang bit-count builtins. No Mathlib, external graph library or downloaded data is needed.

```sh
sh check.sh quick
sh check.sh full
```

Run `sh build.sh` for both PDFs using pdfLaTeX with Palatino, TikZ and the other packages listed in the two TeX preambles. The script first compiles in empty directories, then replaces the two PDFs. Check the distributed hashes before rebuilding since different TeX installations can produce different PDF bytes.

## Sources and contribution

This is a companion to *Second Hamilton cycles from complementary circuits in quartic graphs*, version 2 manuscript dated 22 December 2026. Its Section 7 already gives the sparse reduction and straight-vertex cases. The [first edition](https://hexagonmath.org/abs/2612.05620v1) is an earlier version. The companion rederives the transition identity and uses a separate three-vertex calculation, avoiding a dependency on the full two-edge proof. The papers contain their own bibliographies. [Proof dependencies and computation details](CHECKS.md) identify which results are used where.

Mack Grenfell is the named contributor. AI systems produced most of the research, proofs, programs and writing. Earlier work including Claude Opus supplied the reductions, straight-vertex arguments, triangle term lists and corrected load analysis. OpenAI Codex prepared these manuscripts and wrote the verification programs, with a separate half-overlap enumeration and independent arithmetic checks. The Lean results cover specific lemmas only. No human mathematical verification, peer review or priority is claimed.

The date identifies this manuscript edition. No separate reuse licence is asserted.
