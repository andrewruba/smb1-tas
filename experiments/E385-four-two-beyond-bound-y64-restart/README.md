# E385 · Test a renewed jump from the farther-east 4-2 Y64 stair support

The verified World 8 pipe latch is 7711 and playable 8-1 starts on
7933. An equivalent latch by 7710 can catch playable 8-1 on 7912.
The immediate geometric gate is a live X766 inner side sample at
Y48 or deeper without a prior ordinary east-roof transit. Require
actual chamber entry, warp activation, the correct World 8 latch
and original-start pinned timing for any claimed gain.

E072's retained `j7527-h5-left7542-h6` is grounded on 7545 at
X741.875/Y64, with raw and cached speed zero, vertical fraction
176 and side timer 16. It reaches X742.875/Y61 the update before
landing. E347's ordinary Y64 launch envelope goes only to
X740.4375. E377 checks single launches from other lower support
heights, while E381 ends at the first deeper support. A fresh
jump from the later measured root, or a farther-east supported
root from the E381 tail, can change the time of the inward foot.

## Bounded comparison

1. Verify the retained E072 native trace, input movie and receipt.
   Check its two inward feet before 7545, normal Y64 landing,
   right-side response, collision bits, speed cache and side timer.
   Reproduce the unchanged pinned E310 and E252 controls and match
   the loaded E025 Y64, Y48 and roof geometry. Compare the verified
   head, feet and side order in the original movement routines.
2. Recheck E381's generous Y64 tail separately. A west miss of
   Y48 keeps X at or west of X739.9375 on the last normal Y48
   sample. At vertical speed at least 3, the next deep band
   Y53–63 has at most four checked samples. The first inward
   crossing at air cap 24 gives up the outward pixel. The first
   later inward correction must set negative raw motion. Use these
   facts and the Y64 side check to verify any tighter granted
   post-support maximum. Otherwise keep the broader admitted
   E381 bound plus any favorable final side correction. Keep this
   start separate from the measured E072 root. Grant every
   supported X up to the relevant bound, nonpositive grounded
   raw speed in the side-contact zone, and all compatible fresh
   launch classes. Bound ordinary motion before takeoff with the
   same side stop. Allow up to 25,000 approach calculations.
3. Compare the 99 distinct dry held-A profiles from each starting
   family with the real foot and side order. Permit all relaxed
   horizontal changes within the original cap and two-raw-unit
   friction limit, retaining the moving direction at zero where
   needed. Record any solid head contact before ending the arc.
   End on the first normal support; inspect the sides after a
   support before ending. A normal Y32 landing ends this route.
   Keep the maximum Y48 support and the deepest chamber-side
   sample. Allow 12,800 profile updates, six million represented
   phase transitions and 120,000 states per layer. Renewed jumps
   after a different Y64 or lower support remain outside this
   single-hop comparison.
4. A granted Y48 support farther east than X759.375 only earns
   E376's mathematical reland continuation, up to two closure
   passes of 6,400 profile updates each. Only a direct X766
   sample or an E376 continuation to X766 earns new inputs.
   Pin the unchanged E072 input prefix in FCEUX before using it
   for changed comparisons. An optimistic granted root needs a
   real stock controller witness. Try at most 384 controller
   schedules and 40,000 native advances. Preserve simultaneous
   inputs, controller 2 and FM2 commands. A qualifying path must
   reach the live chamber, activate the warp and enter World 8
   by 7710. Verify playable 8-1 and the calibrated displayed axe
   in pinned FCEUX from the original start. Keep bulk evidence
   under ignored `local/experiments/E385/`.

## Initial bounded result

The retained E072 RAM agrees with the verified model for the two
inward deep feet and the Y64 landing and side stop. The E381 tail
grants a Y64 foothold no farther than X743.375 after its final side
check. Both starting bounds complete running holds 1–24 and reach
the width limit during hold 25. No completed arc reaches X766 or
a solid head obstruction.

The largest granted Y48 support is X760.3125 on a running
one-update hold. An E376 continuation from this granted position
finishes one stationary pass and finds no X766 sample. The grant
therefore earns no gameplay trial. Keep this capped attempt in
[the first receipt](evidence-first.json).

## Unfinished profiles with backward probe bounds

Continue only the 75 unfinished profiles in each starting family.
The first receipt's 1,074,524 movement checks and 3,200 profile
updates remain charged to the original limits. Give the remaining
work at most 4,925,476 phase and position-relation operations,
9,600 profile updates, and 120,000 exact position and motion
states per layer.

For each dry vertical schedule, work backward from the first
solid head hit, an inner X766 side probe at Y48 or deeper, or a
normal Y48 landing that can finish strictly east of X760.3125.
Grant all horizontal steps up to raw 40 before actual movement.
Allow any geometrically compatible one-pixel foot or side
correction and also allow no correction when building this
necessary position filter. Keep the original phase and direction
rules and the actual correction signs in the forward checks.
Any normal support outside the selected Y48 target ends the
single-hop route. Retain the earlier best Y48 grant and repeat the
E376 continuation only if the later screen improves it. The same
X766 and pinned timing requirements apply before changed movies.

## Completed result

The backward position filter completes all 99 dry jump profiles
for each of the measured and granted roots. Including the first
pass, the comparison accounts for 2,451,385 forward phase operations,
878,526 backward position checks and 8,988 profile updates.
No route reaches X766 or a solid head obstruction. Neither family
improves its earlier bound of X760.3125 on Y48.

That granted support remains outside E376's measured X759.375
origin. Its mathematical continuation is stationary and still
falls short of the chamber gate. It earns no changed controller
movie or timing comparison. The result covers one fresh jump
after the measured or granted Y64 support, through the first
ordinary landing.

[Final evidence](evidence.json) · [Result rows](results.csv)

```sh
mkdir -p local/experiments/E385
python3 -B experiments/E385-four-two-beyond-bound-y64-restart/restart.py initial \
  > local/experiments/E385/screen.json
diff -u experiments/E385-four-two-beyond-bound-y64-restart/evidence-first.json \
  local/experiments/E385/screen.json
python3 -B experiments/E385-four-two-beyond-bound-y64-restart/restart.py remainder \
  | diff -u experiments/E385-four-two-beyond-bound-y64-restart/evidence.json -
```
