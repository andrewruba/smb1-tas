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
