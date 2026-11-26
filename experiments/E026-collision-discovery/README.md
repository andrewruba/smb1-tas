# E026 — Collision-order discovery across two underground contacts

## Completed result

**No verified next-section or full-run timing gain.** Completed 407 explicit
entries: 183 initial discovery entries and 224 conditional followups. These
contain 392 distinct full movies and 11 explicit inherited controls. The 11
native jobs also ran 22 automatic restoration controls. Unchanged per-frame
observation repeated all 407 entries with another 22 automatic controls.

Three original-start pinned-FCEUX replays reproduce the retained mechanisms:

| Retained behavior | Independently matched native window | Result |
| --- | --- | --- |
| `priornone-j6767-h2-inherit.fm2` | 79 frames × 27 common fields | Coin collection at6785 skips remaining foot/side checks and keeps speed40; the collision occurs6786. Instruction counters independently confirm the omission. |
| `clip-surviving-release.fm2` | 76 frames × 27 common fields | Repaired1-2 passage, with camera separation4.375px greater but endpointX1.625px behind R000. |
| `foothold-top-passage.fm2` | 79 frames × 27 common fields | A new Y160 foothold accepts a high-profile jump and reaches the upper Y112 passage. |

The final native-only improvement, `foothold-early-right.fm2`, uses earlier Right
and ends at6843 with X555.9375/Y112/speed40, camera436, separation119.9375.
That is21.3125px ahead of R000 locally, but3px behind E017 and13px below E017's
camera separation132.9375. It also falls below E008's retained132px setup gate.
The best speed and offset now occur in the same candidate, but neither closes
that gap. This candidate is distinct from the FCEUX-replayed passage above.
No complete4-2 continuation or promotion is claimed for either one.

The useful finding is a repeatable route to a higher contact state. The measured
limit is the remaining camera-separation deficit. Retain this mechanism and the
slower camera states for a future setup change; do not expand this tested family
without a new source- or observation-supported reason.

The definitions below preserve the before-trial scope and staged decisions.

## Defined before input trials

Parent record R000, original movie
`movies/reference/happylee-smb-warps-1715M.fm2`, SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
The user authorized another discovery pass across mechanics and slowdown spots.
This arm changes collision geometry and jump cadence at two sites, preserving
temporarily slower states and observed unusual behavior for bounded followup.

Initial allowance is at most192 explicit entries. This definition uses164:
73 coin/contact entries and91 exit-clip entries, including one inherited control
in each. Up to512 followup entries require an observed surviving mechanism and
a separately written, root-reviewed finite family before execution. Unchanged
observations and automatic restoration controls are counted separately.
There is no adaptive beam or gameplay RAM/ROM/register editing.

Read the required project workflow, scoring, setup, code/acceleration and E006
hypotheses, plus E008/E011/E012/E017/E019/E025 results before defining these
families. `generate.py` validates all masks using the unchanged shared harness,
pins every output FM2 hash in `plan.json`, and checks exact regeneration by default.

## A: Move the preceding 4-2 ceiling hop

E025's short jumps all contacted the wall at6785 before collecting the corner
coin. Its earliest fresh jump was6770 because the fixed prior hop landed6769.
The closest trajectory was only three pixels above the foot-coin threshold.
This family changes that earlier hop instead of repeating E025's fixed prefix.

Branch after6764; horizon6843. The independently observed R000 seed is world3,
level1, engine8, grounded, X417.5625/Y176, speed40, force32, facing2, camera305.
The live coin is at world X464/Y192, beside the brick column atX480. The prior
head bump sets positive Y speed and lands four frames after launch. The existing
6766 hop and its later6769 landing are not retained as requirements.

Use73 entries: inherited no-op, then eight prior/main-jump pairs × holds1/2/4 ×
three horizontal preparations. Pairs are: omit prior hop with main jump6767–6771;
or prior hop6765 with main jump6769–6771. Clear A only during6765–6774, insert the
selected one-frame prior pulse if present, and the chosen main A hold. Preserve
all other bits except the defined preparation:

- `inherit`: preserve original non-A bits.
- `rb`: RB from6765 through main-jump−1.
- `lrb`: the same RB preparation, but LRB on main-jump−1.

