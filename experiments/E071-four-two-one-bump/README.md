# E071 — Carry the first 4-2 offset under the second coin block

## Hypothesis and objective

R000 starts playable 4-2 at 6584 and playable 8-1 at 7933. The original-start
E017 route enters the correct underground source pipe at 7163, starts the
warp area at 7238 and enters its left pipe at 7714. The earlier same-path
8-1 loading gate conditionally needs the last pipe by 7710 or the source
pipe by 7159 with the retained warp-area traversal. A correct earlier
8-1 still needs a full-run replay at the calibrated displayed axe endpoint.

[Miniland's Lightning 4-2 guide](https://www.speedrun.com/smb1/guides/elaz6)
documents retaining the first bump's extra distance from the camera and
combining a later bump with a walljump on the source pipe. The archived
Maru no-L+R controller movie supplies a measured first-bump state and a
slower second bump. In E063's original-start FCEUX trace it has
X818.4375 near frame 6939 and roughly 123px of separation. After its
second bump it reaches X866.4375 on 6970 with speed 26 and separation
132.4375, then enters the correct source pipe at 7169. The guide and
this movie are distinct sources. The movie is a documented starting
point for the first bump.

Is there enough time to move the second offset gain down to the source
pipe? Keep the first bump from the donor and stay on the floor below the
second coin blocks at X864–911, Y144. Running below can preserve speed
instead of slowing for the second bump. A fresh jump from the lip then
crosses the gap starting at X912. The next continuous floor starts at
X1008, so the right foot can first sample it with integer Mario X996.
Relevant source includes `L_UndergroundArea2`, `CheckForJumping`,
`PlayerBGCollision`, `LandPlyr`, `ImpedePlayerMove`, `ScrollHandler`
and `ParseRow0e`. The restored state's actual speed and camera offset
matter, since a straightforward full-speed source-pipe approach can
overwrite the needed destination before pipe entry.

## Fixed initial bounds

The parent is R000, with its full movie prefix through 6584. Transfer
only controller 1 from the already recorded E063 neutral-port version
of Maru's donor on frames 6585–6938. This gives every changed route the
same initial bump attempt. The first control copies the entire donor P1
suffix through 7045 to check whether the donor movements transfer.
The second control does no later jump. For the 96 direct histories use
Right+B from 6939 through 7045, with a fresh A on each frame 6968–6979
and a hold of 10, 13, 16, 19, 22, 25, 28 or 32 updates. Every protocol
leaves R000's header, command bytes, controller 2 and other P1 rows
unchanged. The timing state derives from the original start.

This is 98 changed histories and an automatic R000 baseline, with one
restoration control, 52,684 total native advances and up to 2,475 context
snapshots. The initial phase ends on 7045. Observe restored first-bump
position, cap at the lower block, accepted lip jump, live far floor,
forward speed and separation. A different competitive far-side route
would justify a separately defined and frozen later continuation. No
pipe or record outcome is assigned to the pilot.

```sh
python3 experiments/E071-four-two-one-bump/pilot.py
python3 experiments/E071-four-two-one-bump/pilot.py --check
python3 scripts/try_inputs_v3.py --config local/experiments/E071/generated/under-block.json --check
python3 scripts/try_inputs_v3.py --config local/experiments/E071/generated/under-block.json \
  --out local/experiments/E071/under-block-001
```

Source and starting comparison pins are in `definition.json`.
Keep large gameplay outputs under ignored `local/experiments/E071/`.
