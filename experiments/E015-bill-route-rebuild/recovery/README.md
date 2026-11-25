# Rebuild the stalled cannon-contact continuation

Before trials: E014 `free-slot-stalled.fm2` reaches X3045.4375/Y138 at12202 after
a cannon side collision, then X3043.4375/Y144/state0 at12204. Its original suffix
misses that brief grounded state, falls and stalls. Retain the earlier h6 jump
and deliberately rebuild steering and a fresh ledge/wall jump.

The first finite family branches12199 and ends12280. Replace controller1 input
from12200 through12280 with continuous RB (or R), except the selected new A hold.
A starts12200–12212 inclusive and holds1–24 frames. Six steering modes: RB, R,
or RB with L+B or L+R+B for1/2 frames immediately before A, clipped to12200.
This is1872 tuples, split624 each plus a seed no-op in each batch (1875 entries).
All other controller/reset/movie input is retained. Use the shared harness
unchanged and E014's read-only slot/Bill observer. Screen for recovered Mario X,
slot1/cooldown, accepted lower Bill and survival, then adapt useful states.

Second family, defined before trials: branch12160/end12280 on the same seed.
Clear original A through12280 and replace the12168 hop with a jump starting
12166–12170, held4–9. Either one hold only, or release for1–4 frames and repress
A for1/3/6/12. Five steering policies: original until12200 thenRB; RB from12161;
original until12204 thenRB; RB from12200 except R12203; RB from12200 except
LR+B12201. This is2550 tuples, split640/640/640/630 plus no-op per part (2554).
This searches vertical ascent shape and new acceleration jointly instead of
retaining the old failing suffix. A release/repress is controller input, not
an assumed extra jump; its effect must be observed.

Third family, defined before trials: prepare each12166/12167 mask independently
from neutral,B,R,RB,L,LB,LR,LRB. Start A12168 held6/7/8, coupled with original
steering until12200 thenRB, original until12204 thenRB, or RBfrom12200 except
R12203. Also start A12167/12169 held6/7 with the first/third late policies.
Clear other A in12161–12280. This is1088 tuples, split544 plus no-op each (1090),
branch12160/end12280. The goal is changing ground-facing before the approach
jump and then rebuilding running rather than inheriting a long walking suffix.

Fourth family, adaptive composition before trials: select up to10 facing-family
prefixes with slot1 empty and MarioX≥3043 at12223, ranked by X, deduplicated on
all observed12199 checkpoint fields. Exact selected source hashes are in
`composed-sources.json`. Keep their inputs through12199, rebuild RB from12200,
then LR+B for1/2 frames before fresh A12204–12208 held1/3/6. This tests whether
the newly gained approach fraction combines with the recovered ledge jump.
The full finite input grid is committed in `composed.json`; no source movie
outside that config is required to reproduce this batch on the pinned E014 seed.

## Measured progress and remaining constraint

All eleven batches and observer replays passed controls:6559 explicit entries.
No accepted rightward lower Bill precedes12225. The broad A-shaping and facing
families do not independently free slot1 at a useful Mario position; their
improved fractions do not compose with this ledge jump in the tested271-entry
follow-up. See `run-summary.json` for distinct movie counts and provenance.

The first family does repair the original stalled route. Holding LR+B12204–12205,
then starting a fresh A pulse12206 and running RB, leaves Mario atX3054 at12223,
**11.0625 pixels ahead of the stalled seed**, with slot1 empty and cannon3 timer0.
This still falls43 pixels short of rightward acceptance, and the timer0 is an
after-frame value rather than evidence it was0 at the cannon-selection instruction.

`candidates/ledge-recovered-slot0.fm2` holds that new A for1 frame. It lands atop
the cannon and successfully assigns the final paratroopa to **slot0 at12230**,
leaving1 free. Slot1 then allocates the lower Bill12232 while Mario isX3070;
the shot is rejected12233. Mario reachesX3088.0625 by12240 (raw speed39), and
X3170.4375 by12280. This is a recovered movement/slot setup, not an earlier shot.
The neighboring2-frame A case also routes the paratroopa to0.

