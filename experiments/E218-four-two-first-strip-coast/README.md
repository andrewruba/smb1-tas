# E218 · Vary running force before the first 4-2 brick strip

R000 finishes in 17,868 displayed frames. E122 enters the correct
47/0 source pipe on 7161 and the World 8 pipe on 7711. A bridge
through the stacked X800 bricks needs X911.625 and 132 integer
camera pixels on 6982 to justify carrying the route to the source
pipe. A correct earlier latch can test the estimated World 8 pipe
cutoff on 7710. The next playable section and calibrated axe finish
determine any time saving.

## Starting states and hypothesis

Use both original-start movies through 6704. The
[E130 running transfer](../E130-four-two-shelf-descent/candidates/later-upper-transfer.fm2)
holds the camera through 6938 at X813.25/camera X682 and runs
to X915.6875 at raw speed 40 on 6982 with 131 integer camera pixels.
The [E147 closest hold](../E147-four-two-held-camera-recovery/candidates/last-hold.fm2)
holds at X812.625/camera X681 on 6938 with raw speed 24. That
last held X misses 132 by 3/8 pixel.

E179's running approach with camera X680 misses the follow-on
eastward side correction by 3/16 pixel. E183's longer walking
crest preserves 132 pixels at X891.0625 on 6982. E187 changes the
running restart during and after the upper side response. The
earlier force setup in this experiment can change the braking and
last held position before those recovery windows. E215 used the
same capped-coasting mechanic before the later X864 strip.

Both movies share the pinned
[E128 upper shelf](../E128-four-two-clip-steering/candidates/upper-shelf-run.fm2)
through 6845 and the pinned
[E130 early shelf landing](../E130-four-two-shelf-descent/candidates/early-shelf-ground.fm2)
through 6885. The original-start observations give 29 capped
airborne Right updates on 6705–6733 and 35 on 6851–6885. In
these windows the player faces and moves right and the collision
mask permits both directions. Right adds 228 to the horizontal
force remainder modulo 256. Releasing Right while airborne at cap
skips that addition while the raw speed remains 40. Frame 6885
has force 56 at X720.5625/Y112. A sustained phase difference would
give all 64 multiples of four at that frame. Native observations
will check the actual retained motion and force through both windows.

## Bounded controller comparison

For n=0 through 63, clear Right on the last n updates in the ordered
union of both cap windows. Preserve A and B, the input commands and
the second controller. Retain the E130 transfer's approach and
bridge. In the E147 coast family, use Right+B from 6940 through
6982 with one A press on 6944. That replaces the saved A presses
on 6949 and 6981. Its unconverted original movie is an independent
control and preserves the pinned 6938 hold for comparison.

There are 64 running transfer histories, 64 E147 bridge histories,
one unconverted E147 control, and two restoration checks. The
combined ceiling is 49,826 native emulator advances. Stop at 6982.
Track the first upper contact, the last held sample, the 6938 camera
hold with timer 1, and the live approach on 6982. The camera hold
requires 132 integer pixels. A bridge needs X911.625 and the same
132-pixel separation on 6982. Original-start pinned FCEUX verifies
any bridge pass before a separately defined pipe continuation.

Preflight checks the archived movie and trace hashes, the capped
updates, the original 6938 holds, and both generated configurations
without running game inputs. Full traces and unselected histories
remain under ignored `local/experiments/E218/`.

```sh
for route in transfer hold; do
  python3 experiments/E218-four-two-first-strip-coast/phase.py check "$route"
  python3 experiments/E218-four-two-first-strip-coast/phase.py play "$route"
  python3 experiments/E218-four-two-first-strip-coast/phase.py inspect "$route"
done
```
