# E544 · Reach the last safe source sixteenth on the early vine route

R000 is the displayed-axe reference. Pinned E540 leaves the
source Piranha absent and reaches X1324.5625/Y120, raw 40
and camera X1193 on 7146. It is grounded at X1347.0625 and
camera X1216 on 7155. Its E450 comparison grants a first
west reset as late as 7152 and a shallow X1347.9375 on 7156,
one sixteenth before the mouth. The provisional late reset
and final brake are favorable motion effects. Test which
ones are actually available from these controller rows.

## Bounds

1. Authenticate the original-start E540 and last-safe E537
   observations. Use the verified `PlayerCtrlRoutine`,
   `X_Physics`, `JumpSwimSub`, `ScrollHandler`,
   `DoFootCheck`, and `HandlePipeEntry`. Validate ordered
   movement and actual camera, raw speed and feet through
   7160 on the unchanged E540 tape.
2. From E540's actual 7146 descent compare the effective
   dry horizontal and B inputs independently. Compare all
   ordinary no-jump ground effects, preserving opposing
   directions. Keep distinct exact grounded or airborne
   motion, X, force and Y phase. The fresh-A route from an
   actual Y128 support cannot return to the mouth by 7160
   in this open head corridor, as measured in E529. Stop
   a branch at its first side mask change and measure the
   actual first correction separately. Condition the 7160
   follow-up on the post-correction position, even granting
   the favorable E450 preterminal recovery. Score the best
   safe shallow X and earliest date, with actual stock Down
   on or before 7160. Screen for clear-side trajectories
   through the first necessary integer camera crossing and
   record the smallest saved positive scroll separately.
   Allow 12 million ordered input checks and 250,000 live
   states per layer. Report unfinished dates as such.
3. Export up to four selected changed controller paths.
   Prioritize an actual safe mouth or a first reset that
   improves the return allowance, then a fractional gain
   at camera X1216. Preserve both controller ports, all
   commands and simultaneous directions. Use 24,000 native
   advances at most and independently replay one useful
   winner from the original start through room entry. A
   valid 47/0 latch by 7160 earns the World 8 check by 7710,
   playable 8-1 by 7912 and calibrated displayed axe.
   Keep bulk outputs under ignored `local/experiments/E544/`.

## Results

The clear-side comparison matches all 14 original E540
updates, then completes **3,154,132** exact input effects.
An initial search reached the width cap on 7157. The
completed pass stops carrying settled Y128 cases after
scoring 7157. Even moving west at cap, those cases keep
a foot on the pipe through 7160. Clear-side movement
cannot exceed the starting 131-pixel camera gap, so the
last safe integer column remains 1347.

The three native schedules and restored control take
7,216 advances. One reaches **X1347.9375/Y128 on 7156**
at camera X1216 and raw 37, matching the last safe
sixteenth from E540's favorable bound. The first reset
arm instead reaches **X1333.4375/Y136 on 7150**, raw zero
and side timer 16. The selected reset remains **5.4375
pixels** short of the mouth even with favorable recovery.
The 7151–7152 first resets granted by the earlier
relaxation do not occur on these measured dry inputs.

The [pinned Down replay](candidates/early-vine-boundary-down.fm2)
uses six neutral updates on 7147–7152, Left on 7153,
neutral on 7154–7155 and Left+Right on 7156. It enters on
**7157** at X1348.9375, camera X1217 and saved scroll +1.
The source initially retains 47/0. On 7158 camera X1218
selects 66/8. The original-start movie confirms entrance
8 and matches all 15 native samples. This enters one
update earlier than E537's diagnostic with two fewer
saved scroll pixels. No verified case retains 47/0
through the earlier descent. The first minimal Qt
launch timed out with zero samples. The same movie
completed with the offscreen setting.

[Compact evidence](evidence.json)

```sh
set -o pipefail
experiment=experiments/E544-four-two-early-vine-boundary-inputs
python3 -B "$experiment/brake.py" | diff -u "$experiment/evidence.json" -
```