`candidates/ledge-recovered-distance.fm2` holds A for5 frames and reaches a
slightly farther X3170.9375 by12280, but loads the paratroopa into slot1 at12229.
Retain both because the best local distance and useful slot assignment differ.
The original failed suffix had Mario nearX3042 through this period. Neither
selected movie has been tested for8-3 readiness by this sub-arm; later input
must be rebuilt and any successful route independently checked in FCEUX.

The code explains one acceleration limit: the recovered12206 jump starts with
low `Player_XSpeedAbsolute`, so `X_Physics` selects air max speed24 until landing,
where continued RB restores the run limit. Ground-facing preparation changes
friction but does not teleport Mario or restore the lost speed instantaneously.
The low one-frame jump lands sooner than longer holds and gains a different
paratroopa assignment. Fresh A begins a jump only in the brief grounded state;
A release/repress while airborne does not create a second jump.

## Reproduce

Use fresh paths from the repository root; full traces/movies stay ignored local.

```sh
python3 experiments/E015-bill-route-rebuild/recovery/generate.py --part 0 --out local/experiments/E015/recovery-repro-ledge.json
python3 scripts/try_inputs.py --movie experiments/E014-slot-release/candidates/free-slot-stalled.fm2 --config local/experiments/E015/recovery-repro-ledge.json --out local/experiments/E015/recovery-repro-ledge --timeout 180
python3 experiments/E014-slot-release/observe.py --run local/experiments/E015/recovery-repro-ledge --out local/experiments/E015/recovery-repro-ledge-observed
```

Repeat `generate.py` parts0–2, `shape.py` parts0–3 and `facing.py` parts0–1 using
the same seed/harness/observer. The composed fourth family uses `composed.json`
directly. `summarize.py` rebuilds committed compact evidence from the original
named local runs. Checkpoints/accepted or rejected Bill events for retained
movies are in `selected-checkpoints.csv` and `selected-bill-events.csv`.

Fifth family, ground preparation follow-up defined before trials: fresh A starts
12205–12208, held1/2/4. Set each of the two immediately preceding frames
independently to neutral,B,R,RB,L,LB,LR,LRB; otherwise continuousRB12200–12280.
This is768 tuples plus no-op (769), branch12199/end12280. It specifically tests
whether a ground running refresh and changed facing can combine with the ledge
jump, beyond the first family's symmetric L/LR preparations.
Source constraint: jumping sets `Player_State=1` before `X_Physics`. Its airborne
path chooses the run cap only if `Player_XSpeedAbsolute>=25`; refreshing
`RunningTimer` by itself does not override that airborne branch. The brief
grounded state is observed after12204, so12205 is the next grounded input.


The fifth family adds769 entries without improving the retained X3054 recovery.
A detailed read-only replay of four already tested cases confirms the exact
cadence (`physics-checkpoints.csv`, manifest in `run-summary.json`):

| Input sequence | Observed outcome |
| --- | --- |
| RB12204, freshA12205 | Jump begins with absolute speed0 and air cap24; no ground running refresh |
| RB12205, freshA12206 | GroundRB refreshes RunningTimer10 and cap40 on12205, but Mario falls off the brief ledge; A12206 cannot jump and air cap returns24 while timer is still9 |
| LR+B12204, RB12205, freshA12206 | Mario stays grounded through12205 but prior moving direction2 prevents that RB from satisfying the run-direction comparison; slower retained recovery |
| LR+B12204–12205, freshA12206 | Facing3 gives the existing stronger friction after the direction changes; best X3054 remains tied |

Thus running-timer refresh alone does not fix this recovery. Retaining the brief
grounded position and preparing facing are coupled. This local result does not
exclude pairing the recovered slot0 route with a separately faster prefix.
The physics replay is an observation of existing inputs, not four extra trials.
Reproduce it with `physics_probe.py --run local/experiments/E015/recovery-ground-001
--out local/experiments/E015/recovery-repro-physics` (one command, fresh output).
