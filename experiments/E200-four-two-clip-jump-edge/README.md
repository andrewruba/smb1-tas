# E200 · Change the first steering on the 4-2 clip exit jump

R000 finishes in 17,868 displayed frames. E122 reaches the correct
source pipe on 7161 and the World 8 pipe on 7711. A source latch by
7160 could catch the estimated 7710 World 8 pipe cutoff. The actual
playable 8-1 split and original-start displayed finish decide the
outcome.

## Hypothesis

In the pinned wider E122 movie, Mario is grounded at
X479.5625/Y128 on 6796, with camera X361, raw and cached speed zero,
force 136, both facing and movement left, and Left blocked. Left+Right
with B on 6797 moves him to X480.5625 and sets facing 3. A+B on 6798
moves him another pixel at raw zero. Right+B first accelerates on
6799. The same route reaches X495.5/Y112 with raw 24 and separation
133 on 6814, then X563 on 6843. The earlier ordinary pipe approach
needs at least X564.125 on 6843 with separation 132.

In the verified `PlayerPhysicsSub`, `LRAir` and
`ImpedePlayerMove`, the launch update can apply horizontal
friction before the foot and side probes. A different input on
that update may trade the last one-pixel correction for a frame
of earlier acceleration. The wider route can give up one integer
camera pixel if it gains enough forward pace. E126 tested several
early departures, including the standard neutral 6798 takeoff
after simultaneous directions on 6797, then one change on 6799.
It did not independently vary all steering on the launch and
first airborne updates after that grounded facing preparation.

## Fixed controller comparison

Use the exact E122 wider and phase-3 original-start movies after
6796. The phase-3 seed has X479.375, camera X361 and force 24.
Start a fresh A on 6797, 6798 or 6799, held for 1–3 updates.
Independently choose B only, Left+B, Right+B or Left+Right+B
before the launch and on its first two frames, keeping the
specified A sequence. Use Right+B afterward through 6820.
Preserve original commands and controller 2.

This is 48, 192 and 768 changed controller histories per seed
for the three launch frames, plus one direct and one restored
control in each batch. The total ceiling is 89,448 native
advances. Observe every update from 6796 through 6820, including
the first Y112 support, X, stored force, raw and cached speed,
movement and facing, and the last held-camera update.

For a useful seed, require live Y112 support and at least 132
camera pixels, or an active collision timer with a projection
to that offset before its expiry. Grant up to two raw speed
units per update to a maximum of 40 and check the necessary
X564.125 position through 6843. Compare with the known
E126 6813 support. A distinct viable support earns a bounded
controller continuation and independent pinned replay. An
early source latch still requires the correct destination
through descent and actual 8-1 and finish timing.

```sh
python3 experiments/E200-four-two-clip-jump-edge/scout.py check
for seed in wider phase3; do
  for frame in 6797 6798 6799; do
    python3 experiments/E200-four-two-clip-jump-edge/scout.py run "$seed" "$frame"
  done
done
```

Native traces and unselected exports stay under ignored
`local/experiments/E200/`.

## Upper support and ordinary acceleration comparison

All 2,016 changed native controller histories completed.
The most promising new support comes from Left+Right+B on
6797–6799 and A on 6798 only. It reaches X496/Y112 on 6814,
0.5 pixel ahead of the wider parent. The raw speed is 24,
force 112, with separation 132 at camera 364.

Use the measured first Y112 supports from the six batches.
Before enumerating movement, require 132 integer camera
pixels or enough remaining held updates to reach that
separation at two raw speed units per update. The same
relaxation through 6843 must permit X564.125. Use one
representative per identical frame, X, camera, horizontal
movement state and side timer among the at most 24 passing
controller histories.

Check E108's horizontal arithmetic against the 29 verified
wider-parent updates and then give each measured support
every ordinary horizontal input class. Ground and air
dispatch can be selected independently of actual jump
geometry in this comparison. Keep the highest X for an
identical movement state and update. Each layer is limited
to 100,000 states and all starts together to 1,000,000
evaluated transitions. Compare their exact modeled maximum
X on 6843. New terrain displacement is outside the model.
A passing state earns a real pace test and earlier Down
continuation. A distinct support is worth verifying in
FCEUX even if this return bound falls short.

```sh
python3 experiments/E200-four-two-clip-jump-edge/bound.py
```

### Verified support and modeled pace limit

Twenty-four input histories meet the coarse screen and reduce
to five distinct horizontal starts. The exact relaxed model
agrees with all 29 checked parent updates and evaluates 189,352
transitions. Its strongest result is X563.25 on 6843 from the
new X496 support. This is a quarter pixel ahead of the previous
wider route's measured position on that update, and **7/8 pixel
short** of the earlier approach's necessary position.

Pinned FCEUX confirms the [farther upper support](candidates/farther-upper-support.fm2)
from power-on. All 25 overlapping full game RAM snapshots agree
with the native replay. X563.25 is an arithmetic result, so the
verified gain is the half-pixel difference at the earlier 6814
support. No measured source-pipe, playable split, or full-run
gain qualified. See the [compact evidence](evidence.json).

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E200-four-two-clip-jump-edge/candidates/farther-upper-support.fm2 \
  --out local/experiments/E200/fceux-farther-upper-support-001 --start 6796 --end 6820
python3 experiments/E200-four-two-clip-jump-edge/catalog.py \
  | diff -u experiments/E200-four-two-clip-jump-edge/evidence.json -
```
