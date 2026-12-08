# 0/1 Knapsack Blitz — Fastest Exact Solver

[![make.fun · 0/1 Knapsack Blitz](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/belalharlos357-bot/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/belalharlos357-bot/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Competition: https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313

## Approach

Exact 0/1 knapsack solver that picks its strategy by instance shape, then runs the cheapest exact method that fits:

- **SWAR-packed DP** for dense small/medium capacities: many DP cells packed into machine words so one arithmetic step updates a whole row segment.
- **Branch-and-bound** with fractional-knapsack upper bounds for sparse/large instances where DP tables would explode.
- **Meet-in-the-middle** for moderate item counts with huge capacities, splitting the set and merging Pareto-optimal fronts.

Every path returns a provably optimal selection; speed comes from avoiding work, never from approximating. Strategy choice is by measured instance parameters (item count, capacity, weight/value distributions), with exact fallbacks so no shape falls through.

## Verification

See VERIFICATION.md: grade-local 100/100 twice with identical results, 507 blind cases (312 adversarial + 150 mid + 40 MITM + 5 hidden-type large) with 0 misses against reference optima, whole-set perfect rate 50/50, slowest single case 28 ms against a 1.6 s budget.
