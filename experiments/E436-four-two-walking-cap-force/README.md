# E436 · Carry more horizontal force from the walking clip in 4-2

This experiment uses the original single-player NES Super Mario Bros.,
ordinary FM2 controller inputs and read-only gameplay observations.
R000 is the full-run reference. The local comparator is the pinned
E433 [one-row movie](../E433-four-two-walking-hold-friction/candidates/extra-walking-update.fm2),
SHA-256 `64c6e3803f029d381a17537f611f9524df7eb68775c8c1ca8c12eb0c1df3ee66`.
Measure positive position differences in sixteenths at the same
movie frame with at least 132 integer camera pixels of separation.
The cutoffs for an earlier source route are X911.625/raw40/gap132
on 6982, 47/0 by 7160, World 8 pipe by 7710 and playable 8-1 by
7912. The displayed axe decides the full-run timing.

## Starting state and hypotheses

The E433 original-start FCEUX trace is
`local/experiments/E433/replay-001/variant-shore-retry/trace.csv`,
SHA-256 `a1e8078002605e296b54568a785f3194333b69eaad3809d20d8475b36556baf9`.
Its unchanged earlier inputs use the E183 archived control through
6945. Read the byte-identical PRG0 `LRAir`, `X_Physics`,
`GetPlayerAnimSpeed`, `ImposeFriction`, `CheckForJumping`,
`PlayerBGCollision` and `ScrollHandler`. Use the same verified NTSC
ROM and FCEUX 2.8.0 as both original runs.

**Cap coast.** The approach holds airborne raw and cached speed 24
with facing 3 and moving direction 1. Left or Right is required for
`LRAir` to apply horizontal friction. Replace Right+B with B alone
on 6922–6924 or on 6919–6924, keeping the original A release. At
raw 24, coasting retains the existing X movement with no additional
416/256 friction. On 6924 the same X791.9375/Y53 stop at camera
X680 should keep force 96 or 128 instead of 64. The 6925 Left+B
still makes raw −2 before the +1 correction, preserving the same
X792.8125 and resetting with force 192 or 224 instead of 160.
The zero-speed nudges remain on the same dates through 6932, so
the altered force can accelerate the later existing recovery.

**Earlier backward-facing jump.** On 6950 use Left+B. Move the
one-update Right+B+A tap from 6952 to 6951 and use Right+B on
6952. E433's measured 6949 control is X815.4375/Y112, raw and
cached speed 26, force 240, facing and moving direction 1,
RunningSpeed 0, camera X683 and timer zero. The grounded 6950
brake selects −152 friction and faces left. This keeps raw 26 in
all three prep phases and yields force 88, 120 or 152. The next
update uses the same dry vertical class constants as the pinned
jump even though its launch cache is 26 instead of 28. The
ordinary aerial movement keeps facing left while moving right,
doubling the +228 running adder throughout the jump. The first
grounded Right+B then restores a right-facing state.

Reading the pinned block buffer at the projected probe coordinates
finds no earlier head or side contact. The predicted descending
Y113 probe on 6971 reaches the solid second strip at X866.5–866.9375
and lands at Y112. The coast-only checks retain the 6972 landing.
The moving lift is outside this dry geometry prediction. E183's
takeoff coasts occur before this capped arc. Its bridge jump dates
are 6944, 6948 and 6952. E433 only changes row 6946, which every
E436 case retains.

| Fixed variant | X on 6947 | X on 6964 | X on 6982 | Projected gain on 6982 |
| --- | ---: | ---: | ---: | ---: |
| E433 control | 812.1875 | 846.875 | 891.875 | 0 |
| Three coast updates | 812.3125 | 847.125 | 892.125 | 4/16 |
| Six coast updates | 812.4375 | 847.375 | 892.375 | 8/16 |
| Earlier backward-facing jump | 812.1875 | 849 | 894 | 34/16 |
| Three coast updates and earlier jump | 812.3125 | 849.25 | 894.25 | 38/16 |
| Six coast updates and earlier jump | 812.4375 | 849.4375 | 894.4375 | 41/16 |

