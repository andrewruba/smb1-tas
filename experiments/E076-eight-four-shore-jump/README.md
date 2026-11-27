# E076 · Cross the first 8-4 lava gap without the platform

Parent R000 is the original-start 17,868-frame warps movie. It jumps from the
left shore, lands on the horizontal platform on 15666, and jumps again to the
right shore. The correct source pipe accepts Down on 15747, and normal control
returns in the second room on 15917. An earlier playable second room is the
initial score. Any timing candidate needs a complete pinned FCEUX replay to the
calibrated displayed axe endpoint.

## Geometry and objective

The loaded castle floor at Y160 extends through X1055 on the left and
resumes at X1200 on the right. The left-foot probe at X+3 lets the running
player stay grounded through X1052.9375. The right-foot probe at X+12 can
land across the gap from X1188, provided Mario is descending in the Y128–132
landing band. The low ceiling at row32 stays above the expected running arc.
R000 starts its first jump at X995.0625 on 15625. Continue running on the
left ledge and launch within the last eight positions instead. A single
long jump might clear the gap and leave Mario in a different departure state
for the next pipe. The positions or support must be verified by playback.

This approach changes where Mario leaves solid terrain. E027's platform
families change riding and departure near the platform after an inherited
jump, and its loading audit finds that ordinary camera timing cannot move
the platform's positive phase back to R000's landing. The platform moves
at most 14/16 pixel per update. Even granting its earliest load on 15566,
the first positive phase at 15686 or later follows about 52 pixels of
leftward travel from X1120. The platform's bounding box is 32 pixels wide,
so even a generous supported X1102 at that point trails R000's X1147.5625.
Later supported movement cannot close the gap at R000's 2.5 pixels per
update. R000's actual landing on 15666 has zero platform displacement.

The ordinary pipe deadline for a one-frame improvement is 15746. After
the maze loopback on 15741, both mouth tiles overlap the feet at integer
X≥276. R000 is X273.5625 on 15746, so simply tying the ordinary capped
horizontal line cannot advance the pipe. Record any different support,
displacement or later timing separately. A tied alternate route supplies
a usable crossing without this enemy object's loading phase.

Relevant verified source is `CheckForJumping`, `JumpSwimSub`,
`PlayerBGCollision`, `LandPlyr`, `LargePlatformCollision`,
`XMoveCntr_Platform`, `XMovingPlatform` and `HandlePipeEntry` in `prg.asm`.
The original observations and source hashes are pinned in [definition.json](definition.json).

## Fixed first batch

Use the exact R000 prefix through 15624 (X992.5625/Y128, state0, raw speed40).
For each changed history, hold Right+B through 15714 with a fresh A press
on 15643–15650, held for 20–38 updates. All later rows, controller2, and the
original reset are inherited. Evaluate 152 changed histories and two
baseline controls through 15980, with 70,448 native frame updates allowed.
Measure first direct right-shore support, any platform contact, first
correct pipe entry, and first playable second room. Capture full RAM across
the crossing to check that landing, horizontal displacement, and side
contacts agree with their source conditions.

```sh
python3 experiments/E076-eight-four-shore-jump/cross.py
python3 scripts/try_inputs_v3.py --config local/experiments/E076/generated/cross.json \
  --out local/experiments/E076/cross-001
```

The leading valid movie through the second room gets an original-start
replay through 19000 in pinned FCEUX. This tests the inherited continuation
and displayed finish. Generated configs and exhaustive output stay in
ignored `local/experiments/E076/`.

## Native result and full-run validation

All 153 native episodes and the restoration control finished. Twenty-seven
changed histories cross the gap directly and enter the correct pipe on
15747, reaching playable second-room control on 15917. Eleven of those land
as early as R000 on 15703. The selected [direct-shore movie](candidates/direct-shore.fm2)
jumps on 15647 from grounded X1047.5625/Y128 and holds A for 31 updates.
It is at X1097.5625/Y57 on 15666, with R000 grounded at Y176 on platform slot4
at the same X. It lands at X1190.0625/Y128 on 15703 with raw speed40.
Nineteen late press trials instead fall off the ledge and land on the
platform a frame early at X1094.0625, one pixel behind the normal line.

Replay the selected direct-shore movie through 19000 from power-on in pinned
FCEUX. Compare all common player, input, camera and timing bytes across
15645–15751, then check the actual second-room readiness, water readiness,
internal axe, displayed endpoint and ending. Validate the playfield sprite
transition against E001's three endpoint captures. The selected movie and
timing worker are pinned in [definition-validation.json](definition-validation.json).

```sh
python3 scripts/measure_timing.py --limit 19000 \
  --movie experiments/E076-eight-four-shore-jump/candidates/direct-shore.fm2 \
  --out local/experiments/E076/direct-shore-fceux-001
```

FCEUX 2.8.0 agrees with all 2,033 native comparisons over the crossing and
first pipe. The movie reaches second-room control on 15917, water control on
16719, the internal axe on 17867, the displayed finish on 17868 and the later
ending on 18757. The images on 17867–17869 are byte-for-byte identical to the
calibrated E001 baseline. The direct route is usable at the project best's
timing. The tested alternatives produce no earlier arrival or finish.

The [compact evidence](evidence.json) can be reproduced from the ignored
diagnostic recordings.

```sh
python3 experiments/E076-eight-four-shore-jump/catalog.py
```
