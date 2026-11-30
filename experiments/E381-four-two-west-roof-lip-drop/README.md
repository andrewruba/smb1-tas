# E381 · Bound a west-lip return below the 4-2 warp roof

The verified World 8 pipe latch is 7711, with playable 8-1 on 7933.
A comparable 7710 entry can catch playable 8-1 on 7912. Verify any
reach into the live chamber and the actual warp activation, destination,
playable split and calibrated original-start displayed axe.

E376's repeated same-height jumps stay west of the X766 inner side
from the measured Y48 foothold at X759.375. E377 starts from lower
stairs. A first hop off the west lip of the Y32 roof could reverse
above the wall and enter the deep-foot band from the other height.
A slow westward walk-off can also enter this band with a different
vertical phase. The needed state is a live X766 inner side sample at
Y48 or deeper without a prior ordinary transit around the east edge.

## Bounded comparison

1. Verify the earliest E310 pinned Y32 roof support, the E252 Y48
   foothold and E025's loaded stair and wall tiles. Use the original
   small-Mario X+3/X+12 feet, X+2/X+13 side probes, and the verified
   `DoFootCheck`, `DoPlayerSideCheck` and `ImpedePlayerMove` order.
   Grant a launch or departure at the west lip for the arithmetic.
2. Compare all 99 dry fresh-hop schedules, including the final
   three distinct walking holds, from Y32. A westward hop must
   cross the west lip in air and reverse before reaching the target.
   It then has the lesser raw air cap 24 until a new support. Compare
   a separate grounded westward departure through all 256 vertical
   fractions for each retained dry fall force 96, 112 and 144.
   Grant zero westward departure speed for that arm and the earliest
   possible east acceleration. Give the vertical comparison at most
   25,000 updates, at most 64 per profile, through the Y48 band.
3. Grant an eastward crossing from X755.9375 at the first eligible
   deep-foot sample after the Y32–36 support band. The first deep
   foot leaves the eastward movement direction and removes one
   westward pixel from the crossing. Permit every later inward
   crawl sample within the verified low-nibble window. The first
   eastward correction after the reset requires at least raw −1
   to set westward movement, so it loses at least 1/16 pixel first.
   Use the actual snap and sides when bounding the first Y48 support
   and its inner gate. If the Y48 support is missed on its west,
   bound the remaining descent before its first deeper ordinary
   support using the next stair rows. End a branch at a normal Y32
   reland, a solid head hit, any other prior support, or Y207.
   Allow 25,000 additional terrain and approach calculations. The
   scope excludes distinct head rebounds, renewed lower-stair jumps,
   and returning after a prior transit around the east roof edge.
4. A granted Y48 foothold beyond X759.375 earns an E376 monotone
   continuation from that X, with its existing dry input relaxation
   and at most two closure passes of 6,400 profile updates each.
   This mathematical step must reach the **X766** inner probe, or
   the direct descent must reach it, before there is any changed
   controller test. Report an unfinished nonstationary bound as
   incomplete. A foothold alone is a diagnostic.
5. Only if the geometric gate passes, use up to 256 distinct offline
   controller schedules and 40,000 native advances from the E310
   original-start prefix. Preserve both controller ports and movie
   commands, including simultaneous directions. Verify a live
   chamber entry and warp activation in pinned FCEUX, then actual
   World 8 entry by 7710, comparable 8-1 and full displayed axe for
   any useful candidate. Keep bulk evidence under
   `local/experiments/E381/`.

## Result

The original-start controls verify E310's Y32 support at X757.0625
and E252's Y48 foothold at X759.375. The loaded stair rows verify
X756 as the first west roof foot threshold and X766 as the inner
side-probe threshold. In the absence of a prior landing, an airborne
turn back east from the west lip cannot regain the running cap.

| Return family | Profiles checked | Most deep-foot samples | Farthest granted Y48 foothold |
| --- | ---: | ---: | ---: |
| West hop, then turn east | 99 | 3 | X758.375 |
| Ground west departure, then turn east | 768 | 4 | X758.625 |

The ground departure gets an additional invalid-foot sample at
force 96. It still has less eastward speed at the first contact
because it starts falling with westward or zero raw speed. In both
families the first foot contact resets speed and leaves the movement
direction east. The first later inward correction must set it west
with at least raw −1. Even with the favorable crawl allowance, the
largest direct X is X758.75.

A branch missing Y48 support on the west must be at X739.9375 or
less on the first Y48 sample. Giving it the maximum air step up to
the first possible deeper support reaches at most X750.4375. Each
further missed stair leaves the branch farther west. The arithmetic
checks 11,493 vertical updates and 11,553 geometry steps through
these bands. It reaches neither X766 nor a Y48 support beyond
the E376 origin. No continuation or controller movie qualifies.
Renewed jumps after a different lower support remain outside this
comparison.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E381-four-two-west-roof-lip-drop/west.py \
  | diff -u experiments/E381-four-two-west-roof-lip-drop/evidence.json -
```
