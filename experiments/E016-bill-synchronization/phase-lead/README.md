# Repair the lower Bullet Bill half-pixel lead

The existing E013 half-pixel lead now has a complete, independently replayed
continuation. `candidates/phase-lead-complete.fm2` keeps the Bullet Bill ending
skip, finishes with clock **338 and no fireworks**, and reaches 8-3 at **13122**,
tying R000. The repaired Bill stomp is 12473 and direct pole engine 5 is 12477,
two frames later than R000. No earlier 8-3 boundary was found in **966 explicit
entries / 816 distinct movie hashes / 7 batches**. This is a usable alternate
setup, not a faster record. Pinned FCEUX also completes the entire game at calibrated frame **17868**,
matching R000; the axe handler is 17867. No record promotion.

## Why repair this seed?

Parent: E013 `candidates/lower-phase-lead.fm2`, SHA256
`c2717ef15042b06cb8110b8d3f49e70f16cb250a7ac0f8057bdad803e68fd364`.
Its only change from R000 adds Left to A at 12168. The Bill inherits a different
horizontal fraction when its enemy slot is reused. That produces a persistent
**0.5-pixel position lead**, not greater speed: the new Bill is X3058.0 at 12225,
versus R000's X3057.5. The moving fraction alternates between 0 and 128; it is
incorrect to describe the airborne fraction as permanently 128.

The original phase seed falls below the playfield at 12333. Mario loses 2.1875
pixels by 12223; paratroopa demotion moves 12273→12275 and initial grounding
12287→12288. Consequently the original LR12288 happens in the air, preserving
speed 40 instead of selecting grounded speed 24/facing 3. The old jump suffix
then misses each narrow staircase footing.

Source facts used: `X_Physics` distinguishes airborne and grounded speed caps;
`ImposeFriction` updates `$0705` fractional acceleration before applying the
integer cap. A requires a fresh press while grounded. `PlayerBGCollision` can
turn a small horizontal difference into a side collision that zeros speed.
These are separate from `$0400`, the position subpixel. The source remains the
pinned, unmodified `external/smb1-disassembly/src/prg.asm`.

## Finite search and successive repairs

All families were defined before their batches, under E016's committed plan.
Every candidate ran to frame 13400 with the complete 8-3 readiness target:
world 7, level 2, mode 1, task 3, engine 8, area type 1, area pointer 33,
entrance page 8. Inputs only; unrestricted opposite directions allowed; no RAM,
ROM, emulator, or shared-harness changes. The initial allocation was 2500;
this arm stopped at 966 after obtaining a verified tie.

| Family / generator | Finite parameters | Entries | Result |
|---|---|---:|---|
| `generate.py` | Phase parent, branch 12269. Optional Right12274; LR start 12288–90, length 1–2; Left start 12289–93 through 12303; first jump 12317–20, Right+A held 6. Clear old 12288–12303 before applying LR/Left. | 240 + no-op | First footing restored 12319 at X3261.75/Y192. |
| `tail.py` | First-floor parent, branch 12319. A12320 held 4–8; tail reads R000 frame f−shift, shift 0–4 from 12326; Right before that. Clear old A through 12331. | 25 + no-op | `tail-h6-s1` grounds 12341 at X3283.0625/Y160; old A fires before landing. |
| `second_jump.py` | Second-floor parent, branch 12340. Release A with Left12341; fresh A12342–44 held 8–12; tail shift 2/3/4. | 45 + no-op | Third-footing parents ground 12363 or 12364 at X3261.8125/Y112. |
| `third_jump.py` | Two third-floor parents, encoded from branch 12269. Fresh Right+A immediately after ground, held 4–8; tail shift 2/3/4; clear inherited A through 12377. | 30 + two parent controls + phase no-op | Jump works, but Mario is about one pixel short of the fourth footing. |
| `fourth_floor.py` | Same parents, holds 5–8, shifts 2/3/4. Add Right at neutral 12372+shift; each of four neutrals 12379+shift…12382+shift; or continuously from takeoff through 12385. | 144 + no-op | Fourth footing 12385, top staircase 12399. An intervening side collision still destroys acceleration. |
| `top_accel.py` | Top-floor parent, branch 12385. Fourth-jump A12386 held 1–4; steering pulse 12388–95, length 1–2, Right/Left/neutral/Right+B, preserving A. | 256 + no-op | Holding A four frames avoids the side collision and completes the Bill skip at readiness 13122. |
| `final_departure.py` | Completed parent and extra-Right12392 parent, branch 12385. Final A starts 12413–21, holds 1–6; preserve existing steering or translate R000 tail relative to its A12417. Clear inherited A12411–34 and force Right at takeoff. | 216 + two parent controls | No earlier boundary. Earliest direct engine5 at 12474 loses castle-walk skip and reaches 13248. |

