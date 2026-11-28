# E255 — Vary the exit from the two higher-force 4-2 clips

E122 correctly enters the 4-2 source pipe on 7161, enters the World 8
pipe on 7711, and starts playable 8-1 on 7933. The immediately earlier
source target is 7160, which could move the World 8 latch to the 7710
cutoff. Only actual correct playable 8-1 and a calibrated original-start
finish below 17,868 can establish a run saving.

## Measured starts and hypothesis

Replay E254's `late-phase-1` and `late-phase-4` movies from power-on to
6796. The first reaches X479.4375 with force 196. The second reaches
X479.3125 with force 252. Both are grounded at Y128 and camera X361,
with raw speed zero, cached speed two, collision mask 253 and side
timer 16. E254 used only the same two-correction exit on both. Its
strongest upper support is X493.1875/Y112 on 6813, which falls 1.125
pixels short of the early X564.125 pace under the relaxed model.

`CheckForJumping` reads cached speed when it sets the vertical
class. `X_Physics` and `OnGroundStateSub` apply different facing and
friction changes before and after takeoff. `DoFootCheck` can supply a
one-pixel correction while a deep sample overlaps the wall. Vary the
jump, steering, and use of B to see whether a different exit can carry
more position or speed out of the camera hold. A completely neutral
grounded row can preserve fractional force while the wall corrects X.

## Bounded controller comparison

For each exact 6796 start, replay the E200 schedules with fresh A on
6797, 6798, or 6799 and holds of one to three updates. Keep B during
this group. Independently choose all four horizontal masks in the
grounded preparation and on the first two jump updates, then continue
with Right+B through 6820. This gives 1,008 schedules before dedup.

Supplement with six explicit preparations, each followed by all four
horizontal masks on the first two jump updates and A holds of one to
three updates. Here N is a completely neutral row, B is B alone, and
LR+B holds both directions with B. The 6798 launch gets N on 6797.
The 6799 launch gets N/N, N/B, B/N, N/LR+B, or LR+B/N on 6797–6798.
The first two jump rows hold B. Finally keep E254's measured exit and
vary one horizontal/B mask on one update from 6799 through 6810.
This contributes at most another 372 schedules per start. Restore the
original input outside the chosen window, including controller 2 and
emulator commands. Keep simultaneous direction inputs.

The E242 pinned NTSC/original-PPU FCEUX worker runs one batch per
starting movie through 6843. It loads the original movie through
6796 and requires byte equality with the archived root. Unchanged
controls before and after the cases must match every archived RAM
sample in the branch window. The trial cap is 1,380 changed movies
per root before deduplication. The default bounded native harness
has not played the exact remake prefix successfully, so verification
here uses the previously checked pinned FCEUX branching method.

Measure first Y112 support, retained camera separation, and actual
X on 6843. Screen the ordinary acceleration envelope for all distinct
open upper supports, keeping a relaxed two-raw-unit coarse bound.
Run E200's exact relaxed horizontal model on up to 24 distinct
leaders per root within five million advances total. Retain any
unresolved coarse qualifiers explicitly. Replay the strongest
changed support per root from power-on in pinned FCEUX; use actual
source-pipe entry and the calibrated full replay for any passing
route. Keep bulk traces in ignored `local/experiments/E255/`.

## Verified result

The two batches replay 1,379 changed inputs each after deduplication.
All land on the upper floor. On each root, 533 histories reach an
open support that could retain 132 pixels of separation under the
coarse camera allowance. Each provides 71 distinct movement states.
The exact relaxed comparison completes 2,055,266 updates and resolves
every coarse qualifier. No changed input reaches the 6843 pace gate.

| Starting force | Best changed support | Last held-camera pose | Measured X on 6843 | Relaxed X on 6843 |
| ---: | --- | --- | ---: | ---: |
| 196 | X495.375/Y112 on 6814 | X493.875/Y111 on 6813 | 560.6875 | 562.875 |
| 252 | X493.1875/Y112 on 6813 | X493.1875/Y112 on 6813 | 560.75 | 563.0 |

The force-196 exit changes the grounded preparation and lands one
update after its E254 two-correction route. It reaches 132 pixels of
separation before the camera hold releases but still projects short.
The strongest force-252 route changes the masked steering row and
ties E254's upper support and 6843 pace. The best projection remains
**1.125 pixels short** of X564.125. Both selected movies replay from
power-on in pinned FCEUX and match all 48 branch RAM samples each.
No source-pipe or next-level timing followed from this search.
[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
export QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy
python3 -B experiments/E255-four-two-higher-force-clip-exits/clip_exits.py check
python3 -B experiments/E255-four-two-higher-force-clip-exits/clip_exits.py run
python3 -B experiments/E255-four-two-higher-force-clip-exits/clip_exits.py verify
python3 -B experiments/E255-four-two-higher-force-clip-exits/clip_exits.py report \
  | diff -u experiments/E255-four-two-higher-force-clip-exits/evidence.json -
```
