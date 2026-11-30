# E599 · Carry left facing into the early 4-2 source-pipe rehop

R000 is the timing reference. E593's 7145 body foot retains
cache 40 after the side stop. Its fresh Left+A on 7146 avoids
a second west correction, then Right+B reaches shallow footing
on 7162 at X1339.25. Mario faces right throughout. The verified
`X_Physics` branch doubles the friction adder when facing and
moving directions differ. Preparing left or both-directions
facing on the last dry shore step may keep the early body foot
and build east speed faster after the rehop reverses direction.
The first blocked input, jump height, and early scroll hold
remain physical constraints.

## Bounds

1. Authenticate the E512 A29/A18 native route and E593's
   original-start comparison, plus the verified movement and
   collision branches. From the capped gap-123 shore, try
   Left or Left+Right, with and without B, once on 7052–7054
   before the unchanged jumps on 7055 and 7094. Keep the
   remaining approach inputs. Use at most 12 changed movies
   and 9,000 native advances through 7145. A facing must survive
   both jumps, clear local actors, and reach the comparable
   pre-source descent with at least raw 38 to continue.
2. From at most three distinct leading pre-source shapes,
   reuse E593's ordered clear-air braking comparison on
   7139–7145 for all directions and B effects. Allow 150,000
   modeled moves and 10,000 retained states per layer per root.
   Require an actual available 7145 Y144 body foot, working
   cache and camera. Retain up to two strong force/position
   phases per facing for native playback.
3. From each retained body recipe use fresh A on 7146 for one
   update with Left or Left+Right, with and without B. Compare
   Right+B and Left+B on 7147, then Right+B through 7176.
   Allow at most 32 changed replay movies and 12,000 native
   advances. Record X, cache and camera at 7160, first safe
   shallow support, and first actual mouth column. Pin one
   verified meaningful local gain and, if a correctly timed
   mouth qualifies, the 47/0 descent and later splits. A
   source win needs 7160, World 8 by 7710, playable 8-1 by 7912
   and the original-start calibrated displayed axe.

Preserve both ports, all commands and simultaneous directions.
Keep bulk outputs in ignored `local/experiments/E599/`.

### Advance the first eastward step without spending pace

On the measured left-facing route, dropping Right at capped
speed avoids a 456-unit friction add. Each such coast moves
the force by 56 modulo 256 at unchanged X. Use 0–31 coasts
from 7056 to prepare every reachable phase at 7138. Verify
all 32 from the actual 7055 launch in at most 10,500 native
advances. Compare up to 150,000 clear-air moves for actual
7145 body phases and favor the larger force at equal X.
Try the leading six physical phases with the winning Left+A
and Right+B return using at most 8,500 more native advances.
Compare the last held camera gap, the deadline X, and the
first shallow foot. Pin a positive carry from original start.

## Results

The 12 preparation tapes take 8,367 native advances. Left
on 7054 retains left facing through both jumps and keeps
X1316.5625 at raw 40 and gap 123 on 7138. The preparation
with B matches the same movement state. The other tested
rows carry right facing, lose pace or lose the relevant
vertical phase. The matched ordered comparison takes
2,457 movement checks and identifies 50 modeled Y144 body
phases. Two leading body recipes are then verified in
the 16 native rehops, which take 9,301 advances.

On the [first left-facing replay](candidates/left-facing-body-rehop.fm2),
the body still lands on **7145 at X1332.4375** with raw zero,
cache 40, force 108 and camera X1210. Left+A on 7146 starts
raw −2. Right+B then turns east and builds raw 18 by 7160.
The first Y128 footing remains **7162** and reaches
**X1342** at raw 22, **44/16 pixel farther east** than E593.
Original-start FCEUX matches all 39 native samples.

All 32 cap coasts keep the same X, camera and vertical
state through 7138 in 10,115 native advances. They cover
all 32 predicted force bytes. The ordered search takes
76,266 movement checks. Four leading body recipes replay
in 7,781 additional native advances. The best uses 29
coasts on 7056–7084, then the checked 7139–7145 brake.
It lands at the same X1332.4375 with force **252** and
begins the same Left+A at raw **−1**. The [force-retuned
original-start replay](candidates/left-facing-force-rehop.fm2)
matches all 39 native samples.

| Checkpoint | E593 | Left facing | Force-retuned left facing |
| --- | ---: | ---: | ---: |
| X on 7160 at Y122, camera X1210 | 1337.6875 | 1339.375 | **1339.9375** |
| X on the 7162 Y128 foot | 1339.25 | 1342 | **1342.625** |

The force tune adds another 9/16 on the deadline and
10/16 on the shallow foot. The total gains over E593 are
**36/16** and **54/16** respectively. The camera timer is
at 1 on 7160 and releases on 7161. The best X at that last
held update is 33/16 pixel short of reaching gap 132 at
camera X1210. The shallow foot retains 47/0, camera X1213
and gap 129. None of the tested routes has a safe mouth
through 7176. No earlier warp or frame rule is verified.

[Facing evidence](evidence.json) · [Force evidence](force-evidence.json) ·
[First replay results](results.csv)

```sh
set -o pipefail
experiment=experiments/E599-four-two-left-facing-source-rehop
python3 -B "$experiment/facing.py" --play | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/facing.py" --csv | diff -u "$experiment/results.csv" -
python3 -B "$experiment/forces.py" --play | diff -u "$experiment/force-evidence.json" -
```
