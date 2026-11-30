# E440 · Check an eastward first correction at the second 4-2 strip

R000 is the full-run reference. E311 reaches the correct World 8 pipe
on 7711 and playable 8-1 on 7933. The earlier source route needs
X911.625 at raw speed 40 with a 132-pixel camera gap on 6982, then
the intended 47/0 pipe on 7160, the World 8 pipe on 7710, playable
8-1 on 7912 and a faster original-start calibrated displayed axe.

## Starting state and hypothesis

Use the original-start pinned [E130 fast descent](../E130-four-two-shelf-descent/candidates/fast-descent.fm2)
on 6921 at X810.5625/Y176, raw and cached speed 40, camera X698
and no side timer. E423's first westward deep-foot correction leaves a
modeled held separation of at most 131.875 pixels. E438 changes force
phases before a known westward first correction. If Mario brakes and
reaches the strip while moving weakly left, an eastward first correction
instead adds a pixel before the hold. That can gain up to two pixels at
the same precontact X. The braking and remaining recovery runway must
leave the required forward position. E431 starts its turn from shallow
upper support. This comparison addresses the first dry launch directly
from the lower floor before any prior horizontal correction.

## Bounded comparison

1. Authenticate the pinned E130 controls, PRG0, and the loaded tiles
   used by E423. Check `JumpSwimSub`, `X_Physics`, `GetPlayerAnimSpeed`,
   `ImposeFriction`, `ScrollHandler`, `DoFootCheck`, and
   `ImpedePlayerMove`. The first eastward correction needs nonpositive
   raw speed on an eastward side response, or a descending deep foot
   with remembered left movement. Score positive position after the
   real one-pixel correction. Grant either remembered direction at
   zero raw speed in the relaxed precontact calculation.
2. Run paired scalar and position-bitset screens for dry continuous
   A holds 1–35, launch dates 6922–6944 and the three ordinary dry
   launch classes. Before launch grant ordinary bounded raw speed
   changes, walking-cap clamps and the low-speed grounded skid.
   After launch grant any signed change of at most two raw units per
   update within the dry cap checked from cached speed. End a path at
   its first reset, head bump, shallow support or lower-floor reland.
   For a non-resetting side probe keep its position even though the
   following input mask might be constrained. Use the E423 real
   foreground probe order. Allow 12 million raw-position mask
   transitions, 160,000 probe evaluations and 90 seconds.
3. At the first eastward correction grant the most favorable ordinary
   unheld camera gap and a phase-255 restart. Check an independent
   upper bound on pace at each first contact date, including all
   possible final resets and the remaining camera hold. Count first
   contacts that fall short of either gate and report the strongest
   pace upper bound. A relaxed joint qualifier earns an exact
   controller recovery through 6982 with at most four million exact
   movements, up to 96 native trials and 20,000 native advances. Keep
   both controller ports and original movie commands apart from the
   tested controller 1 inputs. A measured gain survives only when it
   is farther at the same checkpoint and sufficient camera gap. Pin
   up to two useful new movies from the original start in FCEUX. A
   verified 6982 joint pass earns source and World 8 timing follow-up.

Bulk or generated output belongs under ignored `local/experiments/E440/`.

## Result

The two position calculations complete all **2,277 distinct dry
profiles**. They use 1,815,066 position-mask transitions, 257,360
scalar transitions, and 102,511 terrain probes. The cap-free finish
includes the 688 profiles with a viable scalar contact window and the
ordered foreground check on each of those windows.

Before a dry first correction, the favorable ordinary camera gap is
112 15/16 pixels. One eastward correction and four further one-pixel
advances can reach at most 131.75 by the end of the next full hold,
even granting the fastest raw-zero restart at force phase 255. A
132-pixel hold therefore needs at least five moves between the first
and final corrections. Regaining raw 40 by 6982 needs at least 22
updates after the last reset. The latest final and first corrections
are consequently 6960 and 6955.

The foreground calculation leaves just **19 distinct first-contact X
positions**, all on 6955. The farthest pre-correction position is
**X853.125** from the medium-class 6937 A11 jump. Granting the east
correction, five full pixels before a final reset, and the phase-255
restart puts the bridge at most at **X888**, 23.625 pixels short of the
X911.625 gate. Delaying the final reset cannot improve this upper
bound because it trades a capped recovery update for at most one
capped move before the reset. All three launch classes use the same
signed direction test, including either remembered direction at zero.

No relaxed state qualifies for a changed controller replay. The scope
ends at the first dry launch, with no head-induced vertical change,
re-land, earlier correction or actor displacement. This leaves the
E423 westward-first result and the E438 measured thin-strip hold as
separate comparisons.

[Evidence](evidence.json) · [Result row](results.csv)

```sh
set -o pipefail
python3 -B experiments/E440-four-two-first-east-strip/first_east.py \
  | diff -u experiments/E440-four-two-first-east-strip/evidence.json -
```
