# E120 · Pair a different brake with the short 8-4 turn hop

R000 enters the water pipe on 16549, gains water control on
16719 and finishes on 17,868 displayed frames. The new route
needs an actual pipe entry by 16548, earlier water control,
and a verified displayed axe improvement from power-on.

## Starting evidence

The stock turn jumps on 16503 for five A updates. On 16531 it
lands at X3444.875/Y128 and raw speed −24. Left+B on 16532
reaches raw speed −26. Right on 16533 changes facing without
losing a speed unit, then the six-update return jump starts
on 16534 with doubled horizontal acceleration.

E084's four-update hop lands on 16530 while its water
destination is already loaded. That family fixes the first
grounded preparation to the stock Left+Right and tries only
six selected force/brake pairs. Its observed X3446.375/Y128
landing at raw speed −23 and force 200 is too slow. With
facing 3 and moving left, Left+B subtracts 456 from the
fractional force. Force 200 leaves raw speed −24, below the
fast airborne class. A lower starting remainder can instead
produce raw −25 after the boost. The following Right input
can lose that unit again. A useful state needs both leftward
progress and the fast cache after the turn preparation.

Use the E084 capped-force histories and combine them with
different first grounded preparations and first-hop starts.
Braking later before the first landing can preserve the
required camera advance even when the hop starts with more
negative steering. `X_Physics`, `ImposeFriction`, and
`JumpSwimSub` establish the force and facing behavior. The
actual movement, load and eligibility require replay.

## Bounded controller scout

Start from original R000 through 16395 in the pinned stock
game. Use the 32 E084 capped-force schedules, preserving
the existing A on each edited update. Start the initial
Left brake on 16490, 16491, 16492 or 16493. The inherited
brake is 16491. Coast through any updates before the new
brake. Hold Left from the brake until the short-hop setup.

Use one of the following grounded-preparation schedules.
Jump with Left+A for one to five updates at the listed time.

| Fresh A | Preparation starting on 16502 |
| ---: | --- |
| 16502 | none |
| 16503 | Left, or Left+Right |
| 16504 | Left then Left, Left+Right then Left, or Left then Left+Right |

After A release use Left through 16523 and Left+B through
16533. This gets the actual first ground boost regardless
of the landing frame. Observe destination 2/0, loaded
ground at Y128 and the first true running cache going left.
Each brake batch contains 960 histories, one parent
episode and one restoration comparison. The total ceiling is
596,604 native frame advances through 16533.

For a 16533 return jump, screen for grounded speed at least
25 to the left after 16531 and for the X progress needed after
the facing preparation. An effective ordinary running jump
must stay east of the pipe side through 16541, cross it at
Y87 or higher from 16542, and reach X3404.9375 or less by
16548. A competitive state earns a fixed continuation with
actual Right preparation, A and Down. The scout does not
use an inherited later outcome to score time. Keep the
original commands, controller 2 and other input rows.

```sh
for brake in 16490 16491 16492 16493; do
  python3 experiments/E120-eight-four-short-hop-brake/scout.py "$brake" --check
  python3 experiments/E120-eight-four-short-hop-brake/scout.py "$brake"
done
```

Bulk observations and unselected movies stay in `local/experiments/E120/`.

## Scout result and fixed early-floor continuation

All four scouts completed. Only one changed history reaches
loaded running ground by 16531. This is the [phase-zero short
hop](candidates/earlier-running-floor.fm2) with the original
16491 brake and Left+Right on 16502. After a four-update jump
from 16503, Mario lands on 16530 at X3446.375/Y128 with raw
speed −23 and force 192. Left+B applies doubled friction and
reaches X3444.8125 at raw speed −25 and force 248 on 16531.
The next Right preparation is expected to drop raw speed to
−24. An immediate jump would keep the high cache but begins
with facing left, so its regular airtime acceleration is lower.

From this exact original-start movie through 16531, jump on
16532, 16533 or 16534. The first branch jumps immediately.
On 16532 before a 16533 jump, choose Right, Left+Right,
Left+B or neutral. Before a 16534 jump, test Left+B then
Right, Left+Right or Left+B, Right then Left+B, and neutral
then Right or Left+B. Jump with Left+A for four to eight
updates. Use Left+B thereafter with or without a coast on
16545–16547. Try Down or Left+Down+B on 16548 and Down alone
on 16549–16551. This is 220 fixed histories, the direct and
restored parent controls, and a ceiling of 59,377 advances
through 16724. Score actual return clearance, pipe entry and
playable water. Verify the earlier running pose and best
return independently from power-on in pinned FCEUX.

```sh
python3 experiments/E120-eight-four-short-hop-brake/returning.py --check
python3 experiments/E120-eight-four-short-hop-brake/returning.py
```

## Verified return result

The 3,840 scout histories confirm the 16531 running pose is
unique within the tested families. Braking on 16493 loads
water as early as 16508, but those routes reach running
ground too far east. They do not supply the earlier return.

The 220 return histories all completed. Right directly on
16532 leaves raw speed and cache 24, facing right. The
fresh jump on 16533 then uses the lower-speed arc. An
immediate six-update jump on 16532 retains the running
cache while facing left, but reaches only X3410.375/Y80
with Down at the 16548 gate.

The [closest return](candidates/closest-return.fm2) instead
uses Left+B on 16532, Right on 16533 and six A updates
from 16534. After a three-update coast, Down is active on
16548 at X3407.8125/Y80, 2.875 pixels east of the latest
mouth position. Sixteen histories match its pipe entry
on 16550 and playable water on 16720, one update after
R000. Fifty more enter on 16551 and reach water on 16721.

Pinned FCEUX confirms the early running floor and the best
return from power-on. All 20 overlapping native RAM snapshots
match. Neither the earlier floor nor the faster destination
loads produce an earlier water entry. No new full-run timing
was measured. See the [compact evidence](evidence.json)
and [catalog](catalog.py).

The first full return observation timed out before recording a
sample with the offscreen Qt backend. The minimal backend replay
uses the exact same game, movie and timing settings.

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E120-eight-four-short-hop-brake/candidates/earlier-running-floor.fm2 \
  --out local/experiments/E120/fceux-floor-001 --start 16515 --end 16533
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E120-eight-four-short-hop-brake/candidates/closest-return.fm2 \
  --out local/experiments/E120/fceux-return-002 --start 16529 --end 16724
python3 experiments/E120-eight-four-short-hop-brake/catalog.py
```