Apply A after preparation, so overlapping prior-hop A is preserved. Resume the
original inputs from6775. Original reset, controller2 and all unrelated rows stay
intact. This includes grounded speed/facing controls; successful early launch,
coin timing and later survival remain emulator questions.

Source facts: `PlayerBGCollision` checks head, then left/right foot, then sides
(`prg.asm:11149–11281`). Head/foot coin handling jumps to `HandleCoinMetatile`
(11339–11342) and omits subsequent checks for that collection frame. The effect
lasts one collection, not a persistent collision-disable flag. Small-player
feet sample Y+32 and side probes Y+24 (`12295–12308`). A skipped collision is
useful only if speed/displacement or a new contact state survives afterwards.

Score first coin disappearance versus first side-timer reset; signed speed,
position/subpixel, Y/vertical phase, grounding, facing/moving direction, collision
bits, repeated ejections and camera separation. Preserve actual odd trajectories
even if the original later inputs fail. At6843 compare R000 X534.625/camera402 and
E017 X558.9375/camera426, both speed40. A local contact improvement is not yet a
route gain: eventual targets remain valid wrong-warp readiness before7238 and
correct playable8-1 before7933, including setup and downstream interval phase.

## B: Alter head-bonk and walljump cadence in 1-2

E011 changed the earlier3509 jump and shifted the two late3579/3583 pulses
together. E017 changed force preparation and post-clip recovery. This family
instead changes the3560 second walljump and supplies a new repeated fresh-A
cadence through the interior clip, while preserving the horizontal approach.

Branch after3559; horizon3635. The independently observed R000 seed is world0,
level1, engine8, grounded atX2647.4375/Y96, speed40, force76, facing2, camera2533.
Baseline side contact3571 zeroes speed; it then creates grounded states at3578
and3582. Their next fresh jumps hit the ceiling, resume descending, and repeatedly
alternate one-pixel forward ejection with landing-associated backward correction.

Use91 entries: inherited no-op plus starts3560/3561/3562 × holds1/2/3/4/6 ×
fresh-A periods2/3/4 × phases0/1. Clear inherited A during3560–3589, insert the
chosen second jump, then one-frame A pulses starting3574+phase and repeating
every selected period through3589. Other controller bits are preserved exactly;
resume the entire original suffix from3590. Pulses that arrive airborne are
valid negative controls, not assumed jumps. No A holds overlap this later train.

Source facts: fresh A starts a land jump only when the pre-movement state is
grounded (`4910–4933`). Head collision can terminate upward motion before foot
checks. Descending foot contact with low Y nibble below5 grounds Mario; larger
nibbles call `ImpedePlayerMove` using moving direction (`11180–11233`). That
routine can clear speed, retain subpixel/force, and eject by one pixel
(`11547–11589`). The proposed cadence may alter which branch follows the next
head bump or omit a backward correction; this is a hypothesis, not a known gain.

Observe grounded frames, fresh-jump acceptance, signed speed, head-bump-like
vertical reversals, ±1 corrections, position changes larger than ordinary motion,
collision timers/bits and camera separation. Screen time to regain the far side
and speed40 plus the3635 exit state. Preserve unexplained viable states even if
slower. Correct4-1 readiness before3981 is the later timing objective; pipe contact
or changed X alone is insufficient. Full finish is the calibrated17868 reference.

## Execution and evidence

Root commits this exact plan/configuration before releasing input trials.
Pinned nesl and verified PRG0 ROM are unchanged; hashes are recorded by the shared
harness. Complete emulator savestates are restored, while CPU RAM snapshots are
diagnostics only. The per-frame experiment observer extends E018's read-only
observer with coin, vertical-phase and collision watches that the bounded
harness's terminal-only report does not supply. It replays the exact completed
movies at their original horizons and verifies full baseline trace/RAM repeat.

```sh
python3 experiments/E026-collision-discovery/generate.py
python3 scripts/try_inputs.py --config experiments/E026-collision-discovery/configs/coin.json --out local/experiments/E026/coin-001 --timeout 180
python3 experiments/E026-collision-discovery/observe.py --run local/experiments/E026/coin-001 --out local/experiments/E026/coin-observed-001
python3 scripts/try_inputs.py --config experiments/E026-collision-discovery/configs/clip.json --out local/experiments/E026/clip-001 --timeout 180
python3 experiments/E026-collision-discovery/observe.py --run local/experiments/E026/clip-001 --out local/experiments/E026/clip-observed-001
```

