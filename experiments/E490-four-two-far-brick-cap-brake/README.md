# E490 · Brake on the last 4-2 brick before returning to its east face

R000 is the parent record. E311 reaches the intended source pipe at
7161, the World 8 pipe at 7711, and playable 8-1 at 7933. Target an
actual 47/0 source entry by 7160, the World 8 pipe by 7710, playable
8-1 by 7912, and the calibrated original-start displayed axe.

## Starting states and hypothesis

Use the original-start E148 native movies in `local/experiments/E148/`,
which reproduce the E136 early jump from the tall pipe. The five
roots are the unmodified input prefixes through 7119 of left
`c00-f7112-n4-last7126`, `c04-f7112-n4-last7126`,
`c12-f0-n0-last7126`, and right `c00-f7112-n4-last7126`,
`c04-f0-n0-last7126`. Authenticate each against its native run
receipt and compare the inherited native RAM before the first edit.
Restore the E148 archives using its documented commands if needed.

E148's two-stage Left+B brakes left Mario moving right through its
entire sampled east-face band. In `X_Physics`, grounded Left+Right
does not match the rightward movement flag. `ImposeFriction` then
uses the rightward acceleration branch with the walking cap of 24.
One update can reduce running speed from raw 40 to 24 and establish
facing 3. Left+B on the next update can use doubled friction. If
the changed horizontal motion clears support early enough and
returns before the side probe moves below the brick, a real eastward
ejection will start a camera hold. E148 bounds a single hold from
camera 1197 or later to gap 128. A second hold farther east needs
enough remaining room and updates to establish gap 132 at the lip.

## Search bounds and reproduction

Read the local verified `X_Physics`, ground movement,
`ImposeFriction`, `ScrollHandler`, and `ImpedePlayerMove` before
screening. Branch on 7119 for each root. Apply one or two updates
of Left+Right+B on 7120–7128, followed by 2, 4, 6, 8, 10, 12, 14,
16, or 20 updates of Left+B. Before the pulse, retain the root's
inputs. Then resume Right+B through 7160. Retain both ports and
commands, and test at most 810 changed single-history schedules.

Inspect exact frame, X fraction, Y, movement sign, collision bits,
side timer, camera, and destination. Require live 47/0, zero speed,
the left-side collision bit and timer 16 for a successful eastward
ejection at the final brick. Count attainable camera-safe progress
east of that reset. Use an upper bound which allows +2 raw rightward
speed each update up to 40, every remaining update for motion and a
favorable placement on the source lip. A second hold earns a
follow-up if the observed reset also leaves enough updates to reach
the near edge of the source body and accelerate again. Any state
at the lip with intended 47/0 earns an ordinary Down-only test and
original-start FCEUX replay through the split. The harness is the
same pinned native nesl setup as E148.

```sh
python3 -B experiments/E490-four-two-far-brick-cap-brake/brake.py
```

Full traces and generated trials stay under `local/experiments/E490/`.

## Farther-west support follow-up

The first five roots produced 171 grounded clamps from raw 40 to
24. A representative support at X1306.0625 on 7120 reverses only on 7137
at Y152, after the target band. The E148 archive also contains
early left-facing supports at X1303.1875–1303.4375 on 7120. Gain
back the two to three pixels at the start of the brake and check
the lower edge of the east face directly.

Use the left archive's `c12-f7110-n6-last7119`,
`c04-f7110-n6-last7119`, `c04-f7111-n6-last7119`, and
`c04-f7112-n6-last7119`. Branch at the actual 7120 support, apply
the pulse or no clamp on 7121–7124, then Left+B for 8, 12, 16,
or 20 updates, and finish with Right+B. In a second group use
short fresh A presses simultaneous with the first Left+B, for one,
two, or four updates, to return from a short hop at the east face.
Cap the follow-up at 768 unique schedules. Reuse the same camera,
side-collision and source checks. The targeted earliest reset
must allow an optimistic second correction and source approach
before a third batch is warranted.

## Results

The two batches cover **1,578** changed native movies across nine
roots and match all 185 overlapping archived control samples. The
first 810 schedules confirm 171 raw 40 to 24 grounded clamps and
leave zero westward samples in the Y120–143 comparison band. The
768 farther-west schedules yield 19 westward samples across 15
histories in that band. Those histories make no contact with the
east face. All grids together reach at most X1328.9375 with camera
1216 and destination 47/0, still 19.0625 pixels short of the mouth.

In the [earliest turn](candidates/earliest-turn.fm2), Mario lands
on 7120 at X1303.3125/Y112, raw 31. The 7121 clamp leaves him at
X1304.8125 with raw 24 and facing 3. On 7136 he is moving west
at X1314.8125/Y140, camera 1202, raw -1 and destination 47/0.
His next sample is below the contact band. Original-start FCEUX
matches all 41 native full-RAM samples through 7160. The turn
extends the measured behavior of the E148 approach. It gains no
usable camera separation or source entry time.

For this two-hold route, the favorable arithmetic allows the
first correction at X1310.9375 and the next at any X1328–1336.
It grants +2 raw speed each update up to 40 from each reset, an
eastward pixel at the second reset, no camera growth, and a free
landing at the lip. Even with those allowances, the first reset
must occur by 7127 to reach X1348 on 7160. The earliest tested
westward sample is nine updates later and about five pixels east
of a valid first contact. A different early hold outside this
terrain or 4-2 trajectory remains outside the comparison.

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E490-four-two-far-brick-cap-brake/candidates/earliest-turn.fm2 \
  --out local/experiments/E490/fceux-earliest-turn-001 --start 7120 --end 7160
python3 -B experiments/E490-four-two-far-brick-cap-brake/brake.py --verify \
  | diff -u experiments/E490-four-two-far-brick-cap-brake/evidence.json -
```

[Compact evidence](evidence.json) · [Result rows](results.csv)
