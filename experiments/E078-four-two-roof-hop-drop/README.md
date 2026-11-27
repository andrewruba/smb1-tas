# E078 · Carry downward speed over the 4-2 warp-room roof edge

## Hypothesis and objective

R000 is the parent record. The working movie is E017's
[coast-nine-frame-retimed](../E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2).
After World 8 pipe activation it runs off the roof with zero vertical speed.
It starts falling on 7634 and passes from X958/Y52 with raw X speed −5 on
7643 to X957.5625/Y56 on 7644. Its World 8 pipe entry is 7714 and playable
8-1 is 7933. Entry by 7710 is the conditional gate for 8-1 at 7912.
Measure the full control-ready event to establish any frame-rule gain.

The [mapped roof](../E025-next-route-tests/roof/README.md) ends at X959.
For small Mario the left foot samples X+3/Y+32 and the left side samples
X+2/Y+24. A grounded drop begins once the foot loses support. During the
drop, Y40–55 with integer X≤957 can sample the solid roof at the side.
In the pinned disassembly, `PlayerPhysicsSub` initializes a jump's gravity
and fractions, `JumpSwimSub` switches the gravity on release, and
`LandPlyr` clears vertical speed when support is present. A short hop could
cross the lip while already descending, before the foot can land on the
roof again. The test couples hop height with horizontal braking and facing
so that any lead can be carried toward the pipes. The tested E018 and E025
right-edge inputs began with a grounded run or LR brake; their results
give the prior no-hop comparison.

Source anchors in the pinned `prg.asm` are `LRAir` 4783, jump initialization
4910–4973, horizontal physics 4991–5135, gravity 6664–6706, the foot and
side handlers 11180–11271, and the sample adders 12295–12346.

## Starting state and fixed bounds

Replay the E017 movie from its original start in the pinned native nesl core
and Japan/USA PRG0 ROM described in [setup](../../docs/SETUP.md). The parent
SHA-256 is checked in the generator. Branch after 7598, with World 8 warp
control 6, X882.0625/Y32, grounded, camera 770, raw X speed 40 and area 47/0.
The V2 harness checks the restored parent from that branch. Every trial
only replaces controller 1 masks. The simultaneous LR mask is preserved.

[The generator](roof_hop.py) defines 2,268 input histories in three batches
of 756, each with an automatic parent control. Takeoff is 7604–7617, with A held one to three
updates. Use Right+B up to takeoff, with one of three final grounded inputs
on the preceding frame (Right+B, Left+B or LR). Start the hop with A and no
steering. Start Left+B one to 18 updates after takeoff, preserving A for any
remaining hold. Continue Left+B through the fixed horizon, 7668. The
conservative update budget is 181,974 including the prefixes and restorations.

Observe descending edge passage, the first Y56–63 sample below the roof's
side probes, right-pipe support, and any lower support. Screen ordinary
returns using the optimistic bound `X - 2.5 * (7710 - frame) <= 812.9375`.
Use the actual direction, speed, and subsequent contact to select states for
a separately bounded return. Candidate comparison uses the same warp-room
control and area. No 8-1 split is scored within the initial horizon.

```sh
python3 experiments/E078-four-two-roof-hop-drop/roof_hop.py
for prep in run left both; do
  python3 scripts/try_inputs_v2.py --config "local/experiments/E078/generated/roof-hop-$prep.json" \
    --movie experiments/E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2 \
    --out "local/experiments/E078/hop-$prep-001" --timeout 240
done
```

Full input exports, observations, and traces stay under `local/experiments/E078/`.

## Measured result

All 2,268 distinct changed histories completed, along with three restored
controls and 181,974 native updates. The changed histories produced 985
samples at Y56–63 and 443 right-pipe or lower supports. None of the supports
or the 1,123 terminal poses at Y≥56 passed the necessary return bound.

| Diagnostic | Frame | X / Y | Raw X speed |
| --- | ---: | --- | ---: |
| Parent first below the side probes | 7644 | 957.5625 / 56 | −7 |
| Earliest Y56–63 in the hop grids | 7635 | 966.6875 / 57 | +21 |
| Earliest leftward Y56–63 sample within X959 | 7642 | 958.4375 / 57 | −1 |
| Parent right-pipe landing | 7662 | 935.5625 / 128 | −24 |
| Changed landing closest to the return bound | 7658 | 952.1875 / 128 | −14 |

The 7635 path was moving right and missed the right pipe. The 7642 path
lands on it at frame 7660, X948.4375. The best changed landing can reach
X822.1875 by 7710 with instantaneous 2.5-pixel leftward speed. The mouth
requires X812.9375 or farther left. Its 9.25-pixel shortfall exceeds the
parent landing's 2.625-pixel shortfall. The tested hops improve vertical
timing and lose it to the outward travel and return acceleration. No
support qualified for a pipe continuation, and no new transition or full-run
finish was measured.

Pinned FCEUX 2.8.0 independently replayed the original-start parent and
three changed exports through 7668. All 704 native comparison values agree
across their 16 snapshots. The two retained [candidate movies](candidates)
are diagnostic histories whose inherited later inputs were outside the
verification window. The first replay launch hit a Cocoa video error. The
successful replays used the offscreen Qt and dummy SDL video backends with
the pinned NTSC and original-PPU settings.

[Native evidence](hop-evidence.json) and [FCEUX evidence](fceux-evidence.json)
pin the traces, candidates, and reproduction settings. Rerun the catalog
against the local native output with:

```sh
python3 experiments/E078-four-two-roof-hop-drop/catalog_hop.py
```
