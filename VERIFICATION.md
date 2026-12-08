# Verification — 0/1 Knapsack Blitz V1

Contest: u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313 ($2 paid to 3 places: $1.20/$0.50/$0.30; exact optimum required on all hidden cases, then least CPU time wins). Deadline 2026-12-12 06:00 CST.

## Hash anchors (test-submit lock)

- main.py sha256: a2e635d1738b0248e7f0da62705203d1ff4a7cfbed473f42d5d6b8a512c0e007 (7,252 bytes)

## Local validation

- Kit grade-local: 100/100, run twice, identical results both rounds (result_sha256 6967a685..fef3b). Main-control independent rerun 2026-12-08 17:14 CST: 100/100, same main.py hash, L1 reproduced byte-for-byte.
- Blind set (per-question audit against reference optima, not pass=1 only): 507 cases = 312 adversarial + 150 mid + 40 meet-in-the-middle + 5 hidden-type large. Misses: 0. Optimal rate: 100%. Whole-set perfect rate: 50/50.
- Timing (exact submission entrypoint): slowest single case 28 ms against a 1.6 s budget (~2%, far under the 50% safety line).

## Top-10 gap analysis (2026-12-08 17:05 CST dev board)

Dev board ranks by cpu_us over 4 tests: #1 31.2 ms, #2 32.5 ms, #3 37.6 ms, #10 100 ms. Leading titles use SWAR packed DP / branch-and-bound / meet-in-the-middle — the same three families this solver combines with shape-based dispatch. Estimated dev net CPU 20–35 ms; estimated paid-top-3 probability 15–30%, most likely $0. Main uncertainty: sandbox CPU conversion versus local timing.

## Rules compliance

Free entry, no card, no paid services. Pure Python standard library, no WASM/plugins/prebuilt binaries. Submission #1 of at most 6; confirmed by LI before submitting.
