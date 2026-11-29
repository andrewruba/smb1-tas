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
Require integer X at least 1348. Allow up to 500,000 retained states
per layer and 30 million distinct modeled transitions per movie.

A qualifying bound earns an actual controller test through the
correct destination, World 8 pipe and playable 8-1. Full-run savings
require original-start timing at the calibrated displayed axe. The
arithmetic pass uses saved evidence and no new emulator inputs.

```sh
python3 -B experiments/E306-four-two-prelanding-source-brake/bound.py check
python3 -B experiments/E306-four-two-prelanding-source-brake/bound.py report
```