Selected mechanisms require root-serialized original-start FCEUX replay.
Full dumps and images remain in ignored `local/experiments/E026/`; compact
findings, selected original-start FM2s and exact bounds are retained here.
No full-run timing, record promotion or global exclusion is claimed at definition.

## Initial findings and exact followup definition

The initial164 entries were committed at `e44c978` before execution. Both harness
jobs and their unchanged-input observation passes completed with restoration
controls. All162 changed movies fail to preserve the original late continuation;
that alone does not close their newly observed contact states.

**Actual new coin state:** `priornone-j6767-h2-inherit` collects the corner coin
on6785 at X468.8125/Y162 with speed40, collision bits255 and side timer0. R000
has already lost speed on that frame. The first speed-reset collision moves to
6786. The coin early-return path still needs instruction-level confirmation.
Two additional retained seeds collect on6785 with speed40: `j6768-h4` atX468.4375/Y163,
and `j6769-h1` atX467.875/Y161. Their full original-start input hashes are pinned
in `followup-plan.json` and the original `plan.json`.

The inherited Left pulse6786 no longer runs after a speed reset: Mario is still
moving right, so it fails to turn the moving direction before collision zeroes
speed. Neutral frames then eject left and strand the route outside the wall.
Retiming that reversal is a specific recovery hypothesis. The new seeds also
first reach grounded state on6789, three frames before R000, requiring new
fresh-A timing instead of retaining6793/6797.

**Actual new clip phase:** `j3560-h4-p4-phase0` grounds at3577/3581/3585, one frame
earlier than R000's first two contacts, with a different embedded X. Its third
fresh pulse3586 works, but the inherited LR train changes moving direction on
3588 and the subsequent inputs eject Mario left. A bounded release repair is
justified by that measured contact sequence, without a runtime-gain claim.

Define124 followup entries, using the unchanged shared harness and observer:

- **99 coin recoveries:** three retained coin parents, each branching6785 and
  ending6843, with one inherited no-op plus32 combinations. Replace6786–6810
  with neutral; insert one Left at6787 or6788; fresh-A pulse train starts6790 or6791,
  hold1 or2, repeats three times with stride4 or5; insert one LR release6801 or6803,
  then RB through6810. Apply A after directional overlays. Resume the retained
  parent from6811. These are exact complete masks, not adaptive state writes.
- **25 clip recoveries:** retained clip parent, branch3585/end3635, one no-op plus
  A3586 held1 or2 × LR release3588–3593 × LR duration1 or2. Replace3586–3605 with
  neutral, that A pulse, then the LR interval and RB until3605. Resume the parent
  afterwards. This changes the observed final-cycle release, not the early seed.

`followup.py` creates and verifies the four exact configs and all full-movie
hashes. These124 entries use the conditional512 allowance; the initial164/192
count is unchanged. Root must commit/release this definition before execution.
Score coin collision timing, signed direction, first successful release past
the wall, camera separation and recovery speed, then the same local exit
horizons. Any useful surviving state can earn a separately bounded whole-route
continuation, even if the unchanged later movie stalls. A local lead over R000
must also be compared with the faster retained E017 setup before claiming a
new best. Negative outcomes remain useful mechanism limits.

Root-serialized original-start confirmation of the first coin seed uses the
unchanged E025 read-only coin/castle worker; the new driver only chooses movie
and horizon, pins all hashes and uses no savestate:

```sh
python3 experiments/E026-collision-discovery/verify.py --movie experiments/E026-collision-discovery/candidates/priornone-j6767-h2-inherit.fm2 --end 6843 --out local/experiments/E026/fceux-coin-first-001
```

## Recovery findings and remaining initial alignment pilot

The124 recovery entries were committed at `63d72a3` and completed with their
controls. Retiming Left does flip the coin seeds' moving direction after the
speed reset. It exposes the next limit: the best first grounded contact is
6789/X471.25. The next fresh jump's head sample at X+8 still misses the brick
column starting480, so that jump rises freely and side checks eject Mario left.
The desired head-bonk cycle needs at least X472 at that contact, not just an
earlier grounded frame. All99 tested coin recoveries remain trapped by6843.

