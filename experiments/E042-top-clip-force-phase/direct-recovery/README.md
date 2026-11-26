# E042 direct-landing running recovery — defined before trials

Twelve explicit entries on four separate full histories from `height2/`.
Each parent branches after its actual first Y112 landing: frame6790 for hold12,
frame6791 for hold13. Three cases per parent: inherited noop, immediate RB,
and immediate RB with a fresh one-frame A on the first recovery frame.
The input edits stop at6843; the inherited later suffix plays through8000 with
the established correct playable8-1 target. No trials have run. Root reviews,
commits and gives GO before execution. Bounds are in [plan.json](plan.json).

The saved landings have raw34 for hold12 and raw32/33 for hold13. The inherited
Left/neutral interval slows hold12 from34 to21 by6798, then the jump6799 uses
the walking cap. This family tests removing that measured loss. The original
direct-landing histories already reach6843 about9.6–10.1px ahead of E017 but
have about20px less camera separation. Both quantities remain separate gates.

For `rb`, set Right, clear Left and clear A on every frame from branch+1 through
6843. For `rba1`, do the same but set A on branch+1 only. Preserve B, U and every
other original bit. The generator asserts B remains present throughout and A
was released on the branch frame. Preserve every other row, including all input
after6843, the complete original-start prefix, header, commands and controller2.
The noop must be byte-identical to its full parent. All12 movies are distinct;
no opposite-direction filter or artificial shared state is used.

Source `X_Physics` selects the running cap when grounded Right+B matches moving
direction1. On the first recovery frame facing2 doubles friction228 to456;
ground movement then sets facing1 and later frames use228. For k6 hold12, this
predicts raw36/37/38/39/40 on6791–6795. A fresh jump instead retains facing2 in
air, and cached speed at least25 keeps cap40 with doubled friction. A nearby
ceiling can affect that path, so the one-frame A case is observed separately.
These are source predictions, not emulator outcomes. Relevant verified
`prg.asm` branches are4735–4802,4910–5048 and5091–5135.

At6843 compare X, signed speed, Y/state and camera separation against each
inherited parent and E017 (X558.9375, camera426, separation132.9375, speed40,
groundedY112). Preserve useful positive prefixes even if the existing later
jumps fail. The full horizon records source-pipe entry and destination through
loading; engine3 alone is not success. Correct warp readiness requires
world3/level1, mode1/task3/engine8, area type1, pointer47/entrance0 (reference7238).
Correct8-1 requires world7/level0, mode1/task3/engine8, area type1,
pointer48/entrance0 and must beat7933. This definition includes no translated
tail, later contact repair, or finish extension.

The observer replays exactly each completed harness job with the unchanged
E026 Lua worker, full native savestate restoration, RAM/frame-counter checks
and repeated baseline controls. Four parent paths/hashes distinguish otherwise
similar configs. The saved height2 observations supply210 samples×51 fields
(10710 comparisons) through6843. The wrapper also compares each complete noop
trace to its baseline, all16 full terminal RAM pairs, and16 independently
computed target frames. There are12 explicit histories,8 automatic harness
controls and8 automatic observer controls. Observation adds no new inputs.

`evidence/landings.csv` records the four exact observed branch states;
`source-evidence.json` pins their completed native evidence. Root separately
verified k6 hold12 from the original start:85×51 fields and both full RAM
snapshots match. That direct-landing verification does not validate any new
recovery history. No FCEUX is run by this arm.

```sh
python3 experiments/E042-top-clip-force-phase/direct-recovery/generate.py
python3 experiments/E042-top-clip-force-phase/direct-recovery/check_definition.py
# After root commits and gives GO, separately for all four parents:
python3 scripts/try_inputs.py --movie experiments/E042-top-clip-force-phase/height2/candidates/k5-j6773-d3-h12.fm2 --config experiments/E042-top-clip-force-phase/direct-recovery/configs/k5-h12.json --out local/experiments/E042/direct-k5-h12-001 --timeout 180
python3 experiments/E042-top-clip-force-phase/direct-recovery/observe.py --run local/experiments/E042/direct-k5-h12-001 --out local/experiments/E042/direct-k5-h12-observed-001
```

Root owns git, global progress and FCEUX. This arm owns only `direct-recovery/`;
the other author owns top-level E042 and the separate pipe family. Required
workflow, scoring, toolchain and source documents were read. No parked late-roof
investigation is resumed.
