# E086 — Build camera separation inside the upstream tall pipe in 4-2

R000 starts playable 8-1 at 7933. E017's faster retained route enters the source pipe at
7163 with destination 47/0. Its same-route earlier gate conditionally requires source
entry by 7159 and the final World 8 pipe by 7710. An actual playable 8-1 earlier
than 7933 and a complete original-start calibrated finish below 17868 are the scores.

Start from the earlier ordinary route in E042 after 7082. It is at X1204.3125/Y112
with raw and cached X speed40, camera1092, and destination47/0. Its successful
tall-pipe normal jump is already at X1276.75/Y64 on 7111, but retains only
112.75 pixels of camera separation and loads the wrong destination on 7132.
The region needs an increase in separation earlier than E077's attempted
rebound at the X1344 source pipe.

At the previous X1152 pipe, E042 used a short descending foot contact, a
two-update Left+B reversal, then B-only to produce twenty consecutive
rightward one-pixel ejections while the camera was fixed. The start floor
and pipe top both stand 64 pixels higher at the X1248 obstacle. The
horizontal approach is only one pixel farther from the edge. The same type
of descending foot collision may enter the pipe's body before the ordinary
side collision stops movement. The tentative critical pose is Y69–71 with
a nonnegative vertical speed and pre-collision X≥1237. A rightward
position correction requires the moving-direction and actual-speed
conditions of `ImpedePlayerMove`. Check the horizontal correction and
the resulting support directly in the stock emulator. A useful series of
corrections can earn a separately bounded running exit and a source-pipe test.

Relevant PRG0 source includes `JumpSwimSub`, `X_Physics`, `LandPlyr`,
`ImpedePlayerMove`, `ScrollHandler` and `ParseRow0e`. E042's retained
ordinary second-pipe evidence supplies the loaded metatiles X1248–1279 and
the plant's observed phase. `0x0750/0x0751` and actual loaded room readiness
will distinguish later movement from a usable warp.

## Fixed contact scout

- Use the complete native-replayable E042 `direct-pipe/candidates/ordinary.fm2`
  from its original start. SHA-256
  `fd06a942ee42395cb609cf66f48dda032b913c6b01c006c2196ae5d5d1a112b7`.
- Run Right+B unless otherwise specified. Use the two updates immediately
  before the jump for Left+B. The jump is on 7085–7087, with four to eight
  held A updates. Test uninterrupted Right steering and a single Left
  pulse on either of the first two jump updates. Continue Right+B with
  A released until two Left+B updates beginning on 7096–7100.
- For the tighter shoulder arrival, use the same grounded preparation and
  take off on 7085 or 7086 with A held 5 or 6 updates. From the second
  airborne update brake with Left+B for one to three updates and coast
  with B-only until five, six, seven or eight updates after takeoff.
  Retain the specified A hold throughout. Resume Right+B, then use the
  same two-update Left+B switch on 7097–7100.
- Include one source-ranked history with RB7083, B7084, LB7085, LBA7086–7088,
  RBA7089–7090, RB7091–7098, LB7099 and B-only thereafter. The source predicts
  pre-collision X1242.4375/Y70 on 7098 and X1247.3125/Y80 after 7104, subject
  to actual collision order and plant survival.
- Run B-only afterward through the inclusive horizon 7114. Controller 2,
  reset commands, and all other rows stay inherited. All 418 changed
  histories use a full-state native restoration check. The update ceiling
  is 20,522 including the original prefix and comparison. Keep full
  after-frame observations from 7093 to 7114 in ignored local storage.

Score true grounded support inside the pipe, consecutive positive
corrections with fixed camera, and same-frame destination. Record exact
X, speed, collision bits and side timer. Continue only from a measured
interior state with enough time for a meaningful source-pipe attempt.

```sh
python3 experiments/E086-four-two-tall-pipe-offset/scout.py
python3 scripts/try_inputs_v2.py --config local/experiments/E086/generated/scout.json \
  --movie experiments/E042-top-clip-force-phase/direct-pipe/candidates/ordinary.fm2 \
  --out local/experiments/E086/scout-001 --timeout 240
```

