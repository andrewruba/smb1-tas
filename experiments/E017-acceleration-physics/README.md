# E017 — Acceleration state and speed retention through collisions

## Plan before trials

The user asks for a deep search for general acceleration changes: reach running
speed sooner, lose less speed at clips, and obtain camera offset more cheaply.
Parent R000 (17,868 calibrated finish frames). Retained E008 and E016 setup
movies may be used as explicitly hashed alternative parents. Only controller
inputs change; unrestricted opposing directions remain allowed. Shared harness,
timing tools, ROM, emulators and promoted records stay unchanged.

The first source audit identifies ordered state updates rather than a single
acceleration constant. `X_Physics` chooses limits and friction before ground
animation/skid handling and facing changes. Opposite facing/moving directions
double friction. Airborne speed thresholds, the running timer, stored absolute
speed and fractional acceleration force can make superficially similar states
behave differently. Side ejection clears integer speed and suppresses scrolling
but retains other movement state. These are source observations; proposed speed
savings must be reproduced from real input histories.

Investigate four complementary arms:

1. **Startup:** enumerate short, source-relevant input sequences across the
   final-room landing/boost in 8-4, including Down-filtered and contradictory
   directions omitted from earlier fixed-pattern grids. Compare acceleration
   force, cap/facing transitions and local position; repair leaders and measure
   the calibrated axe finish. Explore inherited exit state only when evidence
   makes it useful.
2. **Camera:** on 4-2's retained top clip, preserve opposite-facing acceleration
   through recovery landings with a fresh hop or changed ground transition.
   Build camera separation without losing the wrong-warp destination. Follow
   through the whole pipe animation, warp zone and 8-1 readiness.
3. **Wall:** at 8-4's raised-pipe walljump, target collision filtering, preserved
   fractional force, repeated ejection and landing/jump phase together. Test
   concrete mechanisms not covered by E003/E007 timing grids, then score the
   correct next-room start and finish.
4. **Physics audit / transfer:** inspect all relevant arithmetic and call sites
   for stale state, speed-cap bypass, fractional carry and collision-mediated
   impulses. Use read-only instruction or frame observations where necessary;
   test the strongest distinct mechanism at an additional real route state.

Each arm must state its finite masks, frame windows, parents, objective and
trial count before running a batch. Initial episode ceiling: **32,000 explicit
input entries**, including configured controls and repeated horizons. Allocations:
startup 9,000; camera 8,000; wall 8,000; root/transfer 7,000. No adaptive beam
engine is planned. Exhaustive short input sequences are only exhaustive within
their listed real starting state, masks and horizon, not the entire game.

Use the unchanged bounded harness when suitable; experiment-specific generators
and read-only observers live here. Keep full candidate dumps in ignored
`local/experiments/E017/`, selected movies and compact evidence in the arm.
Require no-op/restored-baseline controls, pinned hashes, and exact regeneration
of inputs. Preserve distinct useful states even if a fixed suffix initially
fails, but count and bound their repair families before execution.

Primary scores: intended room/level control-ready frames and the calibrated
full finish. Local X, first running-speed frame, collision counts, camera offset,
and force/facing are diagnostics; do not call theoretical straight-line deficits
recoverable time. Verify decisive findings from original start in pinned FCEUX.
A full-run improvement requires calibrated completion and visual endpoint checks
before record promotion. Catalog negative results and limits as well as gains;
commit meaningful milestones, regenerate progress, and publish the completed
work under the established repository workflow.
