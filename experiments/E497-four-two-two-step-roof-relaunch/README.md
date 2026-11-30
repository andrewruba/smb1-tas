# E497 · Check two ground steps before the 4-2 roof relaunch

R000 is the 17,868-frame displayed-axe reference. E122 and E435
reach the intended 47/0 source on 7161, playable warp room on
7236, World 8 on 7711 and playable 8-1 on 7933. E299 confirms
that the ordinary World 8 pipe path takes 56 updates to the
lives-timer write. The 7767 write misses the 7767 interval tick.
E146 bounds ordinary opening pace from the first playable room
state. E278's fractional shifts and E475's exact changed corner
steering miss the return cutoff. E471 and E486 require a new
first pipe support west of the archived 7657–7659 roots.

E429 and E430 measure eight running A8 relands on 7578 and pin
two. They can be a sixteenth east of the E374 maximum at the
same movement phase.
E469 checks these exact eight force phases with 7579 and 7580
launches. Two or three grounded updates before A allow another
fractional-force and facing preparation at the same roof pace.
Test these exact starts on 7581 and 7582 and determine whether
the resulting dry second jump produces a genuinely new return.

## Bounds

- Compare the E122 and E435 pinned source traces on 7161–7236.
  Check vertical movement, the room timer, camera, 47/0 and the
  first playable motion and timer state. Match interval cadence
  and the World 8 timer write against the pinned E299 archive.
- Start from the eight E429/E430 force phases on 7578. Keep the
  highest X by exact motion through two or three independently
  chosen ordinary ground updates. Then compare every running-
  class held A profile on 7581 and 7582 that passes E469's
  relaxed return gate. Use stock ordered downward collision
  tests, E471's X812.9375 mouth and the 7710 date. Count granted
  positions separately. Allow eight million relaxed and backward
  checks, eight million exact advances, 150,000 states per layer
  and 120 seconds. Report incomplete layers.
- Replay one original-start diagnostic at the new launch date
  if the gate has no contender. Before A use Right+B twice as
  the direct comparison and change the second step to Left+B
  to test the altered fractional brake and facing. Hold A with
  Right+B for 29 updates from 7581, then compare the inherited
  continuation through 7659. Use up to two diagnostic tapes.
  Any genuinely earlier return receives actual World 8 Down,
  playable 8-1 and calibrated displayed-axe checks in pinned
  original-start FCEUX. Preserve both ports, independent button
  masks and commands. Bulk output stays under ignored
  `local/experiments/E497/`.

## Source and handoff result

The two archived source tapes agree on ten movement and timing
fields across all 76 observations. `HandlePipeEntry` installs a
48-update descent. `VerticalPipeEntry` advances fixed Y, uses
saved scroll and decrements the change-area timer. Zero saved
scroll preserves destination 47/0. E435's full extra pixel
survives through 7209. The source X and horizontal force are
cleared by room initialization. On 7236 both start playable at
**X24/Y176, raw speed and horizontal force zero**. The only
missed input poll between latch and room control is the fixed
area initialization on 7211, as observed in E299.

The two tapes also agree on the 7711 World 8 latch, the mandatory
area initialization lapse on 7761, the 7767 lives-timer write
and the 7933 playable split. These transitions offer no fractional
transfer from a different 7161 mouth position. The later room
needs an actual earlier Down latch under the same loading path.

## Delayed roof result

The two extra-preparation dates give 160 and 641 exact launch
motion states. The geometry admits 19 running-jump timing cells.
The comparison finishes all of them in **1,311,307** relaxed and
backward checks and **1,824,922** exact moves. It admits 16,266
position/motion pairs in the downward samples. Of these, 625
reach the position maximum for their complete horizontal motion.
All remaining X values are favorable grants. No admitted pair
finds a first pipe support or bypass with enough westward travel
for the 7710 mouth. The existing E342 wall bound separately
applies to first contact with the far wall.

The two original-start FCEUX tapes both match all 81 modeled
movement updates. The single change to Left+B on 7580 puts
Mario 1/16 pixel farther west and changes his facing and stored
force. He returns to raw 40 on the next update, and both tapes
activate the warp on 7596. The shifted tape is **7/16 pixel**
farther west at the Y34 downward sample on 7635. Its westward
lead disappears with the subsequent wall contacts. It passes
below the right-pipe top without standing on it.

| 7580 preparation | 7580 X | 7635 X/Y | 7659 X/Y and support |
| --- | ---: | ---: | --- |
| Right+B | 842.0625 | 978.9375 / 34 | 956.75 / 128, right pipe |
| Left+B | 842.0 | 978.5 / 34 | 963.5 / 130, airborne |

The right-pipe control is well east of E471's X935.5 conditional
cut on that date. Neither replay earns a World 8 continuation or
an earlier split. The result covers running second launches on
7581–7582 from the measured relands.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E497-four-two-two-step-roof-relaunch
python3 -B "$experiment/relaunch.py" --pin | diff -u "$experiment/evidence.json" -
```
