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

## Results

Gameplay pending.
