# E465 · Change the stacked-brick route’s first 4-2 source contact

R000 is the time benchmark. E463's original-start plant-free
movie has X1207.8125/Y112 after 7099, raw speed 40, camera X1076
and destination 47/0. Its 7101 A18 jump reaches X1332.8125 on the
source top on 7149. E463's 7100 A18 alternative clears the tall
pipe at the same pace but has Y132 before the source on 7148.
It enters a deeper collision row at Y136 when the first foot
reaches the source on 7149. A one-update change in release may
move this arrival into shallow support, or confirm why the earlier
descent cannot start a useful late camera hold. E455 and E460
used the faster E447 cap line and did not use these starts.

## Bounded comparison

1. Authenticate the original-start E463 FM2, its FCEUX and native
   full-RAM overlap and the stock loaded geometry. Branch after
   7099 with the near jump and the vine held fixed. Replay fresh A
   on 7100 or 7101 with holds of 1–40 updates. Compare the recorded
   E463 7100 A18 descent and the unchanged 7101 A18 control.
   Use Right+B throughout. Preserve simultaneous direction and
   controller 2 semantics and FM2 commands. Allow at most 80
   histories and 14,000 emulator advances through 7163.
2. Record tall-pipe clearance, plant state, first source stop and
   first shallow source support. Score live X with destination
   47/0 and camera X1216 or earlier. From up to four downward
   states on 7146, take one near the shallow/deep transition and
   one representative later descent per launch. Verify 14 ordered
   movement pairs against each selected replay. Search each with
   the E450 terminal foothold allowance and at most six million
   transitions, with camera X1216 as the ceiling. A first reset
   needs enough horizontal pace to reach X1348 before the foot
   probe by 7160. Include the generous terminal position bounds
   for the 7153 and 7154 first west stops and the best east stop.
   For later first stops, check whether the preceding right-foot
   sample must already overlap the pipe. Use the solid loaded
   rows and the maximum dry Y step. Grant a fresh A from shallow
   support in each vertical speed class, and test all continuous
   A holds from one through 40 to bound the earliest return.
3. A camera-safe mouth earns actual Down and a continuation to
   World 8 by 7710, playable 8-1 by 7912, and calibrated displayed
   axe timing. Otherwise pin at most one real differently timed
   flight that clears the tall pipe and changes source support
   while preserving 47/0 at camera X1216. Keep trial and replay
   traces under ignored `local/experiments/E465/`.

## Results

The 80 A-hold histories took 12,347 native updates. Thirty-five
histories per launch cleared the tall pipe. A18 on 7100 confirmed the
archived first stop on 7149. Adding one update of A reaches shallow
Y128 support at raw 40 on 7149. A20 makes the same support and
independent FCEUX from power-on matches all 65 observed native
samples. The [A20 movie](candidates/earlier-stacked-source-support.fm2)
clears the tall side one jump update higher than the retained E463
movie, at X1235.3125/Y65, and reaches X1347.8125 at camera X1216
on 7155. It preserves E463's cap pace and the 131-pixel camera gap.
No tested movie reached the camera-safe mouth. The latest observed
first source stop occurred on 7150.

Four distinct ordered descents completed **1,154,028** transitions.
The farthest camera-safe top support was **X1347.9375** on 7156.
No ordered path reached a qualifying mouth. The generous terminal
position bound places the rightmost possible finish of a 7153
first west stop at **X1347.9375**, one sixteenth short. A 7154
stop is the first with enough distance in that pace-only calculation.
The best possible first east stop is X1344.9375 at the terminal probe.

For the ordinary dry approach to a first stop on 7154 or later,
the five-pixel maximum downward step means Mario's preceding
Y is at least 128. At X1332 or greater, his right foot would
already sample solid pipe terrain. If he first lands on the
shallow top and hops, the earliest dry return needs 21 updates.
That exceeds the 7160 gate from the earliest shallow support on
7149. If the preceding foot is still west of the pipe, grant
X1331.9375, the full capped step, the west correction and generous
recovery through 7160. Even the earliest such pace-eligible reset
on 7154 can then reach only **X1338.5625**. These bounds use the
measured E463 pace, ordinary dry movement and the loaded source
terrain. The experiment yielded an earlier tall-pipe jump without
a timing gain.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
python3 -B experiments/E465-four-two-stacked-source-height/height.py \
  | diff -u experiments/E465-four-two-stacked-source-height/evidence.json -
```
