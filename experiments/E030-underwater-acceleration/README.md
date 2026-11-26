# E030 — Underwater startup acceleration and complete continuation

**Completed result: no gain in 101 bounded entries.** No tested initial water
segment has a positive same-frame X lead over R000. Three changed movies and
two baseline-input entries reach the internal axe at 17867; the other 96 do not
reach it by 17950. The selected changed early-stroke movie independently completes
in original-start FCEUX at the calibrated displayed frame 17868, matching R000.

## Hypothesis and objective

User-authorized controller-only investigation of the 8-4 underwater entrance.
R000 remains the benchmark: water ready 16719, final room ready 17589, internal
axe 17867 and calibrated displayed finish 17868. Gameplay inputs alone may change;
opposite directions are preserved. No memory, register or ROM edits.

The verified source selects water-ground horizontal cap 16 and swimming cap 24
(`prg.asm:4870–4874,4991–5020`). Facing/moving-direction mismatch doubles friction,
but swimming still calls the animation/skid routine and updates facing
(`4770–4778,5058–5089`). Below cached absolute speed 11, a mismatched saved direction
can clear speed and fractional force. Grounded Down plus horizontal input clears
effective directions before jump/physics, while saved input still reaches skid
logic (`4357–4398`). These are code facts, not demonstrated improvements.

The existing original-start E025 trace has water readiness 16719 at X 56/Y 144,
speed 0, facing 1. Baseline LR 16720, Right 16721–16736, LR 16737–16741 reaches ground
cap 16 on 16741. First stroke 16742 is already timed for the first subsequent
acceleration above that cap; maximum speed 24 first occurs at 16748. Early A alone is not
assumed faster. The initial hypothesis tests startup direction/force and stroke
phase together, including filter controls. Changed height may improve later
clearance even when horizontal acceleration ties.

Primary payoff is the calibrated full finish, not reaching the speed cap early.
The first final-room control predicate is world 7/level 3/mode 1/task 3/engine 8,
area type 3, pointer 229, entrance 1 (baseline 17589). A local surviving lead earns
a separately defined bounded swim/exit repair if the inherited continuation fails.
Any earlier finish must replay from original reset in pinned FCEUX and preserve
the calibrated displayed axe event and eventual ending before record promotion.

## Reproduction and exact initial bounds

Parent: `movies/reference/happylee-smb-warps-1715M.fm2`, SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
Branch after 16719, common horizon 17950. First editable row 16720. This includes
the full inherited water and final-room continuations, allowing direct screening
at the axe. The initial ceiling is 192 explicit entries; this family uses 101.
Up to 512 conditional entries require a concrete observed state and exact separate
pretrial definition/commit. Controls and repeated histories/horizons count.

`generate.py` pins 101 entries:

- One unchanged parent control.
- 96 startup/stroke policies: first input at 16720 is Right or LR; Right afterward
  until sustained LR begins at 16735/16736/16737/16738. LR continues through 16748,
  then neutral through 16801. Overlay an eight-frame A hold beginning at 16720,
  16730, 16736, 16737, 16738, 16739, 16740, 16741, 16742, 16743, 16744 or 16746. Resume
  the original movie from 16802. This deliberately includes both sides of the
  observed safe skid threshold. LR / 16737 / stroke 16742 reproduces the parent;
  that repeated control is counted, not called a changed movie.
- Four filter controls retain the entire parent except row 16721, replaced with
  Down+Right, Down+Right+A, neutral or A-only. These isolate ground filtering,
  jumping and preservation of facing against their actual acceleration cost.

The 101 entries contain 100 distinct full movies (99 changed histories and two
parent-input entries). The generator checks this and records hashes. Two
automatic direct/restored controls are additional, as are unchanged diagnostic
re-observations. Exact finite definitions are committed before gameplay trials.

Use the pinned Japan/USA PRG0 ROM from `toolchain.json`, nesl revision/binary from
`docs/SETUP.md`, and the unchanged shared harness. All trials restore complete
emulator savestates and assign both controller masks on every frame. The local
observer is adapted from E026 because the shared terminal report omits the
per-frame facing/skid/swim/transition state needed to diagnose this hypothesis;
it replays exactly the completed configurations and original horizons, with
no new gameplay policies. It checks repeated baseline trace and terminal RAM.

```sh
python3 experiments/E030-underwater-acceleration/generate.py
python3 scripts/try_inputs.py --config experiments/E030-underwater-acceleration/startup.json --out local/experiments/E030/startup-001 --timeout 180
python3 experiments/E030-underwater-acceleration/observe.py --run local/experiments/E030/startup-001 --out local/experiments/E030/startup-observed-001
```

## Results and conclusion

The 101 configured entries completed with full-state restoration controls. They
contain 100 distinct full movies: 99 changed histories plus two instances of the
baseline history. The unchanged diagnostic observer repeated those 101 entries;
it is not another changed-input search. Both the harness and observer ran two
additional automatic direct/restored baseline controls. No conditional entries
were run. Every exact FM2 export and terminal 2048-byte RAM digest agrees between
the shared harness and experiment observer.

