# E310 · Reach the 4-2 warp roof through the lower stairs

E122 starts playable in the intended warp room on 7236, enters the
World 8 pipe on 7711 and starts playable 8-1 on 7933. The timing
target is an actual World 8 pipe latch by 7710, followed by earlier
playable 8-1 and an earlier calibrated displayed axe. A faster stair
contact alone is a setup observation.

## Exact staircase test

Use the pinned E122 `world-eight-7711.fm2` through frame 7465.
Mario is at X554.5625/Y32 on the raised mushroom platform, facing
right with raw and cached speed 40 and horizontal force 88. Keep
Right+B on 7466–7560 and add A on exactly 7466, 7513, 7525 and 7537.
These are four single-update A presses. Restore the inherited rows
from 7561 onward. Preserve controller 2 and all movie commands.

The arithmetic uses the E155 movement order with the loaded E025
warp-room terrain. It matches 176 unchanged E122 updates on
7421–7596. The four-tap route predicts full-speed footings at
X667.0625/Y128 on 7510, X697.0625/Y96 on 7522, X727.0625/Y64 on
7534, and X757.0625/Y32 on 7546. This last sample is the first
horizontal chance to reach the main roof with the right foot and
is 14 updates before E122's roof landing. The original X pace can
still trigger the warp on 7596. E123 and E146 change the opening
floor and lower entry steps. E101 starts its later lower-step
comparisons after 7525, past the first two new A presses.

Run this one changed schedule in the bounded native controller
harness with its direct and restored controls through 7600. Cap
this run at 8,000 emulated advances. If the native replay confirms
the predicted footing and retains the warp, independently replay
it from power-on in pinned FCEUX and compare the full RAM through
the lock. A measured main-roof support on 7546 with raw speed 40
qualifies for the follow-up below.

## Bounded follow-up from the measured roof

- **Early relanding.** On the verified staircase movie, launch from
  the roof on 7547–7559, before E122's recorded contact. Use Right+B
  and A held 1–32 updates, then Right+B through 7620. This is at
  most 416 histories. Score the actual reland and the retained
  vertical fraction. Only a dry-fall collision profile distinct
  from E162 and E206 qualifies for a grounded roof-release follow-up.
  Use the E206 collision signature and E131's recorded release
  policies with matching 7620 motion. Compare at most two distinct
  profiles, up to eight archived release continuations per profile.
- **Earlier airborne turn.** On that same movie, launch on
  7568–7585 with a 17–33 update A hold. Compare Right+B or Left+B
  on the update before launch, then Right+B until sustained Left+B
  begins on 7614–7631. Preserve A if still scheduled. Compare the
  first clean fall and any reland close to the roof edge. E197 and
  E253 begin the fresh hop on 7586 or later. E271 starts from
  grounded 7620 states and uses no new A. This arm tests at most
  11,016 distinct input combinations through 7665.

Use the E131 return allowance and E145 collision order to rank
right-pipe support. Require correct warp control and track the
phase of roof contact, first Y56–63 clearance with westward speed,
and the first Y128 support. Allow at most 1.4 million arithmetic
movement updates across both arms. Retain at most 12 leading
distinct replays across the two arms, using the native harness
through 7665 with direct and restored controls and a ceiling of
9,600 native advances. Where an earlier roof reland and strongest
right-pipe support are distinct, verify at most two selected
histories from the original start in pinned FCEUX.

A route that can still reach X812.9375 by 7710 earns at most eight
fixed returns from its exact support. Compare sustained Left+B and
Left alone, with either effective Down on 7710 or an airborne
Left+Down request on 7710. Repeat these four with Left+B on the
last horizontal update before the request. Preserve the other
inputs. Read actual World 8 latch and playable 8-1 through 7940.
An actual earlier arrival earns a separately retimed original-start
replay through the displayed axe and ending. Keep unselected
movies and bulk logs under `local/experiments/E310/`.

## Verified result

The [four-tap movie](candidates/early-main-roof.fm2) reaches all
four projected supports at raw speed 40. Original-start FCEUX matches
all 136 native RAM samples. The main roof is grounded on **7546**, 14
updates earlier than E122. X remains identical to E122 throughout
the window, and warp control 6 and camera X770 still occur on 7596.

The 416 early-jump histories produce 20 roof fractions at 7620.
Checking the exact fall signature for all 256 fraction bytes yields
only the two profiles already covered by E162 and E206. The planned
continuation for a new profile therefore does not earn a replay.

The 11,016 earlier airborne turns produce 1,140 distinct right-pipe
supports. The 12 selected native histories match all 1,428 modeled
movement updates. The two selected pinned replays each match 120
full-RAM samples from native. The [near-lip movie](candidates/near-lip.fm2)
relands on the roof at X917.0625 on 7610 and runs through
X954.5625/Y32 at raw 40 on 7625. The [best pipe support](candidates/support.fm2)
reaches X951.5/Y128 at raw −14 on 7656. Even with two extra raw
speed units of westward acceleration per update up to the cap,
it projects X826.25 at the deadline, **13.3125 pixels short**.

The strongest westward-clearance history reaches X959.1875/Y63
on 7640. Its actual right-pipe landing is X950.5 on 7657 at
raw −15, leaving an optimistic X827 on the deadline. No changed
history qualifies for the World 8 timing return, and no earlier
playable split or finish has been measured. [Compact evidence](evidence.json)

```sh
python3 -B experiments/E310-four-two-early-main-roof/stairs.py pilot
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E310-four-two-early-main-roof/candidates/early-main-roof.fm2 \
  --out local/experiments/E310/fceux-pilot-001 --start 7465 --end 7600
python3 -B experiments/E310-four-two-early-main-roof/stairs.py follow
for case in support near-lip; do
  QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
    python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
    --movie "experiments/E310-four-two-early-main-roof/candidates/$case.fm2" \
    --out "local/experiments/E310/fceux-$case-001" --start 7546 --end 7665
done
python3 -B experiments/E310-four-two-early-main-roof/stairs.py report \
  | diff -u experiments/E310-four-two-early-main-roof/evidence.json -
```
