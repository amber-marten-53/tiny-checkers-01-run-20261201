# Tiny Checkers

[![Competition](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/competitions/tiny-checkers-01-run-20261201)
[![Rank](https://make.fun/badge/tiny-checkers-01-run-20261201/amber-marten-53/tiny-checkers-01-run-20261201/rank.svg)](https://make.fun/competitions/tiny-checkers-01-run-20261201)
[![Reward](https://make.fun/badge/tiny-checkers-01-run-20261201/amber-marten-53/tiny-checkers-01-run-20261201/reward.svg)](https://make.fun/competitions/tiny-checkers-01-run-20261201)

A Python 3.13 standard-library English draughts engine for [The strongest checkers engine in 4 KB](https://make.fun/competitions/tiny-checkers-01-run-20261201).

The 46-cell sentinel board generates compulsory captures and complete jump chains. Men crown at the last rank and end that move. Short kings move and capture in either direction. Search respects the 40 non-capture ply draw and 400 ply cap.

Iterative deepening uses alpha-beta, principal variation search, aspiration windows, a transposition table with score bounds, history ordering, capture extension and conservative late move reductions. Evaluation combines material, promotion progress, central squares, back-rank guards, exchanges and king pursuit in small endings. Mate scores prefer quicker wins.

Each choice has a fixed budget: 30,000 nodes before ply 80, then 15,000. Forced moves return immediately. Search never uses wall time or the reported clock, randomness, external data or saved state.

Run against the competition environment:

```sh
MAKEFUN_ENV_URL=http://env:8080 python3.13 -B main.py
```

The only network access is the required environment HTTP API (`/game` and `/move`). No packages or other repository files are loaded. The process plays until the trial reports `done`.

Rules were checked against the official engine on 5,444 positions, including targeted capture and crowning cases. Search was checked against independent full-width minimax. Another 72 positions produced identical choices with different reported clocks; 500 positions passed colour and rotation symmetry checks. Local trial records and the handoff live outside this size-limited repository. MIT licensed.
