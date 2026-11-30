# E424 · Check early source-pipe braking from the first 4-2 shelf

E311 takes the intended 47/0 pipe on 7161, enters the World 8
pipe on 7711 and starts playable 8-1 on 7933. E332 starts its
ordinary brake comparison at full speed on 7142. It grants every
running force residue and both facings and falls 5/8 pixel short.
A brake starting earlier could bring a different speed, running
timer or facing into that window. Check whether the whole ordinary
route from the first shelf has enough pace to prepare that brake.

## Starting states and bounds

Use the original-start E311 X563.5/132 first-shelf sample on 6843,
E286's X563/133 wide route, E333's X563.625/131 route and E339's
X564.375/129 pace witness. Authenticate the measured movement,
size and camera from their pinned NES gameplay traces. E311's
capped carry to the source and the E260 early and ordinary Down
samples identify the feet and camera conditions. The screen grants
ordinary grounded and airborne motion, normal support, effective
Down and any force phase. Side or deep-foot speed changes, platform
carry and other position writers are outside this comparison.

1. Use the verified PRG0 `PlayerMovementSubs`, `X_Physics`, skid,
   `ImposeFriction`, `MoveObjectHorizontally`, `ScrollHandler` and
   `DoFootCheck` paths. Build a separate signed raw-speed relation
   with any change of up to two units, the same-sign walking clamps,
   and the near-idle ground skid. Retain velocity zero and coasts.
   The skid uses cached absolute speed. Verify that without a speed
   reset or an actor, a stale cache below 11 cannot accompany raw
   speed of magnitude at least 11. Include or separately report any
   exception to that relation. Check the independent relation with
   the E210 exact horizontal transition function across all speeds,
   all aligned force phases, both cardinal directions plus the
   both-direction facing, and the checked grounded and airborne
   input classes. Use a bounded subset of timers if the source
   checks verify why their extra values add no speed edges. Allow
   at most four million exact option checks.
2. Find the largest possible pre-latch and nonpositive-scroll X on
   7158–7160 with every movement choice from 6843. Use a forward
   speed-only calculation and an independent terminal calculation
   of the least loss from continuous capped progress. Give all
   four shelf positions full initial raw 40 for the main bound.
   Also allow any compatible initial speed with the same X to
   check whether this setup could evade the cap loss. Allow 3
   million scalar moves. Before 7158 prove exclusion by remaining
   distance alone. For a positive raw speed below 16 on Down with
   zero saved integer movement, the entrance column cannot exceed
   its pre-update column. Charge the actual last signed speed if
   negative. Record the best velocity witness and position in
   sixteenths and compare the result with E332's tighter model.
3. Verify that ordinary forward scroll cannot raise integer camera
   separation above 112 or the retained separation, whichever is
   larger. Propagate it for the distinct shelf witnesses. The
   normal mouth needs integer X at least 1348 with camera X1216
   or earlier. Check the stock coordinate and whether a positive
   saved scroll could survive the ensuing 48 descent updates at
   each allowed separation without a new side hold. Report both
   joint and individual bounds. If a remaining exception changes
   the scalar result, preserve its exact X, tempo and motion for
   a tighter exact check within the same limits.
4. A real controller approach to a newly admitted joint position
   earns up to four original-start replays with the pinned FCEUX
   NTSC toolchain and at most 29,000 advances through 7245. Keep
   controller 2, FM2 commands and both opposite-direction pairs.
   Require a real earlier intended source load before continuing
   to World 8, playable 8-1 and the calibrated original-start
   displayed axe. Keep bulk results under `local/experiments/E424/`.

This comparison covers ordinary movement and no new camera hold
after the first shelf. It keeps the timing target on the existing
source route. Changed on-route contacts and different room entries
remain separate.

## Results

The two movement calculations agree through 7160. From 6843 the
independent speed relation grants the same maximum even when the
initial velocity is free. It must give up at least 96 sixteenths
of a pixel before the entrance-column check. Its fastest granted
tail moves at raw 24, 23, 21, 19 and 17 before a raw-15 Down
update. The final positive subpixel step cannot enter a new
integer column without adding saved scroll. The earlier-time
distance bound excludes every zero-scroll latch before 7158.

The relation and cache checks agree with 1,935,360 E210 exact
input effects. The forward and backward arithmetic uses 794,660
movement checks. The exact suffix on 7154 needs only raw speeds
38–40 at their separate forward X bounds. The first suffix pass
granted all 256 fractional-force bytes and reached the remainder
of its four-million-check allowance. The completed pass uses all
64 four-aligned force values. All four observed roots have that
alignment and the original dry adders preserve it. It grants all
three nonzero facings, both running flags, timers 0–10 and the
independent ground/air inputs. It completes 586,368 exact checks
and needs at least 98 sixteenths of a pixel of lost pace, matching
E332's tighter cutoff. This puts the joint ordinary setup gate at
**X564.125 on 6843 with at least 132 integer camera pixels**.

| Pinned 6843 route | Shelf X | Maximum retained separation | Upper entrance X on 7160 |
| --- | ---: | ---: | ---: |
| E311 transfer | 563.5 | 132 | 1347.375 |
| E286 wide | 563.0 | 133 | 1346.875 |
| E333 closer camera | 563.625 | 131 | 1347.5 |
| E339 best pace | 564.375 | 129 | 1348.25 |

The E339 pace exceeds the X gate in the model. Its separation
falls three pixels short. E311 has the strongest bound among
observed routes with enough separation and misses the pipe mouth
by 5/8 pixel. The scroll recurrence covers 1,911 relative-X and
integer-movement pairs. A saved positive pixel would keep scrolling
while the player's relative X exceeds the source threshold. For
48 descent updates at one pixel per update, E260's camera ceiling
requires entry camera X1168 or earlier, at least 180 pixels of
separation at the mouth. These shelf approaches retain at most
133. The E260 early and ordinary traces reproduce the resulting
moving and stationary descent paths through all 48 updates.

No approach qualifies among these four first-shelf states with
ordinary motion and no new camera hold. A new contact after the
shelf remains outside the comparison. No controller replay or
timing gain qualified. The verified World 8 pipe remains on 7711.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E424-four-two-brake-from-full-shelf/envelope.py \
  | diff -u experiments/E424-four-two-brake-from-full-shelf/evidence.json -
```
