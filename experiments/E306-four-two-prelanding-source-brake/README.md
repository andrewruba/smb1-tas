# E306 · Brake before the last 4-2 source-pipe landing

R000 starts playable 8-1 on 7933. E122 and E289 take the intended
4-2 source pipe on 7161 and World 8 pipe on 7711, with the same
playable 8-1 and displayed finish as R000. E299 measures one more
update needed for the earlier interval. Latching the source on
7160 with destination 47/0 throughout descent is one way to test it.

E289 starts its brake after 7151 on Y128 ground. E210 gives any
ordinary ground or air steering after 7152, from capped starts.
Early braking during the approach jump could produce a different
landing velocity, direction, fraction, or friction class by the
time those searches start. Braking early loses forward pace and
could save more on the final approach by changing the landing state.

## Bounded comparison

Start after 7142 from the exact original-start E288 `remake` and
`wide` movies. Both are airborne at Y94 facing and moving right,
with raw and cached speed 40 and force 216. Their X and camera are
1311.0/1179 and 1310.5/1177, respectively. Pin the existing FCEUX
2.8.0 original-PPU NTSC traces against their movies and the local
PRG0 toolchain. Match the E210 horizontal recurrence against all
18 inherited updates per route through 7160.

Allow every E210 ordinary ground and air movement choice, including
interleaved Left+Right and B, starting on 7143. Independently relax
whether the input was filtered on ground and whether physics uses
the ground movement routine. Allow a free legal height and foot
contact and a camera that already preserves 47/0. Outside the stock
dry physics, this model gives no position changes from background
collisions and no actor carry. A positive saved whole pixel of scroll
is outside this test, given the measured failures at this camera.

Keep the farthest X for each identical horizontal state on each
update. On every effective Down in the target window 7158–7160,
compare X before that update for nonnegative velocity and X after it
for negative velocity. A positive subpixel step with nonpositive
whole-pixel scroll stays in the previous integer column. Maximal X
after state merging is therefore a safe upper bound on the entrance
column, even if the original subpixel phase would actually scroll.
Require integer X at least 1348. The screen starts scoring latches on
7158 because the faster remake can reach at most X1346 on 7156,
even at running cap throughout. A final move with no positive
whole-pixel scroll cannot enter a farther-east column on 7157 or
earlier. Allow up to 500,000 retained states per layer and 30 million
distinct modeled transitions per movie.

A qualifying bound earns an actual controller test through the
correct destination, World 8 pipe and playable 8-1. Full-run savings
require original-start timing at the calibrated displayed axe. The
arithmetic pass uses saved evidence and no new emulator inputs.

```sh
python3 -B experiments/E306-four-two-prelanding-source-brake/bound.py check
python3 -B experiments/E306-four-two-prelanding-source-brake/bound.py report \
  | diff -u experiments/E306-four-two-prelanding-source-brake/evidence.json -
```

## Result

The source calculation matches all 36 saved FCEUX movement updates.
Both 7142 roots have the same horizontal movement fields, so one
relative screen compares both positions. It completes **5,206,507**
distinct advances and tests 80,547 states just before the 7160 Down.
All earlier Down cases leave more distance to the required column.

| Starting movie | 7160 upper bound for entrance-column test | Rightmost integer column | Gap to X1348 |
| --- | ---: | ---: | ---: |
| Remake | 1347.375 | 1347 | 5/8 pixel |
| Wider shelf | 1346.875 | 1346 | 1 1/8 pixels |

These values bound the X used for the entrance-column test. A positive
subpixel move on the final update can add to X but must remain in the
same column to keep zero saved scroll. Earlier ordinary braking from
these two roots still misses the mouth even after granting a legal
landing, effective Down and the necessary camera position. Further
tests on this route need more pace before 7142, an additional position
change, or a way to preserve the destination with positive saved
scroll. No changed controller movie or earlier split qualifies from
this comparison. [Compact evidence](evidence.json) · [Result rows](results.csv)