No compared normal-water state leads R000 in X at the same absolute frame. The
comparison stops when either movie leaves normal water control; later respawns
or different rooms are not treated as route progress. The minimum first speed 24
is 16748, the baseline frame. Earlier strokes can change vertical phase while
matching horizontal motion, but they do not produce faster startup in this
family. The unqualified observer `first24` field can include very late events;
the compact screening explicitly scopes this metric to the initial water segment
and separately reports whether it occurs by 16820.

### Why the baseline phase is effective

The baseline's first LR input produces facing 3, enabling doubled friction on
the following Right input. It then uses Right until cached speed 11, where a
sustained LR input no longer triggers the low-speed skid reset. Earlier LR
switches in this family lose speed and force. The baseline first stroke already
occurs when the next acceleration would exceed the grounded cap 16. Moving the
stroke earlier can select swimming cap 24 sooner, but does not make the actual
speed reach 24 sooner.

The four filter controls do not reveal a better startup. After row 16721,
Down+Right and neutral leave raw speed 0, while Down+Right+A and A-only retain
speed 1; R000 has speed 2. The subsequently inherited LR schedule is too early
for their lower speed and causes further skid loss. These are native control
observations, not independent FCEUX instruction replays of all four variants.

### Retained early stroke and floor-contact diagnosis

The selected [early-stroke-tie.fm2](candidates/early-stroke-tie.fm2) is
`first-lr-lr16737-a16741`, SHA256
`dac76d6c309cb0460948b1a37cbe56c2d4a6a3546d60226f97156a4ad17d0524`.
It moves the first eight-frame stroke one frame earlier and leaves the remaining
route inherited. Its complete movie is retained, not just a savestate or suffix.

| Checkpoint | R000 | Selected early stroke |
| --- | --- | --- |
| 16741 | Grounded, speed 16, Y 144 | Swimming, speed 16, Y 142 |
| 16748 | First speed 24 | First speed 24, identical X |
| 16800 | Swimming at Y 127 | Grounded at Y 128, identical X |
| 16801 | Speed 24 | Ground neutral friction reduces speed to 23; X loses 1/16 px |
| 16802 | Next inherited stroke, speed 24 | Next stroke restores 24; 1/16 px lag remains |
| 17415 | Side-pipe entry | Same entry frame, 1/16 px behind |
| 17589 | Final-room control | Same control frame and reset movement state |
| 17867 / 17868 | Internal axe / displayed finish | Same events, independently verified |

FCEUX hooks confirm that the 16741 stroke enters physics in swimming state and
selects cap 24 before movement, yet reaches actual speed 16 that frame. On 16801,
the floor contact has made Mario grounded; physics selects cap 16, neutral ground
friction reduces speed 24→23, and 16802's fresh stroke restores the swimming cap
and actual speed 24. The existing corridor has a raised floor, so shifting the
stroke changes contact phase, not just the sprite's animation. There is no
horizontal lead here to rescue by retiming the second stroke.

The other changed full ties are `first-lr-lr16738-a16741` and
`first-lr-lr16738-a16742`. Their exact movies remain reproducible from the pinned
config and hashes; only the selected one has independent finish verification.
Failure of the other 96 inherited continuations is not a proof that all their
vertical states are unusable. They do not supply a measured leading state or
earlier transition that justifies a larger repair family in this experiment.

### Independent replay and evidence

Two original-start pinned-FCEUX 2.8.0 replays use PAL 0 / NewPPU 0:

- Diagnostic replay 16719–16820: the branch matches all 2048 RAM bytes, followed
  by 101 frames matching 52 watched RAM fields. Frame numbers are not counted as
  RAM fields. Read-only CPU hooks establish the cap/jump/ground-friction order.
- Full replay: water control 16719, final-room control 17589, axe/victory 17867,
  displayed finish 17868, and later ending 18757. Root inspected captures 17867,
  17868 and 17869: sprites are present, disappear, then return, matching the
  calibrated finish convention. Full completion is confirmed; no record promoted.

[screening.csv](evidence/screening.csv) has all 101 configured outcomes and movie
hashes. [checkpoints.csv](evidence/checkpoints.csv) retains the baseline, selected
tie, threshold and filter observations. [native-summary.json](evidence/native-summary.json)
records counts, controls, exact input/tool hashes and local-output provenance.
[verification.json](evidence/verification.json) retains independent comparison,
timing reports and capture hashes; [instruction-checkpoints.csv](evidence/instruction-checkpoints.csv)
contains the decisive read-only CPU observations. Full dumps, videos and images
stay ignored under `local/experiments/E030/`.

```sh
python3 experiments/E030-underwater-acceleration/catalog.py --write
python3 experiments/E030-underwater-acceleration/catalog.py
```

Reopen only for a different controller-reachable contact/movement mechanism or
a concrete useful downstream vertical state. These finite trials do not prove
global optimality of underwater movement. They do close the defined startup
and stroke family without a faster section or complete run.
