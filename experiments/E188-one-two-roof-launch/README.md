# E188 · Jump before the earlier 1-2 roof ends

## Starting state and hypothesis

R000 crosses X2688 on 3594, enters the World 4 pipe on 3766 and starts
playable 4-1 on 3981. The earlier conditional entry is 3758. The pinned
[E184 crossing](../E184-one-two-entrance-acceleration/candidates/shifted-wall-approach.fm2)
passes X2688 on 3591 and has a 5.4375-pixel lead at the end of the low roof.
At 3661 it is grounded at X2827.875/Y64 and speed40. It runs off on 3662,
before its inherited A press on 3663. The game requires support for a
fresh jump, so the inherited input misses the launch. Mario falls into
the west side of the middle pipe on 3690 at X2899.375/Y160. Speed falls
to zero and the camera stops at X2770, 46 pixels short of X2816, where
the correct Warp Zone mapping loads.

The verified block buffer shows the low roof ends at X2832. Pipe mouths
have tiles at X2848–2879, X2912–2943 and X2976–3007. The experiment tests a
fresh A while the E184 movie is still on the low roof. A suitably timed
jump may reach a pipe top at Y128 while maintaining the camera lead and
allowing an earlier running return. E087 and E097 changed the launch and
return on other roof poses. E099 and E100 also tested an inside-roof route
and earlier wall contacts. This test uses the measured E184 arrival and
ends its launch window at the last update that starts on support.

## Bounds and score

Replay the exact E184 movie through 3655, when Mario is grounded at
X2812.875/Y64, raw speed40, force120 and camera X2682. Try A starting on
3657–3662 with holds of 1, 2, 3, 4, 5, 6, 8 or 12 updates. Before launch,
hold Right+B. Compare three launch histories: keep Right+B throughout,
use Right during A and coast afterward, or add one Left immediately
before the coast launch to prepare facing. A fourth uses that last
history with Left+B on 3679–3680 to test a small brake during the descent.
Also test uninterrupted Right+B with no jump. This is 193 changed
histories plus a parent and restored check through 3730, with a ceiling
of 18,280 native frame updates.

Record actual grounded Y128 on the first or middle pipe, Mario's X and
horizontal speed, and first correct warp activation. A continuation with
usable pipe support and sufficient camera movement earns a separate
bounded return and dedicated Down test. Measure the correct World 4
pipe and playable 4-1 and verify key changed observations in pinned
FCEUX from the original start.

```sh
python3 experiments/E188-one-two-roof-launch/launch.py
python3 scripts/try_inputs_v2.py \
  --movie experiments/E184-one-two-entrance-acceleration/candidates/shifted-wall-approach.fm2 \
  --config local/experiments/E188/launch.json \
  --out local/experiments/E188/launch-001
```

Generated files and bulk observations stay under ignored
`local/experiments/E188/`.

## Launch result

The 193 changed native movies yield 43 middle-pipe contacts, 24 contacts
on the World 4 pipe before the mapping loads, and four activations.
The earliest middle support is X2908.6875 at raw speed36 on 3695.
The inherited forward continuation hits the middle Piranha on 3697.
The last usable roof takeoff, on 3662 with a two-update A hold, gives a
surviving contact at X2925.375 on 3700. Continuing Right+B reaches
correct warp control on 3709 at camera X2817. This is 11 updates before
R000 and two before E097's earlier activation. Pinned FCEUX reproduces
the [early activation](candidates/activation-leader.fm2) and matches all
55 overlapping native RAM samples.

## Follow-up: brake from the earlier middle-pipe support

Use the following exact launch movies as parents. The late contacts carry
different facing directions and accelerate differently when pressing Left.
The earliest support has room for an immediate fresh A before the
Piranha collision. On the middle pipe, grounded Left+Right can select
the walking cap and reduce raw eastward speed before a separate jump or
leftward step. Test whether the earlier camera position can be retained
while setting up the leftward return to the World 4 pipe.

| Seed | Movie ID | Branch | X/Y | Speed | Facing |
| --- | --- | ---: | --- | ---: | --- |
| `run` | `j3662-a2-run` | 3700 | 2925.375/128 | 40 | Right |
| `face` | `j3662-a2-face` | 3700 | 2925.375/128 | 40 | Left |
| `early` | `j3660-a5-trim` | 3695 | 2908.6875/128 | 36 | Left |

For each 3700 seed, start the turn on 3703–3709. Use immediate Left+B,
one Left+Right before Left+B, or one Left+Right and one neutral update
before Left+B. The first Left+B starts an A hold of 0, 1, 3 or 5 updates.
Hold Right+B before the turn for the `run` seed, and neutral for the
`face` seed to retain the leftward facing. This produces 336 changed
histories per seed.

For the 3695 seed, press Right+A immediately and hold it for 1, 3 or 5
updates, then coast until 3705–3712. Turn with Left+B, either immediately
or after one Left+Right. This produces 192 changed histories. In all
three batches, add either no return jump or a fresh Left+B+A on 3735,
3738 or 3741 with respective holds of 4, 6 or 4 updates. Both controllers
play the original prefix from power-on and only controller 1 changes
after the branch.

Every changed history gets a real Down-only input on 3758. Continue
through 4010 to test the correct pipe entry and playable 4-1, with
secondary measurements of warp activation and grounded leftward return.
The 864 changed histories and automatic parent/restoration comparisons
allow 281,765 native frame updates. A qualifying time change earns a
powered-on pinned FCEUX measurement of the playable split and calibrated
displayed finish.

```sh
python3 experiments/E188-one-two-roof-launch/return_to_warp.py
```

Run `scripts/try_inputs_v2.py` once per seed. Use the exact movie under
`local/experiments/E188/launch-001/candidates/`, the corresponding
`local/experiments/E188/return-<seed>.json`, and a new output path under
`local/experiments/E188/`.

## Return result and verification

The 864 changed returns produce 736 correct warp activations and 163
grounded leftward poses with that mapping. None of the actual Down-only
inputs on 3758 enters the World 4 pipe, and none reaches playable 4-1
by 4010. The [closest return on 3758](candidates/closest-return-at-deadline.fm2)
is at X2883.875/Y98 and raw speed −40. This is 22.9375 pixels east of the
World 4 pipe mouth limit X2860.9375, with Mario still above pipe height.

The [best grounded starting pose](candidates/best-grounded-projection.fm2)
is X2940.9375/Y128 at raw speed −16 on 3730. Grant instant leftward
running speed of 2.5 pixels per update for all 28 remaining updates and
the position still falls 10 pixels short. A flat projection that grants
two raw speed units of leftward acceleration each update to raw −40
places the same pose 18.25 pixels short. These projections describe the
tested return pose and the stated unobstructed movement assumptions.

The four native batches cover 1,057 distinct changed histories and
300,045 frame updates with their controls. Three original-start FCEUX
2.8.0 replays match all 143 compared 2 KiB RAM snapshots. Both return
movies were replayed through 4010, including their actual attempted Down.
The [evidence](evidence.json) records the checkpoints, trial counts,
movement projections, and movie, emulator and trace hashes. Reproduce
each replay using `experiments/E105-eight-four-nearer-fish/verify.py` with
the movies and frame windows below, a fresh `--out` directory, and
`QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy`.

| Movie under `candidates/` | `--start` | `--end` |
| --- | ---: | ---: |
| `activation-leader.fm2` | 3655 | 3730 |
| `best-grounded-projection.fm2` | 3700 | 4010 |
| `closest-return-at-deadline.fm2` | 3700 | 4010 |