The25 clip releases restore traversal in several cases. The retained
`clip-surviving-release.fm2` uses A3586 for1 frame, LR3589 for1, then RB through3605.
At3635 it is X2755.8125, speed40, camera2623:1.625 pixels behind R000, but with
4.375 pixels more camera separation. This is a surviving changed setup, not a
timing improvement. Its later inherited route has not been scored.

Original-start FCEUX confirms the first coin seed:79 frames match27 common and
aliased native fields. At6785 the left foot samples coinC2 at(471,194), while
the right foot and both right-side samples contain brick52. The post-collection
foot, side, landing and impediment counters all remain zero. This establishes
the skipped collision directly; the speed40/no-side-timer observation is not
inferred solely from a disappearing coin byte.

Use19 of the28 remaining initial entries to target the measured subpixel gap.
Parent R000, branch6764/end6843. Omit the prior hop, clear A6765–6774, choose main
jump6767/6768/6769 and hold2/3. Independently choose one RB preparation at6765,
one at6766, or no replacement; preserve all other non-A input. Apply the main
A hold last. This is18 combinations plus an inherited no-op. The three no-prep
hold2 movies deliberately repeat earlier phase controls, and all19 entries count.
`phase.py` pins the exact masks and output hashes in `phase-plan.json`.

The new hold3 and one-frame preparation target coin collection before side
collision while putting the subsequent grounded contact atX472 or farther.
The former sustained-RB policy reached the wall before the coin; the former
inherited preparation reached the coin in time but landed too far left. No
success is assumed from arithmetic alone. If a new reachable seed passes, a
separately defined focused recovery can use the conditional allowance; otherwise
retain the verified one-frame omission and its measured geometry limit.

Root must commit/release this exact supplement before execution. Initial total
will be183/192, conditional count remains124/512; no new whole-route continuation
is authorized by this definition.

## New higher foothold:50 defined walljump tests

The19 alignment entries were committed at `4c7c919` and completed with controls.
They did not produce the planned low-floor X472 state, but hold3 reveals a
different state: coin collection at Y160 skips foot landing, then the next frame
grounds Mario on the brick's top at Y160,16 pixels above the previous floor.

Two retained observed seeds:

| Parent | Grounded after | X | Y | Actual speed | Cached absolute speed | Facing |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `j6767-h3-rb6765` |6785|469.0625|160|0|40|1|
| `j6768-h3-rbnone` |6786|469.8125|160|0|38|2|

Both have collision bits254 and side timer16. The cached high speed is read
when choosing a fresh jump's vertical profile before the next friction update
(`prg.asm:4922–4970`). The observed grounded state supports an immediate fresh-A
hypothesis; accepted jump and useful ascent are not assumed until replayed.
Pressing Left for one frame may keep the subsequent right-side collision from
ejecting a left-moving Mario, while neutral departure may retain longer camera
suppression from repeated ejections. Their setup costs and camera offsets differ.

Define50 conditional entries: each seed has one no-op plus A holds4/8/16 ×
departure neutral/Left × delay6/8/10/12 before Right. Branch at its grounded
frame above; end6843. Replace all remaining input through6843 with neutral until
Right starts on fresh-jump-frame+delay, then RB. Add Left only on the fresh jump
frame for that departure; overlay A for its hold. Resume the parent from6844.
`ledge.py` pins both exact25-entry configs and all movies in `ledge-plan.json`.

Observe accepted fresh jump, head/side contact sequence, highest useful Y,
actual landing on the upper structure, speed recovery, camera separation and
exit X. Compare the complete6843 state against R000 and E017. A fast traversal
with insufficient camera offset is not a valid wrong-warp improvement. Preserve
both useful states and limits; only an actually competitive surviving setup earns
a separate complete4-2 continuation. These50 entries use the conditional allowance
(124→174 of512); initial count stays183 of192. Root commits/releases first.


## Higher foothold result and final 50-entry gate

The 50-entry ledge family was committed at `a385106` and completed with controls.
All 48 changed entries accept the fresh jump: first-frame Y155, state1, signed
vertical speed-5, vertical force40. The 32 entries with A hold8 or16 land on the
upper structure at Y112; hold4 falls short. This is a controller-reachable upper
passage, not merely a source-derived jump possibility.