The projection uses camera X680 and side timer 1 for every 6947
sample. On 6982 it gives raw 40 and integer gap 132 for all cases.
The coast-only variants cross from the X891 integer column to X892,
and the earlier jumps reach X894. Native playback decides whether
the camera follows those columns and retains the separation.

## Bounded comparison

1. Authenticate both pinned controls, the PRG0 source and the E433
   baseline checkpoints. Compare the short horizontal recurrence
   and actual stock foreground samples with the observed landing
   hooks. Cap this comparison at 25,000 scalar and tile checks.
2. Export exactly the five named FM2 variants. Keep all other
   commands and controller data byte-identical to E433, including
   both simultaneous direction pairs. Use the fixed read-only
   FCEUX observer instead of the general input harness. Play each
   from power-on once through 7054, recording 6919–7054. Reuse the
   authenticated E433 original-start control and its E183 prefix,
   or restore one full control if required. The native budget is
   five changed histories, one optional unchanged control and one
   same-tape recovery of a zero-row observer failure at most.
3. Compare the matched 6924 clip, 6925 force and collision state,
   the 6947 final held update, 6964 and 6982. Record live X,
   raw/cache, force, facing, side timer, supporting terrain,
   and the exact integer camera difference. Score every positive
   live difference at gap 132 or greater. Track the actual
   second-strip run-off, moving-lift support, unchanged 7012 jump
   and live far-shore position through 7054. Distinguish earlier
   local support or movement from measured section timing.
4. Keep up to two distinct verified gain movies and the compact
   evidence plus experiment-template CSV. Prefer the strongest
   live position lead and a distinct useful lift or shore state
   if present. Only an actual bridge pace pass earns an additional
   original-start source, World 8 and displayed-axe comparison.
   Keep generated replays and logs in ignored `local/experiments/E436/`.

## Verified results

Pinned FCEUX completed all five original-start replays and recorded
136 full RAM samples per movie. The E183 and E433 control archives
match on both overlap updates, 6944 and 6945. Each candidate matches
the composed control on every sampled update before its first edit.
All five movies reproduce the projected X positions on 6947, 6964
and 6982. The clip happens at the same X, Y and camera on 6924 and
6925. The instruction samples show the same side corrections with
the changed force and confirm both feet on brick tile `$C0` at the
Y113 landing probe on 6971 for the earlier jump. The coast-only
movies land on 6972.

| Controller edits | Gain on 6947 | Gain on 6982–7054 | Second-strip support | First moving-lift support |
| --- | ---: | ---: | ---: | ---: |
| E433 control | 0 | 0 | 6972 | 7003 |
| Three coast updates | 2/16 px | 4/16 px | 6972 | 7003 |
| [Six coast updates](candidates/six-coasts.fm2) | 4/16 px | 8/16 px | 6972 | 7003 |
| Earlier backward-facing jump | 0 | 34/16 px | 6971 | 7002 |
| Three coast updates and earlier jump | 2/16 px | 38/16 px | 6971 | 7002 |
| [Six coast updates and earlier jump](candidates/six-coasts-earlier-jump.fm2) | 4/16 px | 41/16 px | 6971 | 7002 |

The six coasts alone bank **1/2 pixel** from a force-only edit
with unchanged support dates. The combined movie reaches **X894.4375**
on 6982 at raw 40 and maintains **2.5625 pixels** over E433 with a
132-pixel camera gap on every update from 6982 through 7054. Its
second-strip run-off is also one update earlier, on 6988. The
combined movie reaches X1074.4375/Y122 on 7054. All five movies and
the control remain airborne at that checkpoint.

The combined movie remains **17.1875 pixels short** of the earlier
source-route bridge checkpoint. The measured position and lift-contact
gains are local. Section and full-run timing were unmeasured.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
experiment=experiments/E436-four-two-walking-cap-force
out=local/experiments/E436/replay-002
python3 -B "$experiment/compare.py" export --out "$out"
python3 -B "$experiment/compare.py" replay --out "$out"
python3 -B "$experiment/compare.py" report --out "$out" | diff -u "$experiment/evidence.json" -
```
