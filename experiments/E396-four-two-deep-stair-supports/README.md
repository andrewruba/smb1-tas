# E396 · Check the deepest 4-2 staircase supports

The verified World 8 pipe latch is 7711 and playable 8-1 starts
on 7933. An equivalent latch by 7710 can reach playable 8-1 on
7912. The first west-side gate for this route is a live X766
inner left-side sample at Y48 or deeper before any ordinary
east roof transit.

E392 closes the five exposed stair heights Y48 through Y112.
E025 shows three additional physical treads at tile X672/Y160,
X656/Y176 and X640/Y192, which support small Mario at Y128,
Y144 and Y160 respectively. E310 verifies Mario grounded at
X667.0625/Y128 on 7510 at raw and cached speed 40. The next
fresh jump begins on 7513. A late or short dry jump from that
support can reach a different first upper tread. The distinct
lowest approach is the exposed Y176 floor east of the last
west pipe. It can change the lower side contact before any
upper stair is reached. The regular 0x54 floor at world Y208
continues below the staircase and does not supply an open
underpass around the warp-room wall.

## Bounded comparison

1. Check the pinned PRG0 ROM and stock movement source, the
   E025 loaded map and the retained E310 full-RAM trace for
   7509–7513. Verify the small foot, head and side probes, the
   lower treads and the continuous floor under the west wall.
   Keep the observed Y128 root and launch separate from a grant.
   Allow a local Y176 floor start from X608 eastward, after the
   preceding pipe geometry ends. Fresh launches farther west
   or from that pipe belong to a distinct approach.
2. Grant exposed launches up to X685.9375 on Y128, X669.9375
   on Y144, X653.9375 on Y160, and X637.9375 on Y176. Check
   their next inner sides at X686, X670, X654 and X638. Admit
   positive raw velocity in the open part of each support and
   compatible raw and cached speed, including settled zero,
   behind the right-side stop. Reuse E392's forward phase
   masks and reverse position lanes for all 99 dry held-A
   profiles at each of the four new heights. Give the pinned
   Y128 launch and profiles near a newly accessible side band
   first priority. Test a first post-side support that exceeds
   E392 at an upper height or reaches either of the two raw
   units immediately west of a lower inner side. Also inspect
   the live X766 gate and solid head hits. Stop on the first
   normal support after its side sample, at Y207, on a solid
   head hit or at the ordinary east roof release. Keep an
   unrelated western floor return or pipe contact explicit.
   Allow 100 ages per profile, 32,000 forward profile updates,
   19 million combined phase and position operations and at
   most 150,000 represented states per layer.
3. Check the missing transfers from E392's upper five starts
   onto the new deep supports. Use the preceding descending
   normal-foot window and E392's west departure arithmetic to
   bound the maximum X at each first deeper contact. Translate
   a bound only across verified matching tile rows. Check
   grounded steering and stock no-jump departures into the
   added treads. Keep the flat Y176 floor separate where its
   support geometry changes. Allow 35,000 vertical updates and
   30,000 scalar checks for this comparison. A failed necessary
   bound earns only its surviving profiles in the declared
   continuation budget.
4. If a first lower reland opens a blocked side or extends an
   upper grant, retain its exact sampled height, raw sign, age,
   post-side X and obstacle. Recheck the new bound with the
   stock grounded side order and the E392 renewals. Allow one
   additional comparison of up to 25,000 forward updates and
   14 million phase and position operations at the same layer
   cap. Head or pipe interactions whose continuation remains
   unresolved get a separate receipt. An unfinished outcome
   remains partial.
5. A mathematical X766 route with enough time for the latch
   earns a bounded normal controller check. First reproduce
   the unchanged E310 source in pinned FCEUX. Allow at most
   384 distinct schedules and 40,000 native advances, preserving
   simultaneous directions, controller 2 and FM2 commands.
   Require actual live chamber entry at X784 or farther east,
   warp control 6 and the World 8 pipe latch by 7710. Verify
   playable 8-1 and the calibrated displayed axe from the
   original start before claiming a gain. Keep bulk evidence
   in `local/experiments/E396/`.
