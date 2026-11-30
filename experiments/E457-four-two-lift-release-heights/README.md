# E457 · Tune the 4-2 bridge release height before the lift

R000 is the full-run reference. E441's fast shore reaches
X917.75 on 6982 and survives to X1072.75 on 7044 at raw 40 with
camera gap 131. E452 gains 21/16 pixels through the bridge, but
its fastest 6966 launch passes below the lift. Even the highest
observed release on that horizontal line has player-box top 190
against lift-box bottom 180 on 6986. Longer holds can bump the
X896/Y144 ceiling on 6973. The 6969 launch is 5/16 pixel ahead
and nearer the lift's top band. The tested A4 version makes a
side stop and A6 passes below. E452 leaves A5 and the other
intervening or extended holds untested. E453 holds the 6970 A6
jump fixed and varies its preceding ground inputs.

Test whether precise A release and a short position trim change
the first lift overlap enough to preserve additional sixteenths.
Use `JumpSwimSub`, `PlayerBGCollision`, `LargePlatformCollision`
and `ProcLPlatCollisions` in the verified PRG0. A shallow
downward overlap is required for support. A deeper overlap at the
west edge can stop Mario and start a 16-update camera hold. A
closely timed horizontal trim could move the first overlap onto
another height sample, or into a different tile column before
the ceiling. Classify top support, side stop and no overlap from
actual game observations. E420's lift box uses the previous
update's top and descends by 240/256 pixel per active update.
This comparison starts after the lift has already appeared.

## Starting point and bounds

Start from the pinned E130 thin strip on 6963 at
X876.75/Y176/raw24, force 140, camera X745 and side timer 1.
Authenticate the E441 successful shore and the E452 faster
bridge as comparison traces. Preserve both controllers outside
specified player 1 changes, including opposing directions and
all FM2 commands. Score the actual native trace through 7056.

1. Try fresh A on 6966–6969 for 5, 7, 9, 11, 13, 16, 20, 24
   or 32 updates and on 6970–6973 for 3, 5, 7, 9, 10, 11, 13,
   15, 22, 24, 28 or 32 updates. Use Left+B the frame before the
   jump and Right+B otherwise. Include the E441 A6 and E452 A1
   controls on their original jump dates, and E452 A4 and A6 on
   6969. Allow at most 88 movies and 16,000 native advances
   including the parent.
2. Select up to two different launch profiles on a measured
   improving bridge with a tight lift box at X927–934. Prefer one
   shallow overlap and one side or below-lift sample if available.
   On each, replace Right with either Left for one or two updates
   or no direction for one update on 6973–6977, preserving A and
   B. Test up to 30 movies and 10,500 additional advances. Score
   earliest top support, first live Y176/Y192 far-shore support,
   the exact X gain at 7044 and continued movement at 7056. Require
   live raw 40 and gap 131 for a banked X improvement over E441,
   or gap 132 at the earlier source's pace projection.
3. Pin an actual improvement from the original start in FCEUX.
   A measured earlier-source pace at gap 132 earns source,
   World 8 and calibrated timing continuation. Keep unselected
   movies and trial output under ignored `local/experiments/E457/`.

## Earlier lift-state carry follow-up

The A5 release from 6970 advances the top support to 6986 at
the same X as E441. On 7044 both are X1072.75/Y176/raw40 and
camera gap 131, but the earlier support retains horizontal
force 232 instead of 204 and a Y fraction of 208 instead of 120.
`PositionPlayerOnVPlat` clears vertical speed and move force
while keeping the Y fraction. The earlier grounded update also
changes facing and the subsequent X force update. Test the
measured state through the existing source brake inputs.

From 6968, release A on 6975 in the three retained movies from
E441, E447 and E450. Change just that player 1 bit. Use pinned
E441 RAM through 7004 and each respective source checkpoint as
the controls. Compare ordinary stock NES playback to 7056 for
E441 and 7163 for the two source attempts. Record the 7044
phase, 7148–7163 position and camera, the farthest live
camera-safe pipe-top X and the actual latch and destination.
Allow at most three changed movies and 24,000 native updates.
Pin the earlier contact and retained shore state from power-on.
If the E450 composition retains a higher latch X, independently
pin that one exact-row source diagnostic through 7163 to check
the accompanying whole-pixel camera movement.
An actual correct earlier source latch would qualify for its own
original-start route and timing check. Keep phase results separate
from the release and trim comparison.

## Results

The initial batch completes 84 new A holds and four comparison
movies in 15,333 NES updates. Both original-start comparison
paths reproduce every overlapping RAM byte. The later 30 small
trims around the closest advancing 6969 releases use 9,939 updates.
The stretched 6966 line still ties E452 at X919.0625 on 6982
and passes below the lift. None of the 6966–6969 launches or the
small trims recovers live far-shore support. The 44 capped shore
outcomes all come from launches on 6970–6973. Their best 7044 X
ties E441 at **X1072.75**, with gap **131**.

The earliest useful lift change is a release on **6975**, making
the 6970 jump A5 in place of A6. The 6986 player box reaches four
pixels into the top band instead of missing above it by one pixel.
Mario takes support on **6986 at X927.75/Y136/raw40**, one frame
before E441. The first live far-shore support still occurs on
7019 at X1010.25. The changed X-force byte and Y fraction persist
on 7044 at the same position. FCEUX from power-on reproduces all
89 native samples of the one-row movie. [Earlier lift FM2](candidates/one-row-earlier-lift.fm2)

The same one-row release in the two plant-free source movies
leaves the horizontal force byte as the only changed RAM byte on
7044. The source comparison uses 22,338 NES updates across the
three exact-edited movies. Both brake schedules carry the force
change into a **1/16-pixel greater X at the frame-7158 latch**.
The extra fractional step crosses a whole-pixel boundary and
leaves positive saved scroll on both source tapes.

| Source recipe | Control latch X / camera / saved scroll | One-row release latch X / camera / saved scroll |
| --- | --- | --- |
| E447 vine and source | 1348.9375 / 1217 / 0 | 1349 / 1218 / +1 |
| E450 safe-sixteenth diagnostic | 1349.9375 / 1218 / 0 | 1350 / 1219 / +1 |

Both changed movies carry 66/8 through 7163. The E450 edit ties
its control at the last safe X1347.9375/camera X1216 on 7156.
Its camera reaches X1224 on 7163 as saved scroll continues in
the descent. Original-start pinned FCEUX matches all 196 native
samples of that source diagnostic. The gain is horizontal position
at the wrong-room latch. A correct earlier latch and World 8
timing remain open.

```sh
set -o pipefail
experiment=experiments/E457-four-two-lift-release-heights
python3 -B "$experiment/height.py" | diff -u "$experiment/evidence-release.json" -
python3 -B "$experiment/phase.py" | diff -u "$experiment/evidence-phase.json" -
```

[Lift release evidence](evidence-release.json) ·
[Source carry evidence](evidence-phase.json) · [Result rows](results.csv)
