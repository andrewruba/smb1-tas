# E017 — Acceleration state and speed retention through collisions

## Result

Two acceleration-state techniques produced useful local improvements. Neither
crossed a level boundary early enough to improve the full run.

- **4-2:** briefly face backward while retaining the airborne running threshold,
  then hop forward to preserve doubled acceleration. This reaches full speed
  six frames earlier than the retained E008 recovery. Combining it with a faster
  clip, fractional-force preparation and earlier landing enters the correct
  wrong-warp area at **7238**, nine frames earlier than R000 and two earlier than
  E008. The next level still starts at **7933**. Original-start pinned FCEUX
  confirms a complete **17,868-frame tie**.
- **1-2 transfer:** add nine Right frames during capped coasting to change the
  hidden acceleration remainder without changing position or camera. Later
  collision differences produce **1.9375 pixels** of local lead. Repairing the
  rooftop jump, Piranha timing and return acceleration makes this a complete
  route. Warp-zone activation is four frames earlier, but its pipe entry is six
  frames later; 4-1 readiness remains **3981**, and FCEUX confirms another full
  **17,868-frame tie**. A separate immediate-run clip recovery gained 2.5 pixels,
  but its roof continuation remains unresolved.
- **8-4 raised pipe:** avoiding a second wall ejection gains 0.9375 pixel briefly,
  then loses more through weaker acceleration. A different pipe-top approach
  gains one pixel but ties next-room readiness at **16354**. The tested earlier
  Down pulse remains **1/16 pixel short** of alignment. A finite source model
  matched all 6,480 observed states and checked 59,616 reachable-seed/input cases;
  none closed that gap within its stated ground-movement bounds.
- **Final-room startup:** 8,339 entries found no faster setup. Holding Right at
  the walking cap can discard a useful fractional carry and make the next boost
  slower. All 136 distinct measured end-RAM classes were continued; only the
  baseline-identical representative reached the original axe endpoint.

**24,586 explicit emulator entries**, **23,074 distinct exported movies**, and
**52 harness runs** are cataloged. Counts include configured controls and repeated
horizons; automatic baseline checks and read-only observations are separate.
The 59,616 arithmetic-model cases are also separate. Shared harness, timing tools,
ROM, emulators and promoted records remain unchanged. There is no record promotion.

Read the [acceleration reference](../../docs/ACCELERATION.md) before searching
similar setups. Detailed bounds and reproducible evidence:

| Arm | Entries | Result / evidence |
| --- | ---: | --- |
| [4-2 camera recovery](camera/README.md) | 7,872 | [FCEUX route and full-run verification](verification/camera-validation.json) |
| [Final-room startup](startup/README.md) | 8,339 | [Fractional-force effect verification](verification/physics-effects-validation.json) |
| [Raised-pipe collision](wall/README.md) | 5,393 | [Finite model validation](wall/evidence/model-report.json) |
| [Initial 1-2 transfer](transfer/README.md) | 1,224 | Includes the unsuccessful dead-prefix repair grid, retained transparently |
| [Surviving transfer repair](transfer/repair/README.md) | 1,758 | [FCEUX continuation and full-run verification](verification/continuation-validation.json) |

The original [plan](#plan-before-trials), individual generators and
[aggregate catalog](run-summary.json) preserve the bounded search history.
Promising follow-ups are earlier 8-4 contact/approach state to supply the missing
1/16 pixel, and carrying the improved 4-2 recovery through a genuinely earlier
level boundary. Neither is claimed achievable from these measurements alone.

See the [proposed next tests](NEXT_TESTS.md) for the post-experiment synthesis,
a new read-only check of the 4-2 timing gate, and bounded follow-up families.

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

### Model follow-up scope

After the raised-pipe grids, the wall arm may build an experiment-local finite
arithmetic model of the short grounded approach, validate it against existing
emulator traces, and replay predicted leaders as real input movies. Record its
exact finite enumeration separately from emulator trial entries. Only reachable
input-derived seeds support gameplay claims; no RAM changes or adaptive beam
engine are authorized by this model addendum. The episode entry ceiling remains
32,000 and the shared harness remains unchanged.
