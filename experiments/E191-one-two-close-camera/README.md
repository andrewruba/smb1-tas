# E191 · Start the 1-2 return from a camera-close middle pipe

## Starting state and hypothesis

R000 enters the World 4 pipe on 3766 and reaches playable 4-1 on 3981.
The measured earlier entry gate is 3758. E188 loads the correct warp on
3709 but carries about 130 pixels of separation from the camera. Its
closest real Down is still 22.9375 pixels east of the pipe mouth at 3758.

The middle pipe ends at X2943 and Mario's left foot samples integer X+3.
He can still stand on this pipe through X2940.9375. The Warp Zone mapping
loads when the camera reaches X2816. At integer separation 124 or less
the mapping can load while Mario remains supported, avoiding the long
airborne turnaround. E098 verified that contact from its own route. Its
best separation-124 roof arrival was at X2824.0625 on 3669, and its
grounded reversal began on 3723. It missed the earlier entry.

E184 reaches a different grounded Y64 state after 3585 at X2686.25,
camera X2563, raw speed1, and force204. The moving direction is right and
Mario faces left. The scrolling delay expires on 3600. Holding back before
camera motion begins reduces separation. This earlier branch and the
already-mismatching facing may let Mario recover running speed sooner.
Test a grounded camera setup from that state, then replay the actual
middle-pipe approach and return if a competitive roof state survives.

## Bounded arithmetic and playback

Validate E017's existing grounded movement calculation against the 23
read-only E184 FCEUX observations from 3586 to 3608. The arithmetic ranks
input movies. Side support and camera motion are measured in the native
NES game. Before camera motion, on 3586–3599, enumerate every Right+B or
neutral sequence, and sequences with one separate Left+Right pulse of
one update or two consecutive updates. The finite family contains
184,320 schedules. Discard predicted backward travel and any 3599 state
outside integer separation 123–129.

Rank each distinct remaining movement state after 3599 under three
recovery profiles through 3684: uninterrupted Right+B, one Left+Right
then Right+B while raw speed is 11–22, and two Left+Right then Right+B
while raw speed is 14–22. Repeat the selected pattern while its speed
window permits a new pulse. Rank by first running arrival at X2824 and
retain the eight fastest states per predicted separation and profile.
Replay at most 168 selected changed histories, plus a continuous running
control and the automatic parent and restore, through 3684. The ceiling
is 20,514 native updates. Compare actual camera separation, roof support,
speed, collision timer and time to the usable takeoff band.

For a competitive roof state, separately define a finite landing and
grounded reverse screen. Measure the actual World 4 pipe input and
playable 4-1 against 3981. Verify selected findings with original-start
pinned FCEUX. The path `local/experiments/E184/phase-wall-fceux-001/trace.csv`
comes from the pinned E184 `shifted-wall-approach.fm2` replay through
4010. Generated files for this experiment are under ignored
`local/experiments/E191/`.

```sh
python3 experiments/E191-one-two-close-camera/approach.py
python3 scripts/try_inputs_v2.py \
  --movie experiments/E184-one-two-entrance-acceleration/candidates/shifted-wall-approach.fm2 \
  --config local/experiments/E191/approach.json \
  --out local/experiments/E191/approach-001
```

## First approach result

The initial model ranked 184,320 schedules and selected 168 changes plus
the continuous-run control. Its separation-124 model leaders predicted
running in the roof band on 3667–3670. All 169 changed native movies
reached the band, but the smallest actual separation was 128. The lead
from `sep128-p2-r7` reached X2824.1875/camera X2696 on 3661. That roof
state is still four pixels wider than the supported activation target.

The missing effect is wall contact while the player stalls. For example,
the [recorded stall](candidates/wall-timer-refresh.fm2) reaches raw speed
zero on 3586. The real wall moves Mario
right from X2686.25 to X2687.25 and refreshes the scroll timer to 16.
Several neighboring preparations keep triggering that correction. The
flat movement model leaves X fixed when speed reaches zero. Its inherited
motion checks pass, but it overstates the clearance for those changed
histories. Compare the model offset and native contact at the first
changed update before using a close-camera prediction.

## Follow-up: keep eastward movement through the wall contact

Apply the same finite preparation and recovery profile model from the
same branch. Require raw speed of at least 1 after **every** preparatory
update. Rank only predicted separation 123–126 and keep the eight
fastest states per width and profile. The replay traces the wall timer
on every update through 3608. A timer reset or changed separation is a
native result, even if the arithmetic predicts a faster roof arrival.
Count the actual earliest zero timer and the number of wall refreshes
before scoring usable grounded roof width.

Use uninterrupted Right+B as the model's control. Include two distinct
observed-control transfers from E098's pinned `grounded-warp.fm2`: copy
its 3586–3666 inputs at the original updates or one update earlier from
the E184 branch, and then continue Right+B through the horizon. This
tests the longer continuous Left+Right drift that E098 used to avoid a
stall. At most 99 changed movies plus parent and restored control run
through 3684, with a ceiling of 13,584 native updates.

