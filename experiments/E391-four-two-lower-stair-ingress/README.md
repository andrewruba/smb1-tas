# E391 · Check lower-stair ingress into renewed 4-2 footholds

The verified World 8 pipe latch is 7711 and playable 8-1 starts
on 7933. A comparable latch by 7710 can catch playable 8-1 on
7912. The geometric gate is a live inner left-side sample at
X766 or farther east at Y48 or deeper, before ordinary transit
around the east roof edge.

E377 tested single fresh jumps from the exposed Y80, Y96 and
Y112 stairs for direct X766 access. Its retained checks do not
give the first intermediate Y64 or Y48 support for each arc.
E387 closes renewed and alternating jumps from X743.4375 on
Y64 and X760.3125 on Y48. A lower launch whose apex is Y53–55
or Y37–39 can reach a higher step near the apex while its
outer side is clear. It can also skip the preceding shallow
foot window without taking a west miss. Check whether that
route gives E387 a stronger starting support.

## Bounded comparison

1. Verify E377’s retained E310 and E025 traces, source hash and
   loaded stair geometry. The pinned E310 reaches X697.0625 on
   Y96 on 7522 at raw 40. The retained E025 observation reaches
   X702.0625 on Y96 on 7526 at raw 40. Keep these observations
   separate from the admitted E377 launch ranges. Grant exposed
   support up to X733.9375 on Y80, X717.9375 on Y96 and X701.9375
   on Y112. Admit positive raw velocity through the original cap
   only before the corresponding right-side thresholds X723,
   X707 and X691. Admit nonpositive raw motion and a compatible
   absolute-speed cache in the extension. A launch already east
   of these exposed-stair bounds is outside the comparison.
2. Enumerate the 99 distinct dry held-A schedules from each
   height, including the three walking holds beyond E377’s
   explicit 1–32 schedules. Check Y53–55 and Y37–39 apices
   first. Reuse E387’s position bitsets and reverse necessary
   lanes for a first ordinary Y64 or Y48 support whose post-side
   X exceeds the corresponding E387 bound. Also retain any solid
   head contact or direct inner X766 sample. Use actual feet
   before sides, sign-dependent obstruction response and the dry
   cap and two-raw-unit friction bound in the forward pass. End
   on the first ordinary support after checking its sides. Stop
   at Y207, an ordinary east roof release, or a solid head hit.
   Record source height, cache class, hold, age, pre-side X and
   raw speed, and post-side X for any new contact. Keep a superior
   granted position separate from a stock controller witness.
   Allow up to 100 vertical ages per profile, 30,000 forward
   profile updates, 12 million combined forward and backward
   operations and 120,000 represented states per layer. Report
   every unfinished cohort if a limit is reached.
3. If the first-support screen raises either E387 bound, seed
   its two-height closure with the larger value. First verify
   that its grounded side-stop premise holds at the new grant.
   Allow up to two passes, 17,000 forward profile updates and
   eight million additional operations at the same layer cap.
   An unresolved head hit, an unclosed side-stop case, or an
   unfinished closure remains a separate bound. A renewed jump
   from Y80 or deeper or from Y32 ends this comparison. A direct
   or continued mathematical X766 pass earns a bounded witness
   check only if the input dates still allow a 7710 latch.
4. Reproduce the unchanged pinned source in FCEUX before testing
   any changed input. Limit that search to 384 distinct control
   schedules and 40,000 native advances. Preserve simultaneous
   directions, controller 2 and FM2 commands. A qualifying movie
   must reach the live chamber at X784 or farther east, activate
   warp control 6 and enter the World 8 pipe by 7710. Verify
   playable 8-1 and the calibrated displayed axe in pinned FCEUX
   from the original start before claiming a gain. Keep bulk
   output under ignored `local/experiments/E391/`.

## First intermediate supports

The E072 native archive supplies a separate stock Y80 foothold
at X723.4375 on 7554. Raw speed is zero, the walking cache is
24, and the collision bits are 254. The mathematical envelope
admits the farther-east exposed E377 launch grants.

| Origin | Profiles | Above-bound Y64 support | Above-bound Y48 support |
| --- | ---: | ---: | ---: |
| Y80 | 99 | X749.5625 | X761.3125 |
| Y96 | 99 | X745.3125 | |
| Y112 | 99 | X744.3125 | X761.3125 |

The best Y64 grant comes from the Y80 walking profile with A
held one update and apex Y53. Age 20 samples Y66 at X749.5625
and raw −1. The foot snaps to Y64, then the right side leaves
westward movement untouched. The best Y48 grant comes from a
running hold of six updates on Y80 or 22 updates on Y112.
This raises the prior Y64 envelope by 6.125 pixels and the
Y48 envelope by one pixel.

The first-ingress pass completed all 297 profiles, including
24 in the two near-apex bands. It used 2,215,192 forward and
1,529,118 backward operations in 9,145 forward profile updates.
Peak width was 74,513 states. There was no direct X766 sample
or solid head contact.

## Renewed support check

On each settled stair, positive raw motion is removed whenever
the right side is blocked. A following ground step in that band
can add at most two raw units. From the new Y64 grant this
reaches at most X749.6875 before the side check, west of that
stair's X750 inner side. On Y48 the corresponding check reaches
at most X761.4375, west of X766. From the open side a full-cap
step followed by the required correction also stays below the
new grants. The loaded right-side masks verify both intervals.

One closure pass completed all 99 fresh profiles at each of
the stronger grants. It used 2,066,427 forward and 1,174,662
backward operations over 7,934 forward profile updates. It found
no farther support, solid head contact or live X766 probe. The
bound is stationary at X749.5625 on Y64 and X761.3125 on Y48.
Earlier relaunches from Y80 or deeper remain outside this scope.
No changed controller movie qualified and the verified World 8
latch remains 7711.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E391-four-two-lower-stair-ingress/ingress.py \
  | diff -u experiments/E391-four-two-lower-stair-ingress/evidence.json -
```
