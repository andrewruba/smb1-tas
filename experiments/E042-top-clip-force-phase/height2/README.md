# E042 delayed-brake launch arm — definition before execution

Exactly eight fixed histories from the full E017 parent, branch after frame
6758 through 6843: six new delayed-brake launches and two exact controls from
the completed [height arm](../height/README.md). No gameplay has run for this
definition. Bounds are in [plan.json](plan.json); root reviews and commits them
before GO.

The prior earlier-launch arm retained raw speed 40 after Left prep on 6772,
but its rise stopped on 6780 at Y140, X454.25/454.3125. All three A holds then
converged to the same state within each force phase. The source and observed
geometry indicate an overhead obstruction before the intended side contact.
That arm did not get to test the predicted high side approach.

This family keeps the same early prep and jump, but coasts for three more air
frames before the same eight Left frames. For each force phase k5/k6, test A
holds 11/12/13 from 6773. The exact new launch is Left on 6772, no horizontal
direction on 6773–6777, Left on 6778–6785, and inherited Right from 6786.
Only L/R/A bits may change on 6772–6785; B and other bits retain their original
values. The k5/k6 phase removes only Right on 6759–6763/6764. All remaining
rows, including tap 6791–6792, exit 6799, recovery 6817/6818, full suffix,
headers, commands and controller 2, are preserved. Opposite directions are
not filtered.

The two controls exactly reproduce the prior k5/k6 `j6773-h11` full movies:
neutral directions 6773–6774, Left 6775–6782, Right from 6783, and the same
early force phase. Their full movie hashes are checked against the frozen
height manifest. The baseline is the unchanged E017 parent.

There are two necessary geometry gates. On the first Y140 frame, 6780, the
head sample X+8 needs to reach 464, so player integer X must reach 456. The
new horizontal arithmetic predicts X456 exactly for both phases. Later, while
Y remains above 119, the right side sample must stay left of column 480:
player integer X must remain below 467. The predicted states are:

| Frame | k5 X | k6 X | Y, holds 11/12/13 | Raw speed |
| --- | ---: | ---: | --- | ---: |
| 6780 | 456 | 456 | 140 / 140 / 140 | 34 |
| 6785 | 465 | 465.0625 | 123 / 123 / 123 | 25 |
| 6786 | 466.6875 | 466.75 | 121 / 120 / 120 | 27 |
| 6787 | 468.5 | 468.5625 | 119 / 118 / 117 | 29 |

These are source calculations, not emulator evidence. They assume no earlier
collision changes. At 6772, force 216/244 minus friction 208 leaves raw speed
40 and force 8/36; the jump sets the same high-speed vertical category. Neutral
air directions skip friction. The later Left train subtracts doubled friction
456 while facing left and moving right, then Right adds it. If Left is masked
by a left collision while speed stays positive, neutral friction also subtracts
the same amount. Actual collision branches and vertical state decide whether
these predictions survive.

Observe both gates, the first speed reset and head/foot contact, and the first
grounded height and frame. Hold 13 may offer a different foot-nibble landing
state; no usefulness is assumed. Preserve useful changed contact geometry even
if the inherited tap, exit or recovery fails. Any repair needs its own bounded
definition before execution. This family includes no delay 1/2 cases, altered
Left duration, later repairs or extended horizon.

At 6843 compare X, camera separation, signed speed and viable geometry with
E017: X558.9375, camera426, separation132.9375, speed40, grounded Y112. Retain
strict fractional Pareto improvements. This short horizon cannot establish a
section or full-run gain; eventual promotion requires correct warp loading,
earlier playable 8-1 than 7933, original-start FCEUX and calibrated timing.

The unchanged E026 observer replays exactly the completed harness job with
full native savestate restoration. It checks 255 existing samples across 51
fields (the baseline and two prior controls on 6759–6843), all nine full terminal
RAM pairs, and repeated baseline controls. There are eight explicit histories,
two automatic harness controls and two automatic observer controls, with no
new inputs introduced by observation. Native evidence is distinct from FCEUX
verification.

Relevant verified `prg.asm` source: ground/air movement 4735–4802, jump/friction
4910–5048, force 5091–5135, gravity 6664–6700 and head/foot/side checks
11149–11281. Required workflow, scoring, toolchain and source documents were
read. This early contact test does not resume the parked late-roof arm.

```sh
python3 experiments/E042-top-clip-force-phase/height2/generate.py
python3 experiments/E042-top-clip-force-phase/height2/check_definition.py
# Only after the frozen definition is committed and root gives GO:
python3 scripts/try_inputs.py --movie experiments/E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2 --config experiments/E042-top-clip-force-phase/height2/config.json --out local/experiments/E042/height2-001 --timeout 180
python3 experiments/E042-top-clip-force-phase/height2/observe.py --run local/experiments/E042/height2-001 --out local/experiments/E042/height2-observed-001
```

This arm owns only `height2/`. Root owns git, global progress and FCEUX; the
other author owns E042's top-level catalog and ledge arms.
