# E216 · Check the whole 1-1 bonus exit for the missing running lead

R000 starts playable 1-2 on 2486 and finishes on 17,868 displayed frames. E047's best castle walk reaches X3266.75 on 1413. The earlier collision starts at X3267, and the six-interval timer must start by 1816 to move playable 1-2 to 2465 on the observed loading path. A direct Y164 grab at 1288 with rightward moving direction and at least 11/16 pixel of X fraction would meet the modeled collision threshold. A different flag approach still has to be measured through playable 1-2.

[E047 castle comparison](../E047-flag-moving-direction/RESULTS.md) · [E167 final-contact search](../E167-one-one-early-stair-input-screen/README.md)

## Starting state and threshold

Use R000's unchanged original-start surface return after 1048. The saved FCEUX poses agree at X2616/Y144, grounded atop the exit pipe with raw speed, horizontal remainder and cached speed all zero. Facing is right, stored moving direction is zero, and the inherited downward force is 40. Walking off the pipe before a fresh jump keeps that force. A new A press from support selects the dry jump profile from cached horizontal speed.

E157 exhaustively searched from one observed pose on 1069. E171 varied the full departure from 1048 with two 288-state beams. Both ended at X2669.0625 or earlier on 1086. Search the entire first hop and pipe runoff with exact state deduplication so a slower early pose can survive when its acceleration or landing is better later.

The diagnostic target is X2669.5625/Y176 on 1086, grounded at raw speed 40. It is half a pixel beyond the E090 benchmark and 17/16 pixel beyond R000 on that update. With the same displacement and descent into the flag base, it would put the first foot sample at X3157 on 1281 and leave X3156 after the one-pixel stop. The right foot samples X+12, so it would still overlap the base beginning at X3168. This threshold is conditional on reaching the same contact on the same update. Other flag approaches can work without this lead, and a matching pose alone does not establish a direct grab, an earlier 1-2, or a faster finish.

[E157 departure and terrain model](../E157-one-one-bonus-pipe-runoff/README.md) · [E171 full-departure beam](../E171-one-one-surface-input-screen/README.md)

## Bounded movement comparison

Reuse E127's dry movement and collision recurrence with E025's recorded surface columns 160–168. Check the exact movement tuple and engine against all 114 updates in the saved E157 short-hop, E157 grounded-departure and E171 early-lead FCEUX traces before the search. The pipe top and flat floor are present in those columns. Stop with an incomplete bound if a retained path could contact the different brick terrain at X2688. The saved Goombas stay east of X2748 in this window and cannot reach the modeled corridor. The left screen edge starts at X2560. Even 38 uninterrupted running updates from the edge cannot reach the target, and the right edge is beyond the modeled corridor.

From 1049 through 1086 compare all established E127 effective A/B and directional masks, preserving simultaneous directions and the grounded Down filter. Merge only equal modeled positions and movement states. Prune a pose when it cannot reach the target even granting two raw speed units of acceleration per update up to raw 40, or a complete one-pixel rightward correction with a speed reset. Each update has at most one actual background correction. Stop at 600,000 distinct poses per layer or 8,000,000 modeled input transitions, and report an incomplete search if either limit prevents coverage. Keep up to 12 qualifying paths with distinct final movement states. No emulator is invoked by the model.

```sh
python3 -B experiments/E216-one-one-bonus-first-hop/departure.py check
mkdir -p local/experiments/E216
python3 -B experiments/E216-one-one-bonus-first-hop/departure.py model > local/experiments/E216/departure.json
```

A qualifying modeled path earns a separate bounded replay. Preserve the original movie commands and controller 2. Confirm the frame-1086 state from power-on, then test the inherited approach at 1281 before defining any altered flag inputs. Score any earlier six-interval timer write, playable 1-2, and calibrated displayed finish independently in pinned FCEUX. Keep exhaustive output and unselected movies under `local/experiments/E216/`.

## Result

The movement check matched all 114 saved FCEUX updates. The search completed 3,001,306 modeled input transitions, with a peak of 47,593 distinct poses after 1057. Neither resource limit was reached, and no retained path encountered the excluded brick terrain. Eighteen poses remained after 1073. After 1074 the position bound eliminated the last of them.

From the saved 1048 starting state, ordinary pipe and floor movement cannot reach X2669.5625 on 1086 in this model. The result holds even when the final grounded state and speed requirement are removed. The test rules out the additional half pixel through this departure for the stated foot-overlap setup. It leaves approaches with different pole contacts and earlier surface-return timing open. There was no qualifying input to replay or earlier split to measure. [Compact evidence](evidence.json)
