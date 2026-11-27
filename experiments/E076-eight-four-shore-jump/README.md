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
