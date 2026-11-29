# E277 · Land at running speed on the first eastward platform step

E263 verifies that the first 8-4 horizontal platform can add one pixel
to Mario's own motion. Its fastest combined update is 2.8125 pixels at
raw speed 29. Test whether a later running fall can combine raw speed
40 (2.5 pixels) with the full eastward carry for a 3.5-pixel update.
This is a movement test. R000 enters the first-room pipe on 15747.

## Starting state and fixed comparison

Branch from the original R000 controller movie after 15623. The pinned
E025 trace shows grounded X990.0625/Y128 at raw +40, force 216 and
facing right. Slot 4 already holds the horizontal platform, loaded on
15599. E027 measures its first positive integer step on 15728, from
X1067.875 to X1068. E076's `shore-15650-20` control walks off the shore
on 15649, then first stands on the platform 16 updates later at Y176
with raw speed 40. Its first contact includes the platform's leftward
carry on that same update.

In `RunLargePlatform`, the game tests overlap before moving the platform.
`PositionPlayerOnHPlat` then adds that update's platform step to Mario's
world X and saves it in `$03a1`. At the first eastward step, the
pre-update platform's right bounding-box edge is X1099. The horizontal
model predicts the delayed fall can first touch around X1093.75 before
the carry, inside that edge. `ScrollHandler` can consume the saved carry
on the next update, so measure X and camera separately.

On 15624 use Left+Right+B, then Left+B on 15625–15634. Use neutral until
one of five Right+B onsets, 15667 through 15671 inclusive. Keep Right+B
through 15735 and A released across the edited interval. The center
onset 15669 predicts the shore drop on 15712 and first contact on 15728.
The adjacent onsets test the same fall around both the first eastward
integer step and the following steps. Use the V2 harness with direct
and restored controls and at most 16,407 native updates. Keep the reset,
controller 2 and the other inputs intact.

Measure raw speed, full player and platform position, stored carry,
support and camera on every update. Require grounded slot 4 support,
raw speed 40, saved carry +1, the platform's own integer step +1 and
actual Mario displacement +3.5 on the same update. Replay the earliest
qualifying history from power-on in pinned FCEUX and match full RAM. If
there is no qualifying history, retain the strongest supported result.
Keep unselected movies and bulk traces in `local/experiments/E277/`.

Even granting continuous 3.5-pixel movement after the predicted
contact near X1095 on 15728, Mario would still be near X1158 on the
earlier pipe deadline 15746. The existing pipe mouth requires X1300
before the loop, equivalent to X276 afterward. E027's earlier-load
audit addresses the timing of this platform on the racing line.

## Verified result

All five trials land at raw speed 40. Two receive +1 pixel of carry on
15728. The onset 15668 trial lands one update before the carry. The
[selected onset 15669 movie](candidates/full-speed-first-contact.fm2)
receives it on the first grounded platform update. Mario goes from
X1091.25/Y172 to X1094.75/Y176, **3.5 pixels** in one update. The
platform goes from X1067.875 to X1068, crossing one integer boundary.
Mario's raw speed remains 40 and the game stores a separate +1 carry.

| Right+B onset | First support | Last support | Full-speed +1 carry |
| ---: | ---: | ---: | ---: |
| 15667 | 15726 | 15727 | |
| 15668 | 15727 | 15728 | 15728 |
| 15669 | 15728 | 15729 | 15728 |
| 15670 | 15729 | 15730 | |
| 15671 | 15730 | 15731 | |

The selected route moves the camera from X979 to X981 on contact,
then to X985 on the following update. On that following update
Mario moves 2.5 pixels and the platform records zero new carry,
consistent with the one-update delay in applying carry to scrolling.

The native restore agrees with all 112 post-branch updates. Its
unchanged route matches all 91 overlapping E076 full-RAM samples.
Pinned original-start FCEUX matches every byte on all 113 selected
updates. This measures a one-update platform contribution on the
delayed route. The first-pipe timing bound above still applies.
[Compact evidence](evidence.json) retains the positions and hashes.

## Stock route and camera timing

The original-start E025 trace shows that this is the only active
horizontal carry platform on the baseline route. The two pairs of
1-2 lifts stay at X2236 and X2476. The 4-2 lift stays at X940, and the
warp room has an empty enemy stream. The stock source streams for the
visited rooms also contain just one horizontal carry record. The two
horizontal writer branches are `XMovingPlatform` and `RightPlatform`.

In 8-4, R000 already selects the correct first-room destination `$e5`/7
on 15682 at camera X1025. E027 grants an earliest ordinary platform
load on 15566 and requires at least 120 updates before positive motion.
Even before allowing for integer rounding, `ScrollHandler` could use
positive carry on 15687 at the earliest, five updates after the measured
selection. The verified E277 camera use is on 15729 at X985. The lift
layouts therefore give no second baseline location for this horizontal
carry, and the measured first-room setup arrives after its destination
gate. The E025 trace and actor spans are included in the evidence.

```sh
python3 -B scripts/try_inputs_v2.py \
  --config experiments/E277-eight-four-running-platform-landing/replay.json \
  --out local/experiments/E277/native-001
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E277/native-001/candidates/run-15669.fm2 \
  --out local/experiments/E277/fceux-selected-001 --start 15623 --end 15735
python3 -B experiments/E277-eight-four-running-platform-landing/measure.py \
  | diff -u experiments/E277-eight-four-running-platform-landing/evidence.json -
```
