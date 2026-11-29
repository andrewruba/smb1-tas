# E316 · Carry the low 4-2 corner remainders through the shelf

The original-start E311 transfer reaches X563.5 at running speed with
132 integer pixels of camera separation on 6843. It enters the correct
source pipe on 7161, the World 8 pipe on 7711, and starts playable 8-1 on
7933. X564.125 with raw 40 and at least 132 pixels on 6843 is the
necessary approach screen for a separate 7160 entry attempt. The actual
8-1 split and calibrated displayed axe measure any time saving.

## Exact starting inputs and expected wall contacts

Use the [E311 remake transfer](../E311-four-two-native-remake-start/candidates/remake-from-r000.fm2)
from power-on. Reconstruct one controller history for each of E314's
five new first-foot remainders 32, 36, 44, 48 and 52. Reuse E314's
verified 64 running starts and exact fixed eleven-A comparison, saving
one real controller sequence per requested remainder at the tied
6789 pre-correction X473.6875 and camera X361. The archived E314
evidence already retains the remainder-32 inputs. Check the recovered
states against the full E314 layer counts and first-foot results.
[E314 corner comparison](../E314-four-two-phased-corner-prep/README.md)

On 6789 the invalid foot overlap should move Mario to X472.6875,
with Y118, raw speed zero, running cache, face left, moving direction
right, Right masked and the side timer at 16. Use inherited Left+Right
on 6790. The right direction is masked. With the running cache at
least 25, opposite facing doubles airborne friction to 456. Each new
remainder predicts raw −2 before the second correction, bringing
Mario to X473.5625 with camera X361, raw zero, cache 2 and remainder
88, 92, 100, 104 or 108. The neutral fall then predicts X479.5625/Y128
on 6796 with the same remainder and renewed timer 16. Check each
of these conditions in ordinary controller replay.

E204 already measures remainders 112–140 at this lower floor. E237
keeps the floor remainder 112 and then matches every byte of the
remake at the 6814 shelf. The inherited Left+Right on 6797 clears the
old force in `GetPlayerAnimSpeed` and builds the same remainder 208.
Neutral can preserve both the incoming force and the running flag.
Left+B while Left is masked preserves the force but clears the
running flag. A fresh 6798 Right+B+A jump then uses friction 152. Its
first horizontal calculation predicts raw zero for 88, 92 and 100,
and raw +1 for 104 and 108. The zero-speed outcomes can take an extra
one-pixel side correction and renew the camera hold. Longer camera
hold may cost acceleration. Check the actual effect through the shelf.
[E204 lower floor](../E204-four-two-preclip-force/README.md) · [E237 convergence](../E237-four-two-remake-clip-phases/README.md) · [Game code](../../docs/GAME_CODE.md)

## Bounded controller comparison

1. From the common E311 prefix through 6632, replay the five recovered
   prefixes through 6796. Carry each with the inherited neutral fall or
   use Right alone on 6796 to spend the last correction for earlier
   acceleration. Include one matching Right-on-6796 E311 comparator
   plus direct and restored controls. These 11 changes use at most
   8,764 native advances. Record corrected X, Y, cache, remainder,
   facing, moving direction, side mask, side timer, and camera on
   6789–6796. Only verified first-foot/second-foot shapes with live
   Y128 floor by 6796 continue.
2. From at most 12 measured floor paths including E311, compare the
   inherited and phase-preserving launches. Try fresh A on 6797 with
   either B alone or Right+B as the other held buttons. For 6798
   launch, choose neutral, Left+B, Right+B or Left+Right on 6797, then
   use B+A or Right+B+A on 6798. For both launch dates hold A for one
   or two updates, and use B alone or Right+B on the next update,
   preserving the chosen A hold. Use Right+B afterward through 6818.
   This gives 40 launch histories per floor and at most 96,284 native
   advances including controls when the exact prefixes are combined
   in one batch from 6632. Observe open grounded Y112 shelf states on
   6811–6818 and the last held-camera update.
