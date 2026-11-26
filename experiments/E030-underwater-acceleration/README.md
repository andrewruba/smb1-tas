# E030 — Underwater startup acceleration and complete continuation

## Hypothesis and objective

User-authorized controller-only investigation of the 8-4 underwater entrance.
R000 remains the benchmark: water ready16719, final room ready17589, internal
axe17867 and calibrated displayed finish17868. Gameplay inputs alone may change;
opposite directions are preserved. No memory, register or ROM edits.

The verified source selects water-ground horizontal cap16 and swimming cap24
(`prg.asm:4870–4874,4991–5020`). Facing/moving-direction mismatch doubles friction,
but swimming still calls the animation/skid routine and updates facing
(`4770–4778,5058–5089`). Below cached absolute speed11, a mismatched saved direction
can clear speed and fractional force. Grounded Down plus horizontal input clears
effective directions before jump/physics, while saved input still reaches skid
logic (`4357–4398`). These are code facts, not demonstrated improvements.

The existing original-start E025 trace has water readiness16719 at X56/Y144,
speed0, facing1. Baseline LR16720, Right16721–16736, LR16737–16741 reaches ground
cap16 on16741. First stroke16742 is already timed for the first subsequent
acceleration above that cap; maximum24 first occurs16748. Early A alone is not
assumed faster. The initial hypothesis tests startup direction/force and stroke
phase together, including filter controls. Changed height may improve later
clearance even when horizontal acceleration ties.

Primary payoff is the calibrated full finish, not reaching the speed cap early.
The first final-room control predicate is world7/level3/mode1/task3/engine8,
area type3, pointer229, entrance1 (baseline17589). A local surviving lead earns
a separately defined bounded swim/exit repair if the inherited continuation fails.
Any earlier finish must replay from original reset in pinned FCEUX and preserve
the calibrated displayed axe event and eventual ending before record promotion.

## Reproduction and exact initial bounds

Parent: `movies/reference/happylee-smb-warps-1715M.fm2`, SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
Branch after16719, common horizon17950. First editable row16720. This includes
the full inherited water and final-room continuations, allowing direct screening
at the axe. The initial ceiling is192 explicit entries; this family uses101.
Up to512 conditional entries require a concrete observed state and exact separate
pretrial definition/commit. Controls and repeated histories/horizons count.

`generate.py` pins101 entries:

- One unchanged parent control.
- 96 startup/stroke policies: first input16720 is Right or LR; Right afterward
  until sustained LR begins16735/16736/16737/16738. LR continues through16748,
  then neutral through16801. Overlay an eight-frame A hold beginning at16720,
  16730,16736,16737,16738,16739,16740,16741,16742,16743,16744 or16746. Resume
  the original movie from16802. This deliberately includes both sides of the
  observed safe skid threshold. LR/16737/stroke16742 reproduces the parent;
  that repeated control is counted, not called a changed movie.
- Four filter controls retain the entire parent except row16721, replaced with
  Down+Right, Down+Right+A, neutral or A-only. These isolate ground filtering,
  jumping and preservation of facing against their actual acceleration cost.

The101 entries contain100 distinct full movies (99 changed histories and two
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

Defined, not yet run. Retain exact local X/velocity/height/facing/force and camera
state, first speed24, side-pipe and final-room times, axe event and any later
failure. Compare useful states before rejecting an inherited-suffix failure.
Do not call a source-predicted speed change or an earlier stroke a saving.
Selected complete movies and compact evidence belong here; bulk trial dumps,
screenshots and video stay ignored under `local/experiments/E030/`.
