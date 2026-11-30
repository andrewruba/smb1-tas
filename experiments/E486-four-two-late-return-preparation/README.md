# E486 · Bound later grounded preparation on the 4-2 right pipe

R000 is the 17,868-frame displayed-axe comparator. E122 reaches
the correct 4-2 source on 7161 and the World 8 pipe on 7711.
The target is the actual World 8 latch on 7710, playable 8-1
on 7912, and an earlier calibrated axe from power-on. Preserve
the measured source entry throughout this comparison.

E442 compares arbitrary grounded preparation and first jump
through 7666. E471 compares later first jumps only after a
fixed running input or a one-row simultaneous-direction change.
Keeping the feet on the pipe for one or two more updates may
give a different effective friction and facing into the jump.
`OnGroundStateSub` changes facing after `X_Physics` sets
the friction multiplier. A fresh A dispatch skips the grounded
facing update. Its horizontal effect can therefore differ from
both running without A and steering in the air.

## Bounds

1. Authenticate the original-start E122, E434, E442 and E471
   supports at frames 7657–7659, and validate ordered terrain
   movement to the actual pipe latch. Use the loaded E025 room
   and first two foot tiles at X800 and X816 from `HandlePipeEntry`.
   The World 8 mouth ends at X812.9375. Comparison state includes
   raw and cached speed, fractional force, facing, moving
   direction, running state, exact X and current collision bits.
2. Calculate the best collision-free horizontal displacement
   up to frame 7670 by allowing every effective ground, fresh-A
   or airborne step on every update, regardless of launch date
   or terrain eligibility. Give this deliberately favorable
   comparison all 64 four-aligned forces and either cardinal
   or simultaneous facing at each measured support. Keep the
   westmost X for each exact motion state. Use E442's two-raw-unit
   per-frame westward acceleration allowance and raw −40 cap
   for the remainder through 7710. Check separately whether a
   first one-pixel terrain correction could beat the same-date
   position. Deep-foot corrections use the same sign rules as
   side contact. Score the horizontal allowance separately
   from actual pipe alignment.
   If the scalar correction grant beats the current position
   while the exact ordinary calculation ties, separate first
   contacts through 7670 from later contacts. Allow arbitrary
   sign-compatible corrections in the scalar comparison. For a
   later first contact, require the exact ordinary motion state
   through 7670 before applying the scalar allowance.
3. If the favorable position beats the existing X815.1875 on
   7710, return to the measured support states and ordered
   feet, head, and side checks. Compare all effective inputs
   with at most one first jump in 7667–7671, and a second jump
   delayed by 1–8 updates from the middle-pipe support with
   A held 1–3 updates. Score each possible final Down date.
   Allow ten million movement checks, 150,000 states per layer
   and at most eight FM2 replays of qualifying or measurably
   faster paths. An actual earlier latch warrants pinned
   playable 8-1 and calibrated displayed-axe verification.
   Keep raw trials in ignored `local/experiments/E486/`. Preserve
   opposing directions, controller 2 and FM2 command bytes.

## Result

The archived FCEUX replays confirm the E122 source latch at 7161
with destination 47/0. The World 8 latch stays at 7711 for E122
and E434 and at 7712 for E442 and E471. All four start playable
8-1 on 7933. Each has small Mario, camera X770, warp control 6,
and no active actor slots after the right-pipe support.

The exact-window terrain check covers all 39 dry jump profiles
through the first 13 updates after support. The swept range stays
at Y75–128 with clear side and head probes. An ordinary run can
lose the right-pipe floor on 7670, and that update still has
Y128. No earlier contact clears a horizontal collision bit.

The combined motion comparison completes **3,460,979** checks.
Arbitrary grounded, fresh-jump and air effects from the pinned
7659 supports still tie X815.1875 on 7710. The more favorable
force and facing grants do not move that western ceiling. The
measured 7657 and 7658 supports remain 1.5 and 1.125 pixels east
of the E122 position at the deadline.

| Support | Measured support X | Best 7710 X with force and facing granted | Necessary support X for the mouth at this pace |
| ---: | ---: | ---: | ---: |
| 7657 | 944.0625 | 816.5 | 940.5 |
| 7658 | 941.3125 | 816.25 | 938 |
| 7659 | 937.75 | 815.1875 | 935.5 |

The support thresholds are position grants for the collision-free
relaxation at the corresponding support date and raw speed −24.
Actual pipe height, contacts and Down still require physical play.

A scalar terrain-correction grant from the start alone produces
X814.75 for the 7659 support. Preserving exact ordinary horizontal
motion through 7670 before applying the same late correction grant
raises that bound to **X816.1875**. Even an arbitrary sign-compatible
first correction before or on 7670 would reach only X835.875 from
the 7659 support. A right-edge clamp is farther east than the
separate X979 grant. The left screen edge is beyond the maximum
westward distance available from any support before 7710.

The best motion bound is **2.25 pixels east** of the X812.9375
mouth. There is no qualifying new controller path or timing claim
from these measured supports. The ordered geometry of any earlier
or farther-west descent remains outside this comparison.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
python3 -B experiments/E486-four-two-late-return-preparation/preparation.py \
  | diff -u experiments/E486-four-two-late-return-preparation/evidence.json -
```