The key late repair was vertical as well as horizontal. With the old two-frame
fourth-jump hold, Mario crossed X3283 at Y57 on 12392 and hit the stair side;
R000 remained at X3282.9375 at the corresponding height. Four frames of A keeps
Mario high enough to pass, preserving acceleration. This was more useful than
repeatedly retiming the final jump on a stalled approach.

## Evidence and reproduction

Selected completed movie SHA256:
`964574a86054eb7550d05fcd41224f9abecdd2a8db33b1915a40d1fc043ced53`.
Pinned FCEUX replay from the original movie start independently confirms lower
flight 12225, Bill defeat 12473, direct engine5 12477 at Y165/clock338,
fireworks sentinel 255, no ordinary castle walk, and correct 8-3 at 13122.
The trace is local `fceux-phase-lead-001/trace.csv`, SHA256
`3455c8010753309f9a1e099c5de0c8187a6b8cc7e4b6213516283f55b431660c`.

The root archived independent [section and full-run validation](../verification/phase-validation.json),
[section states](../verification/phase-checkpoints.csv),
[Bill position comparison](../verification/phase-comparison.csv), and
[full-run events](../verification/phase-full-events.csv). The Bill comparison is
exactly +0.5 pixels on every frame 12400–12470. Full replay reaches underwater
8-4 at 16719, axe handler 17867, displayed endpoint 17868, and late ending
18757; the root visually checked the calibrated display transition.

`run-summary.json` records exact run/config/tool/movie/observer hashes and the
independent section manifest. `screening.csv` includes every explicit entry;
`selected-checkpoints.csv` preserves the useful intermediate and completed
states; `physics-checkpoints.csv` records the exact grounding and acceleration
observations. `candidates/` retains the input-only intermediate movies needed
by the generators, including failed partial parents clearly named as such.
No intermediate footing is claimed as a completed run.

Example final-family reproduction, using fresh local output names:

```sh
python3 experiments/E016-bill-synchronization/phase-lead/final_departure.py --out local/experiments/E016/phase-final-replay.json
python3 scripts/try_inputs.py --config local/experiments/E016/phase-final-replay.json --movie experiments/E016-bill-synchronization/phase-lead/candidates/phase-lead-complete.fm2 --out local/experiments/E016/phase-final-replay
```

The experiment-local observer only reads RAM and replays controller inputs.
Every batch passes exact no-op movie/RAM equality and repeated-baseline
summary/checkpoint/event/RAM restoration. Full-start read-only physics probes
reuse E015's unchanged `fast-continuation/probe.py`. The summarizer checks all
retained hashes and confirms the shared harness remains unchanged. Observer
spawn fields can be blank when a Bill already existed at the branch point;
the original-start FCEUX evidence determines the actual firing frame.

The result does not establish that further phase or slot manipulation cannot
improve the run. It establishes a reusable phase-lead continuation, and shows
that direct engine5 alone is insufficient: the castle-walk skip and actual
next-level boundary must also survive.