## Results

All 418 changed histories and the restoration control completed. Five reach
the Y80 body support on 7104. The source-ranked history matches the predicted
X1247.3125/Y80 on that frame, with raw speed0, cache2, force104, facing and
moving left, collision253 and camera1130. Its output then advances by one
pixel per B-only update through X1257.3125 on 7114. The camera stays fixed
and the side timer remains16. The support is lower than the normal top
landing at Y64 and begins seven updates earlier than that landing.

## Test the interior and western exit

Use two exact full histories from the scout. From the source-ranked contact,
branch after 7104 at X1247.3125/Y80. From the adjacent western contact
`j7085-h5-pnone-l7098`, branch after 7103 at X1244.4375/Y80 with collision254,
raw and cached speeds0, force100, and facing and movement left. The west
version can rise farther from the Piranha. Compare actual survival and speed
through the pipe, landings on the far step and the lead at the source.

For every initial exit from the first editable frame through 7117, keep
B-only until departure. Try fresh A held for 1, 4, 7, 10, 14, 20 or 26
updates. The departure mask is Right+B+A, A alone, Left+B+A or Left+Right+B+A.
Use Right+B thereafter, preserving the chosen A hold. Separately test no
jump with immediate Right+B, one initial LR+B followed by Right+B, or
seven alternations of LR+B and Right+B. Keep the original controller 2
and reset rows. Run 403 inside and 434 western histories through 7165,
with one automatic parent comparison and one restoration per batch. The
limits are 31,809 and 34,135 updates, respectively.

This fixed screen measures the first correct-destination alignment. It
earns a separate Down and full timing continuation only if an actual
competitive pose reaches the mouth by the deadline. Replay the successful
scout witness unchanged from the original start in pinned FCEUX through
7114 and compare its same-frame correction states.

```sh
python3 experiments/E086-four-two-tall-pipe-offset/recover.py
python3 scripts/try_inputs_v2.py --config local/experiments/E086/generated/recover-inside.json \
  --movie local/experiments/E086/scout-001/candidates/source-ranked-contact.fm2 \
  --out local/experiments/E086/recover-inside-001 --timeout 240
python3 scripts/try_inputs_v2.py --config local/experiments/E086/generated/recover-west.json \
  --movie local/experiments/E086/scout-001/candidates/j7085-h5-pnone-l7098.fm2 \
  --out local/experiments/E086/recover-west-001 --timeout 240
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E017-acceleration-physics/physics/trace.py \
  --movie experiments/E086-four-two-tall-pipe-offset/candidates/tall-pipe-body.fm2 \
  --out local/experiments/E086/fceux-contact-001 --start 7093 --end 7114
```

## Measured exit and independent replay

Both exit batches completed with their restoration checks. At the conditional
7159 source deadline these are the furthest active states still carrying
destination47/0 with camera at or below1216.

| Exit | Frame | X/Y | Raw speed | Camera X | Distance to mouth X1348 |
| --- | ---: | --- | ---: | ---: | ---: |
| Inside, ground run | 7159 | 1329.125/128 | 40 | 1204 | 18.875 px |
| Western, fresh jump | 7159 | 1330.5625/139 | 40 | 1207 | 17.4375 px |

Nine inside exits reached the far step. Neither batch reached qualifying
source-mouth alignment through 7165. The short western jump dies near the
plant on descent, while a longer jump survives and recovers speed after losing
time in the air. The actual exit deficit leaves no qualifying Down-entry
continuation in this family.

Pinned FCEUX agrees with all 572 shared field comparisons over 22 frames
from the original start. It verifies the Y80 foothold at 7104 and ten
successive one-pixel moves while raw speed and camera position stay fixed.
The selected [body-contact movie](candidates/tall-pipe-body.fm2) retains
that interaction. Across all three batches there are 1,255 changed input
histories. No earlier 8-1 or complete run time was observed.

`python3 experiments/E086-four-two-tall-pipe-offset/catalog.py`
rebuilds the [compact evidence](evidence.json) from the ignored observations.
