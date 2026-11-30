# E356 · Compose fresh 4-2 warp-roof jumps before the camera locks

E122 enters the correct World 8 pipe on 7711 and starts playable 8-1
on 7933. An equivalent latch on 7710 can reach playable 8-1 on 7912.
Verify the actual destination, comparable playable split and calibrated
displayed axe from the original start for any timing gain.

E197's pinned prelock jump reaches the right pipe three updates earlier
than E122, but gives up 13.3125 pixels in the projected return. It used
one brief ground preparation and a single airborne brake switch. E350
and E355 test independent steering on fresh jumps beginning after the
warp lock. Independent steering on a jump begun before the lock could
combine an early descent with a faster westward turn.

## Bounded comparison

1. Start at E197's verified 7584 state on the E122 movie, X852.0625/Y32,
   raw and cached +40, camera X740 and warp control zero. Recheck the
   pinned unchanged and E197 changed traces, plus E350's E315 fresh-hop
   controls. Confirm the relevant E025 terrain and the verified
   `ScrollLockObject_Warp`, `JumpSwimSub` and collision order. Grant the
   correct camera lock and loaded shaft terrain for the model screen.
   An exported movie must show the actual warp activation.
2. Compare fresh takeoffs on 7585–7596 before or on the lock update.
   Use all distinct dry A hold schedules for the running, walking and
   standing classes, including medium-speed holds 33–35. Use E350's
   relaxed first-downward gate at X957 or farther east and Y32–36,
   its east-wall bound, and the favorable first-pipe-height return to
   X812.9375 by 7710. Use up to 8 million relaxed checks and 120,000
   states per layer. For surviving cohorts use exact movement phases,
   independent Left and Right in the air, and all distinct ground
   classes. Grant lesser X under the maximum for each motion phase
   until the first downward gate. Stop the direct exact comparison
   at 45 million advances, 220,000 states per layer or 120 seconds.
   Report what finishes and any interruption. The earlier E310 pinned
   roof state earns a separate exact comparison only if an earlier-only
   launch survives the relaxed bound with the measured running-position
   ceiling. If needed, use the same per-root limits and report the
   earlier root and affected date range separately.
3. Compare an early running hop that first relands at Y32, then has
   an ordinary grounded run-off, as a separate arm when the earlier
   start admits new reland states. Verify that the broad E342 release
   pairs from the frame-7620 pace ceiling give the same qualifying
   gates as E345, and that the first-hop reland has stayed west of
   X957 before potential release. Use E354's exact pre- and post-landing
   movement, both force-144 fall profiles and E345's exact returnable
   release states. E348 already charges the slower retained classes.
   Allow 42 million movement advances, 220,000 states per layer and
   120 seconds for the reland matching, plus E345's existing 18-million
   backward update limit per release cohort. State completed launch
   dates and any interruption. A fresh second jump is outside this arm.
4. For a projected direct qualifier, seek an exact X and motion match
   from the relevant original input history, with 20 million additional
   advances, 220,000 states per layer and 120 seconds. Try at most 12
   native return continuations and Down timings across the two arms.
   Preserve simultaneous inputs, both controller ports and FM2 commands.
   Pin any earlier World 8 latch in FCEUX from the original start,
   confirm the destination and playable split, and replay the full run
   in pinned FCEUX through the calibrated displayed axe. Keep raw
   search and emulator evidence under ignored `local/experiments/E356/`.

## Result

The movement model matches all 152 updates across the unchanged E122
and changed E197 traces from 7584 through 7660. The original-start
controls confirm the camera at X740 before activation and X770 with
warp control 6 on 7596. The changed control reaches the right pipe
at X951.5/Y128 on 7656, with raw speed −14.

The direct comparison covers all 99 dry A hold schedules. E197's
frame-7584 state admits 97 relaxed cohorts, and the earlier E310
state admits another 91 for launches before the E197 window. The
first surviving E310 relaxed launch is 7572. Exact steering through
first pipe height produces zero supports or bypasses compatible
with the favorable 7710 return.

| Starting state | Launch dates with relaxed qualifiers | Exact cohorts completed | Exact movement checks | Largest layer |
| --- | --- | ---: | ---: | ---: |
| E197, frame 7584 | 7585–7596 | 97 | 16,151,270 | 37,435 |
| E310, frame 7546 | 7572–7584 | 91 | 33,710,024 | 110,203 |

The E197 reland arm completes all 12 launch dates in 24,514,443
movement checks. It records 356,332 distinct reland states grouped by
frame and fall profile. None reaches any of the 1,000 exact E345
release gates with a favorable return. The maximum X before a
westward reversal by 7631 is X956.5625 even when all grounded
speed changes are granted in air. This keeps the first reland
west of the lip within the relevant release window.

No new movie qualified for a timing replay. The direct result covers
both fixed starting positions. The reland result covers the E197
window starting on 7584. Earlier relands from E310 and a purely
grounded prelock approach remain open.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
mkdir -p local/experiments/E356
for stage in direct reland; do
  python3 -B experiments/E356-four-two-prelock-jump-composition/prelock.py "$stage" \
    > "local/experiments/E356/$stage.json"
done
python3 -B experiments/E356-four-two-prelock-jump-composition/prelock.py report \
  | diff -u experiments/E356-four-two-prelock-jump-composition/evidence.json -
```
