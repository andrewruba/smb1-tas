# E435 · Carry an extra pixel into the 4-2 source pipe

Parent record R000. The original-start E311 control and E289 wider
entry both latch the intended source pipe on 7161 at X1348.9375,
retain 47/0, enter the World 8 pipe on 7711 and reach playable 8-1
on 7933. E311's camera is at X1216 during its descent. E289 retains
133 pixels of separation and holds its camera one pixel farther
west. That separation has room for integer X1349 with camera X1216.

E289's grounded screen fixes the 7151 position and force. E332 grants
all cap force phases for E311 on its tighter camera and scores only
through 7160. E424 checks the ordinary approach from the shelf for
the same early deadline. This comparison measures a different 7151
landing force on the wider route and scores retained position at the
actual 7161 latch.

## Original-start inputs and predicted state

Use [E289's wider camera entry](../E289-four-two-wide-source-brake/candidates/wide-camera-entry.fm2).
Match its prelanding prefix to the original-start
[E286 wider route](../E286-four-two-airborne-clip-recovery/candidates/wider-shelf-force.fm2),
and match the entire 2 KiB RAM observation on 7151 where the archives
join. Also authenticate the original-start E311 control. Use pinned
FCEUX 2.8.0 with NTSC and original PPU and the verified Japan/USA PRG0.

| Movie | Saved local trace folder | Movie SHA-256 | Trace SHA-256 |
| --- | --- | --- | --- |
| E289 wider entry | `local/experiments/E289/wide-0` | `775c89808188303ad830d5720029bd5832418cefec98175c039f27b406887cd5` | `672182a7f6b18311579664eb8384c705b48fa97c1fdebb4ae4a1832ce1e75d50` |
| E286 wider shelf | `local/experiments/E288/wide` | `858009da56516f497f6eec3519ce610737a3d8c5cf7e7ebc36f083b4ddb89be0` | `24a1fc909d5a468e8f323ababeee9e194c7437d34deda29a3f3e5c55ec714e79` |
| E311 remake | `local/experiments/E311/fceux-transfer-001` | `192f82846d338f925eaf93a8cb81086429cdc2ed407f4140b370aa3c35be9b79` | `a3a4e19b8283b40b31cd1c37924ce74de6762621f87ddf471ede68fa8b267afb` |

After update 7149 the pinned wider route has X1328/Y122,
camera X1195, raw and cached speed 40, force 20, east facing and
east movement. Mario is small and descending with destination 47/0.
Apply these four controller 1 changes to E289. An update number is
one greater than the zero-based FM2 input row.

| Update | E289 input | Candidate input |
| ---: | --- | --- |
| 7150 | `R.......` | `........` |
| 7153 | `........` | `R.....B.` |
| 7154 | `........` | `.L......` |
| 7155 | `RL......` | `R.....B.` |

Keep Left on 7151, neutral on 7152, Left+Right on 7156, neutral
through 7160 and Down on 7161. Copy all other input bytes, both
simultaneous direction pairs, controller 2 and all FM2 commands
verbatim. The primary comparison makes no edits after 7155.

On 7150 the airborne coast preserves raw speed 40 and X1330.5
while retaining force 20 instead of wrapping to 248. The 7151 Left
then gives raw 39, force 48 and X1332.9375. The right foot at integer
X1344 should still find the source pipe's top on the landing update.
Use the archived block buffer and the verified `JumpSwimSub`,
`ImposeFriction`, `DoFootCheck` and `HandlePipeEntry` branches to
check this contact. Project horizontal position, camera and the
saved-scroll byte with E210's exact movement recurrence, including
the ground-facing update and running timer after both Right+B rows.
Check the E289 control update by update before comparing the changed
path.

| Update | Candidate model X | Camera | Raw speed | Force | Expected event |
| ---: | ---: | ---: | ---: | ---: | --- |
| 7150 | 1330.5 | 1197 | 40 | 20 | Airborne coast |
| 7151 | 1332.9375 | 1199 | 39 | 48 | Y128 pipe support |
| 7156 | 1344.125 | 1211 | 24 | 12 | Left+Right speed reduction |
| 7159 | 1347.9375 | 1214 | 19 | 44 | Same pipe-top support |
| 7160 | 1349.0 | 1216 | 17 | 140 | Set up zero whole-pixel Down |
| 7161 | 1349.9375 | 1216 | 15 | 236 | Intended latch with saved scroll 0 |

At the predicted latch, both feet are valid for the pipe top and its
camera is at the empirically safe E311 boundary. The projection
assumes the same support and no new actor contact or parser change.
The replay decides those conditions.

## Bounded playback and scoring

1. Use pinned FCEUX to play the unchanged and changed E289 histories
   from the original start through 7940. Compare the unchanged samples
   to E288 and E289 where they overlap. Use the existing read-only
   transition observer and capture the available player collision
   fields, timer, parser offset, destination, scroll byte and full RAM
   around 7149–7162 and through the descent. The expected first
   difference is the 7150 input and force with unchanged position and
   camera. On 7151, check the one-foot landing, Y128, grounded state and
   preserved separation. Record the earliest divergence if any
   prediction fails.
2. Score a partial gain only when the changed movie latches on 7161
   or earlier with at least X1349.0, camera X1216 or earlier, zero
   saved scroll, and destination 47/0 throughout the descent. Verify
   intended warp-room control by 7236, the actual World 8 pipe by
   7711 and actual playable 8-1 by 7933. Record the retained advantage
   in sixteenths at latch and during descent. If it replays, compare
   the full RAM rejoin and confirm the calibrated displayed axe from
   the original start.
3. After measuring the primary comparison, move its single Down from
   7161 to 7160 as a separate original-start control. Preserve all
   other inputs and compare both recipes at the end of 7159. Check
   the whole-pixel movement independently of pipe entry. The model
   goes from X1347.9375 to X1349.0 on 7160, so it stores +2 even
   though movement totals 1.0625 pixels. Compare that measured
   scroll and destination at the early latch, during descent and
   at room control. Score earlier timing only if 47/0 survives with
   the intended World 8 latch by 7710 and playable 8-1 by 7912.
4. Allow up to one additional original-start comparison, changing
   only 7150 on E289, to identify any discrepancy in the predicted
   landing. Allow no more than 31,760 gameplay advances to 7940 and
   one calibrated finish replay of at most 19,000 frames. Keep
   bulk traces under `local/experiments/E435/` and retain a selected
   FM2 only if its scored gain is confirmed.

The hypothesized lead is local to the source latch and descent.
Changing a later split or the displayed finish requires its own
observed timing result.
