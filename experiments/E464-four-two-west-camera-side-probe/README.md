# E464 · Reach the west-camera 4-2 side probe with a fractional step

R000 is the record reference. The latest correct source timing is
still 7161, with World 8 on 7711 and playable 8-1 on 7933. A
converting 4-2 brick route needs X911.625 at raw 40 and 132
integer camera pixels on 6982, an intended 47/0 source by 7160,
World 8 by 7710, playable 8-1 by 7912 and the calibrated
displayed axe from power-on.

E179 starts the first deep foot at X791.875 with camera X680
on 6914, then reaches X797.8125 by 6920. E458 varies inputs
after 6909 and only gets to X797.9375 before the left-side
probe on 6921. E329's direct zero-speed handoff could start
one sixteenth farther east, but it still falls two sixteenths
short before either side update. The first running foot might
use the remaining pre-ejection fraction from an earlier force
preparation. A positive two-sixteenth step could reach the
left probe, avoid the usual west correction and let the second
side update handle the next contact.

Brush order matters. ImpedePlayerMove declines a left-side
east correction at positive speed, while still clearing the
left direction bit. ImposeFriction can brake a positive
speed when the pressed direction is masked. Test both side
samples with the actual saved facing, speed and force. The
hypothesis concerns stock NES gameplay and ordinary controller
inputs.

## Bounds

1. Authenticate the E179 power-on control, the E329 terrain
   and vertical recurrence, and all 64 controller-reachable
   E218 force variants at 6896. The archive movies share
   X748.0625/Y112, raw 40 and camera X636. Compare all eight
   horizontal and B masks from 6897 to 6914, holding A on
   6898–6908. Reject precontact terrain other than ordinary
   6897 shelf support and the first deep foot on 6914. Keep
   first post-correction camera X680 and pre-correction X at
   least X792.8125. Prune only when capped movement cannot
   reach that minimum. Preserve distinct collision and force
   states. Allow up to two million exact advances and 120,000
   states per layer. Verify the opening against the observed
   E179 samples on 6909–6914.
2. Compare all eight horizontal and B masks through the six
   remaining deep feet and both side checks on 6921 and 6922.
   Keep valid and sign-incompatible probes distinct. Score
   X before and after each side, movement, and the timer.
   This uses the same model budget. Preserve actual controller
   recipes with each novel contact. Allow up to four original-
   start witness replays through 6982, including one control
   if necessary. Require an actual X680 left probe or an
   improvement over the E179 position at the first side
   before keeping a diagnostic.
3. If the exact opening admits a novel useful contact, replay
   up to four contact leaders with controlled restart choices.
   Use Right+B, a one-update delay, or four Left+Right+B
   updates from 6933 or 6934, and a single A on 6944 or 6946.
   At most 32 native controller schedules and 33,000 native
   advances through 6982. Record first Y112 support, the last
   held X, and bridge position and separation independently.
   A jointly qualifying bridge earns a source continuation.
   Preserve simultaneous directions, controller 2 and FM2
   commands. Keep bulk data in ignored local/experiments/E464.

Compare the strongest capped bridge recipe with the same
6933–6946 restart and jump inputs on unchanged E179 contact.
Add one native matched tape through 6982 within the existing
budget. Prefer a live raw-40 bridge when selecting the
retained recovery.

## Results

The model matches 14 sampled E179 updates and completes
**588,576 exact movement and collision checks**. The 64 root
phases give 889 first-foot states at camera X680, including
256 at X791.9375. That coordinate is **1/16 pixel** east of
the pinned E179 control. On 6920 it carries to X797.875 at
raw speed zero, one sixteenth farther east than E179.

Power-on FCEUX verifies both new left-side probes. The
selected prefix advances 2/16 pixel into integer **X798 on
6921**, then reaches **X798.1875 on 6922**. The collision mask
clears Left on both frames. Incoming raw speed is positive,
so both probes avoid the old west corrections and the timer
runs down to 15 and 14. Each date has 320 left-probe input
transitions in the bounded model. None produces an east
correction or refreshes the timer. Even allowing two raw
speed units of acceleration per update, the strongest
brush through ordinary Y112 support is bounded at
**X811.8125** before the final timer expires, 3/16 pixel
short of a full 132-pixel hold at camera X680.

The 16 restarts and one matched comparison use **15,598
native advances**, including both restoration controls.
The [retained raw-40 bridge movie](candidates/west-side-fraction.fm2)
holds Right+B after the two probes, uses Left+Right+B on
6934–6937 and jumps once on 6946. Its raw speed is 12 at
lower support on 6933, versus 9 for E179 with the same
restart. It reaches X805.25 at its last held update on
6935, with 125 integer camera pixels. This is three more
camera pixels than E179 with its inherited restart.
Pinned FCEUX reproduces all 28 sampled native states of
the selected recovery.

| Bridge on 6982 | X | Raw speed | Camera gap |
| --- | ---: | ---: | ---: |
| E179 inherited restart | 865.1875 | 24 | 122 |
| E179 contact with the same restart and jump as E464 | 852.3125 | 36 | 119 |
| E464 west-side contact and restart | **904.1875** | **40** | **125** |

The earlier fraction crosses a real probe threshold and
supports a faster bridge from the west-camera route. The
retained bridge still needs 7.4375 position pixels and
seven camera pixels. No candidate qualifies for an earlier
source or World 8 timing replay. A native slow route made
a later side hold with camera gap 126, at X853.5625 and
raw speed 8 on 6982.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E464-four-two-west-camera-side-probe
python3 -B "$experiment/probe.py" --pin | diff -u "$experiment/evidence.json" -
```