The fastest retained passage, `candidates/foothold-top-passage.fm2`, uses the second
seed and `h8-neutral-r8`. At6843 it has X552.4375/Y112/speed40, camera438 and
separation114.4375. That is17.8125px ahead of R000 locally, but6.5px behind E017
and18.5px short of its camera separation. `foothold-larger-offset.fm2` uses
`h16-neutral-r6`: X548, camera429, separation119. No tested state combines E017's
progress with its separation132.9375, so no wrong-warp or run-time gain is claimed.

The second seed's Right at6793 produces another side contact at6794, resetting
side timer16; Right at6795 avoids it. Earlier input trades acceleration against
camera suppression. The first grid left delays0..5 and the shortest top-clearing
A holds untested, which provides a specific finite final gate.

Define 50 conditional entries using both observed Y160 seeds and the same full
state branches6785/6786: one no-op plus A holds6/7/8 × Right delays0..7. Neutral
until fresh-jump-frame+delay, RB thereafter through6843; A overlays its hold.
Resume the parent from6844. `early.py` and `early-plan.json` pin both exact configs,
parent and candidate hashes. The no-op and h8/delay6 repeat the prior ledge grid;
all four repetitions count toward50. Score accepted jump, top landing, contact
refresh, signed speed, X and camera separation together. Stop unless a surviving
state approaches E017 closely enough on both progress and separation to justify
one separately defined full4-2 continuation. Root must commit/release before run.
Conditional allocation after execution would224/512, initial remains183/192.

The surviving1-2 clip also completed original-start FCEUX replay through3635:
76 frames ×27 common fields match native evidence. `catalog_clip.py` verifies
movie/output hashes and that match, archiving `evidence/clip-fceux-summary.json`.
Its endpoint is1.625px behind R000, with camera separation4.375px greater; no
next-section or full-run timing is established.


## Final gate outcome and frozen audit

The earlier-Right50 definition was committed at `9240d9c` before execution.
Both25-entry jobs and unchanged observers completed with exact controls.47 of48
changed entries reached the upper structure. The best, second seed `h8-r4`, also
has the greatest surviving camera separation among all100 foothold entries:
X555.9375, camera436, separation119.9375 at6843. Right delays0..3 converge to the
same later state within each seed/hold, showing that those early wall contacts
erase their acceleration differences. Delaying Right until jump+4 avoids that
loss; subsequent delays cost progress or camera separation. This is a bounded
result for the defined trajectories, not proof that all foothold routes fail.

`candidates/foothold-early-right.fm2` is the final native-only best; its SHA256 is
`1bf1e91397203bd158dbce04097dd596fe462e9e91085be745127dfe1d67e3a9`.
The distinct FCEUX-selected `foothold-top-passage.fm2` reproduces79 native frames
×27 common fields. The complete FCEUX movie begins at frame1 and runs to6843;
accepted jump is identified by the before/after RAM and movement, not a jump-entry
instruction hook. No memory edits, altered ROM, or artificial gameplay states
were used. Native trial savestates only restore original-movie-derived branches.

Final counts:407 explicit entries,392 distinct full movies,11 explicit no-ops,
22 automatic native controls,407 unchanged observation entries and22 automatic
observer controls. Three original-start FCEUX replays cover the selected windows
with79/76/79 matching frames, respectively, each across27 common fields. Counts
include every repeated movie and control entry; local full logs remain ignored.

Run the frozen checks from the repository root:

```sh
python3 experiments/E026-collision-discovery/generate.py
python3 experiments/E026-collision-discovery/followup.py
python3 experiments/E026-collision-discovery/phase.py
python3 experiments/E026-collision-discovery/ledge.py
python3 experiments/E026-collision-discovery/early.py
python3 experiments/E026-collision-discovery/catalog_initial.py
python3 experiments/E026-collision-discovery/catalog_recovery.py
python3 experiments/E026-collision-discovery/catalog_clip.py
python3 experiments/E026-collision-discovery/catalog_foothold.py
```

Generators validate exact pretrial configs and FM2 identities. Catalogs verify
output hashes, full terminal RAM against harness output, repeated controls,
selected checkpoints and independent replay comparisons. Their small evidence
is committed under `evidence/`; exhaustive logs are under `local/experiments/E026/`.
No new timing record is created. Experiment status is `no_gain` while preserving
verified collision-order, higher-contact and camera-offset mechanics.