```sh
python3 experiments/E191-one-two-close-camera/clearance.py
python3 scripts/try_inputs_v2.py \
  --movie experiments/E184-one-two-entrance-acceleration/candidates/shifted-wall-approach.fm2 \
  --config local/experiments/E191/clearance.json \
  --out local/experiments/E191/clearance-001
```

### Clearance result

The corrected rank yields 90 distinct predicted movement states at
separation 124, 521 at 125 and 682 at 126. No strictly positive
preparation reaches predicted separation 123. The 72 selected schedules
at those three widths match the predicted integer separation at the roof.
Together with the two E098 input transfers and the running control, the
native batch completes 75 changes. Twenty-six reach the launch band at
actual separation 124. The best strictly positive model leader reaches
X2824.6875/camera X2700 on 3669. The one-update-earlier E098 input transfer
reaches X2826.4375/camera X2702 at raw speed40 on that same update, giving
2.375 pixels of position and two pixels of camera lead over E098's earlier
separation-124 roof pose. Pinned FCEUX confirms the
[camera-close roof arrival](candidates/camera-close-roof.fm2).

## Follow-up: test the camera-close return at the actual pipe

Use the earlier E098 transfer's exact original-start movie after 3667.
Mario is grounded at X2821.4375/Y64, raw speed40 and camera X2697. This
position still supports a fresh jump on 3669–3671. Try those three
takeoffs and A holds of 1, 2, 3, 4, 6 or 8 updates. Use continuous Right+B
for a running approach, or prepare with one Left before takeoff, use
Right+A during the hold, and coast until braking. Then apply
Left+Right on 3710–3716 and continue Left+B. A second Left+Right on
the seventh or ninth following update can reset a slow grounded skid
through the game's animation and facing check. Compare those two pulse
times and the one-pulse control. The common return hop uses Left+B+A
on 3738–3743.

Include three E098 return inputs as controls on the new prefix: the
original late schedule, one update earlier, and one update earlier with
that same return jump. All 759 changed movies use Down alone on 3758
and omit other Down inputs through 3767. Restore and replay the parent.
The native horizon is 4010, with a ceiling of 264,690 frame updates.
Measure grounded support and correct warp mapping, grounded westward
movement, the correct floor-height pipe event on 3758, and actual
playable 4-1. The mouth requires effective Down and both feet within the
matching pipe tiles, including X at most 2860.9375 at this height. An
earlier playable event must beat 3981. Verify and carry a qualifying
movie from the original start to the calibrated displayed axe.

```sh
python3 experiments/E191-one-two-close-camera/return_to_warp.py
python3 scripts/try_inputs_v2.py \
  --movie local/experiments/E191/clearance-001/candidates/transfer-e098-1.fm2 \
  --config local/experiments/E191/return.json \
  --out local/experiments/E191/return-001
```

## Timing result and verification

Of the 759 changed returns, 596 load the correct warp, including 518
supported activations. The [earliest supported activation](candidates/early-supported-activation.fm2)
is on 3715 at X2940.4375/Y128, camera X2816 and raw eastward speed24.
This is one update earlier than E098's fastest supported activation.
Thirty-three movies reach a grounded leftward state with the correct
mapping. None enters the World 4 pipe on its actual 3758 Down input or
starts playable 4-1 by 4010.

The [best return](candidates/closest-grounded-return.fm2) starts grounded
westward motion on 3722 at X2939.9375/Y128 and raw speed −2, one update
before E098's corresponding reversal. An unobstructed calculation that
grants two raw speed units of leftward acceleration on every update,
capped at raw −40, reaches X2871.3125 on 3758. This is 10.375 pixels east
of the mouth limit and three pixels closer than E098 under the same
assumptions. At a comparable starting position and speed, the projection
would still need five more updates. The fixed hop on 3738 starts with
cached speed15 and uses the airborne walking cap of 24. On the actual
Down on 3758, Mario is at X2903.3125/Y103 and raw −24. This is 42.375
pixels east of the limit and is the westmost actual Down anywhere in the
screen with the right warp mapping. No correctly mapped deadline sample
has Mario at Y128.

The three native batches total 1,003 changed episodes, 1,002 distinct input
movies and 296,412 frame updates including controls. Four original-start
FCEUX 2.8.0 replays match all 222 compared 2 KiB RAM snapshots. Both warp
return replays include the actual Down and continue through 4010. The
[evidence bundle](evidence.json) lists the input, toolchain and trace
hashes, the arithmetic ranks, the measured checkpoints and the exact
projection. Reproduce each pinned replay with
`experiments/E105-eight-four-nearer-fish/verify.py`, a fresh `--out`
directory, `SDL_VIDEODRIVER=dummy`, and the settings below.

| Movie under `candidates/` | `--start` | `--end` | `QT_QPA_PLATFORM` |
| --- | ---: | ---: | --- |
| `wall-timer-refresh.fm2` | 3585 | 3684 | `minimal` |
| `camera-close-roof.fm2` | 3585 | 3684 | `offscreen` |
| `early-supported-activation.fm2` | 3667 | 4010 | `offscreen` |
| `closest-grounded-return.fm2` | 3667 | 4010 | `offscreen` |
