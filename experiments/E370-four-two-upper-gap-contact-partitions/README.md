# E370 · Finish the later first-contact comparison at the upper 4-2 gap

E366 completed the earliest first X480 contact, on 6787. Its later
first-contact coverage stopped during 6788. This comparison uses the
same pinned E128 `upper-shelf-run.fm2` and the same A-released upper
approach. It divides later contacts by the frame Mario leaves Y112
support and the frame of the first X480 correction, so each group has
its own necessary position and velocity limits.

R000 is the parent. An ordinary 6843 qualifier reaches X564.125
at raw speed 40 with at least 132 integer camera pixels. A changed
movie must reach the correct 47/0 source pipe by 7160, preserve that
destination, enter the World 8 pipe by 7710, and reach playable 8-1
by 7912. Use the original-start calibrated axe for full-run timing.

## Exact start and limits

1. Verify the E128 original-start movie and pinned trace, and the E344
   changed approach through its early floor. Use frame 6775 at
   X445.5625/Y112, raw and cached speed 40, force 64, camera X333,
   clear sides and no hold. Keep A released before the first
   contact and preserve all simultaneous directions. Allow the
   ordinary dry ground directions and B classes and all four air
   directions. End the first crossing on ordinary Y112 east-bank
   support. A west-bank support can start a later departure.
2. Check the exact positions of both banks and the loaded X480 face.
   The last support on the west bank ends before X461. An unsupported
   departure begins between X461 and X463.4375 at the running cap.
   On a direct crossing without a prior reset, X stays below 468
   until the first X480 contact. Descending to Y117 from Y112 takes
   at least five updates, granting the fastest dry fall force and
   any fractional phase. The four positions before the qualifying
   step span at most 111 sixteenths. Ordinary movement increases
   positive raw speed by at most two units per update. A final raw
   speed `r` therefore requires at least `4*r - 20` sixteenths before
   that step, so `r <= 32`. For `k` updates between departure and
   contact, use the stronger limit `floor(111 / (k - 1) + k)` when
   applicable. Feet sample before sides. The normal deep correction
   leaves X at most 468.9375, and at most 467.9375 at camera X356.
   An earlier side sample at X467 can start a distinct westward stop.
3. Recheck the latest possible dates using E365's generous recovery
   bound from raw zero. Retain direct first wall-contact dates 6788
   through 6794, with earlier completion for contact types that
   cannot meet the pace at that date. An earlier reset at the isolated
   brick can leave at most X462.9375 on or after 6787. Check whether
   returning from there can reach the first X480 contact in time.
   The remaining direct paths have no prior camera hold. Use both
   the post-correction X limit and the actual camera from the update.
   The comparison covers first deep feet and side resets on this
   crossing, including a shallow Y128 floor if its sides reset speed.
4. For each contact-date and last-departure partition, reverse the
   necessary X and raw-speed intervals within the gap. Check the
   admissibility of the reverse tolerances against the saved E128 and
   E344 rows and a reproduction of E366's 6787 contact maximum. Use
   the checked ordered-probe model on every retained forward input.
   Keep exact horizontal and vertical state and merge identical
   states within each layer. A position relaxation may overstate
   movement and must retain the actual states used by the forward
   check. Use at most 48 million exact movement checks overall,
   350,000 retained states per date partition and 250,000 reverse
   geometry or interval checks. Record complete and capped
   partitions individually. Treat altered terrain or unsupported
   contact types as outside the bounded comparison.

## Conditional carry

Compare the best reachable first-contact states against E344, E363
and E366. Keep up to six genuinely different roots, favoring a lower
camera at comparable pace, a farther-east deep foot, and an exact next
east correction that preserves the hold. Reuse E363's complete shelf
comparison with at most 12 million moves and 450,000 states per root.
For up to four 6843 qualifiers, verify the exported controller prefix
and carry using no more than 18,000 native emulator advances. Preserve
the original commands, controller 2 and all other input rows. Pin a
qualifying movie independently from power-on in FCEUX. An actual
6843 pass earns a separately bounded correct source and World 8 timing
check. Store generated traces and unselected movies under
`local/experiments/E370/`.