3. Keep up to 12 distinct shelf states whose ordinary +2 raw per
   update allowance can exceed X563.5 and reach 132 integer pixels
   before the camera hold expires. Favor farther projected X, more
   separation and earlier support. Use E200's checked horizontal
   recurrence for promising open states within two million movement
   advances. If no state meets both relaxed screens, keep at most two
   distinct changed shelf states for the actual 6843 comparison. For
   each retained path, compare the E311 shelf release on its original
   dates and relative to the measured first shelf update. The release
   uses Right+B, Left+B, then Right+B+A. At a shelf landing approached
   in air at raw/cache 24, also compare the landing's Right+B with
   B alone, preserving its A bit. The cap can hold X fixed while the
   coast keeps the previous remainder, as the E311 shelf shows. Test
   at most 48 changed carries through 6843 in 17,182 native advances.

Use the E311-compatible V2 native runner for these three batches.
Reuse E300's measured floor and shelf checks and E200's pace screen.
Verify every overlapping unchanged E311 sample and replay each selected
floor or shelf state through its recorded update before changing its
continuation. Preserve both controller ports except the stated
controller 1 changes, all movie commands, and the full original start.
The combined native ceiling is 122,230 advances.

Score a measured improvement over X563.5 on 6843 at raw 40 and at
least 132 integer pixels. Retain the strongest measured improvement
or the most useful phase-preserving controller witness, with at most
two original-start pinned FCEUX replays through 6843. A measured
X564.125/132 state earns a separately bounded source-pipe trial.
Keep bulk observations under `local/experiments/E316/`.

## Verified result

Recovery of the five inputs reproduces all 3,336,188 E314 movement
advances and all per-update layer counts. The 11 changed floor replays
match the expected first and second foot corrections. Each neutral fall
reaches X479.5625/Y128 at camera X361 with raw speed zero and timer 16.
Right on 6796 instead gives X478.625, raw speed +1 and timer 15 for
each phase. All 12 distinct floor roots, including the E311 stock and
Right-on-6796 comparisons, proceed to the launch screen.

The 480 launches produce 294 distinct open shelf states. Four meet
both favorable movement cuts. All four also arise from E311's starting
phase. The checked E200 calculation uses 179,096 advances on these
states. With Right+B on the 6814 landing, the strongest support at
X496 carries remainder 112 and reaches a modeled X563.25. The second
pass uses B alone on that landing and restores remainder 208 at the
same X and camera, reproducing E311's X563.5/132 on 6843. This is the
fastest of the seven carried movies that retains 132 pixels. No tested
carry improves E311 or qualifies for the earlier source pipe. The
three batches use 113,579 native advances including controls.

The phase-preserving branch behaves as predicted. After Left+B on
6797, floor remainders 88, 92 and 100 keep raw speed zero on the
6798 jump and permit another one-pixel east correction and timer
refresh. Remainders 104 and 108 instead reach raw +1 and leave the
timer counting down. The two selected movies make the same change on
6797–6799 and bracket this threshold.

| Pinned movie | Remainder at 6796 | X / raw speed / remainder / timer at 6798 | X / separation at 6843 |
| --- | ---: | --- | --- |
| [Corner remainder 44](candidates/corner-force-44.fm2) | 100 | 481.5625 / 0 / 252 / 16 | 548.4375 / 130 |
| [Corner remainder 48](candidates/corner-force-48.fm2) | 104 | 480.625 / +1 / 0 / 15 | 548.0625 / 126 |

Pinned FCEUX agrees with all 22 sampled native RAM snapshots for each
movie. The extra correction buys one update of camera hold on 6798,
and the retained branch gets another correction on 6799. Both arrive
on the 6814 shelf farther west and at raw 18, against E311's raw 24.
The reduced speed leaves both short of the approach screen.
[Compact evidence](evidence.json)

```sh
for stage in check paths floors launches carries; do
  python3 -B experiments/E316-four-two-low-corner-recovery/recover.py "$stage"
done
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 -B \
  experiments/E316-four-two-low-corner-recovery/recover.py verify
python3 -B experiments/E316-four-two-low-corner-recovery/recover.py report \
  | diff -u experiments/E316-four-two-low-corner-recovery/evidence.json -
```
