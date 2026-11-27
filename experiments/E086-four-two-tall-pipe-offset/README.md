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

Pending the bounded contact scout.
