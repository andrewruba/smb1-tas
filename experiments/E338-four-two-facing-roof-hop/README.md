# E338 · Prepare facing before the 4-2 warp-roof hop

E122 enters the World 8 pipe on 7711 and starts 8-1 on 7933. The
target is a correct World 8 latch by 7710, playable 8-1 by 7912,
and an earlier calibrated axe than R000's 17,868. Use E122's
pinned `world-eight-7711.fm2` through 7596 with small Mario at
X882.0625/Y32, raw and cached speed 40, force 72, camera X770,
and warp control 6. Retain both controller ports and all commands.

`X_Physics` doubles the friction adder when facing and moving
direction differ. `OnGroundStateSub` can set facing to 2 with
Left or 3 with Left+Right before a fresh A edge takes Mario
airborne. Facing 2 can brake soon after takeoff. Facing 3 also
doubles westward acceleration once motion reverses, but its
preparation can reduce eastward speed to 24 and select a lower
jump. E315 steered the falling corner from fixed right or neutral
glides, and E330 tried Left preparation with later short hops.
Compare the two facing preparations around the fresh launch and
time the brake from the actual ground state into the turn.

## Bounded comparison

Use E313's loaded E025 terrain and verified signed-Y movement
model. Match all 70 unchanged E122 motion updates through 7666.
For the ground preparation on the update before launch, use
Left+B or Left+Right+B. Run Right+B up to that update. With
Left+B preparation, compare launches on 7598–7606 with A holds
of 1–10 and on 7607–7617 with holds 4–10. With simultaneous
direction preparation, compare launches on 7615–7628 with A
holds 1–8. Cross each with Right+B or B-only from launch to a
sustained Left+B turn beginning on any update between launch
and the earlier of launch+26 or 7633. Observe the actual jump
profile, lip clearance, roof reland, right-pipe support, and an
airborne fall past pipe height. Use the E131 relaxed return at
two raw speed units per update and cap 40 through 7710. Give
each first support or bypass until 7668 to materialize.

For each launch, hold and preparation, keep up to two base
histories, the shortest relaxed return and the nearest falling
lip approach in Y32–44. For each, vary all horizontal masks on
three updates centered on the first modeled downward Y37
crossing, preserve A, and keep B held. Reuse the prefix to that
window. Limit the two stages together to 42,000 distinct histories
and three million modeled advances. If a budget is reached, record
which family was interrupted. Select at most eight distinct native
witnesses with direct and restored controls through 7668 and
at most 9,000 emulated advances. Use original-start pinned FCEUX
on the strongest distinct changed support. An optimistic return
of X812.9375 or farther west earns an actual World 8 Down latch
and 8-1 timing comparison. A qualified split earns full original-start
verification. Store exhaustive evidence under `local/experiments/E338/`.

## Result

The model matches all 70 pinned parent updates. It compares
10,681 base histories and 25,757 corner variants across 409
retained prefixes, for 1,505,828 movement advances. The stock
approach is already airborne at the proposed preparation for
a jump on 7628, so none of the eight A holds at that launch date
would produce the specified grounded preparation. The harness
matches the model on all 504 movement updates in seven changed
replays and completes the direct and restored controls.

| Grounded preparation | Best right-pipe support | X on 7710 with relaxed return | Distance to mouth |
| --- | --- | ---: | ---: |
| Left+B | 7656, X956.875, raw −24 | 825.375 | 12.4375 pixels |
| Left+Right+B | 7662, X939.5625, raw −24 | 823.0625 | 10.125 pixels |

The [best changed support](candidates/best-support.fm2) uses
Left+Right+B on 7615, a single Right+B+A update on 7616, and
Left+B from 7629. The preparation retains facing 3 into the
jump and uses the lower jump gravity. The changed support
comes three updates later than the stock E122 support and
1.8125 pixels farther east. The same relaxed comparison favors
E122 by 9.3125 pixels. Pinned FCEUX
from power-on matches all 73 native full-RAM samples. Neither
preparation qualifies to attempt the earlier latch or split.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E338-four-two-facing-roof-hop/hop.py screen
python3 -B experiments/E338-four-two-facing-roof-hop/hop.py native
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E338-four-two-facing-roof-hop/candidates/best-support.fm2 \
  --out local/experiments/E338/fceux-best-support-001 --start 7596 --end 7668
python3 -B experiments/E338-four-two-facing-roof-hop/hop.py report \
  | diff -u experiments/E338-four-two-facing-roof-hop/evidence.json -
```
