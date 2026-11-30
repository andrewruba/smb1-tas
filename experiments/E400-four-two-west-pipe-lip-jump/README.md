# E400 · Clear the west pipe lip before the 4-2 stair ascent

E311 enters the World 8 pipe on 7711 and starts playable 8-1 on
7933. A correct 7710 latch can reach playable 8-1 on 7912. Score
the actual pipe, playable split and original-start displayed axe.

The pinned E311 `remake-from-r000.fm2` has Small Mario grounded
at X574.5625/Y176 on 7473 at raw and cached speed 40. Its next
one-update A press hits the overhead pipe at X587.0625/Y155 on
7478 and returns to the floor at X607.0625/Y176 on 7486. E396
starts its floor comparisons at X608. E025 shows the preceding
pipe ends at X608 and has a solid tile on the Y160 row. A later
full hold can clear that lip before the head reaches the pipe
and preserve full speed to a different stair support.

On the no-contact dry arc, a running jump on 7484 reaches Y96
at X689.5625 on 7519, west of the X692 foot threshold. Its next
sample on 7520 reaches X692.0625/Y99 and can snap to Y96.
A 7485 launch can reach the same foothold with a different
vertical fraction. The predicted fractions are 32 and 224.
Both contacts precede the pinned E310 Y96 contact by two
updates and preserve the full-cap position on that date.

## Four-date controller comparison

1. Verify the pinned E311 ROM, movie and full-RAM trace through
   7473–7503. Check the inherited pipe head hit, landing and
   subsequent Y144 support. Match the E025 loaded pipe, floor
   and stair tiles and the stock small-player head and feet.
2. Make exactly four changed controller-1 schedules from
   the same E311 prefix through 7473. Hold Right+B from 7474
   through 7524, adding A for 32 updates starting on 7484,
   7485, 7486 or 7487. Change only controller 1 on those rows.
   Preserve controller 2 and every FM2 command. Use the direct
   and restored native controls, with at most 12,000 native
   advances. Independently replay the four changed movies
   from the original start in pinned FCEUX, with at most
   40,000 original-start advances through 7524. Record
   actual launch, head, first support, collision bits, raw
   and cached speed and both fractions. A Y96 support through
   7521 at full pace earns the conditional comparison below.

## Conditional roof and pipe comparison

1. Use at most two pinned fresh Y96 roots with distinct
   retained motion or contact phase. Hold Right+B to the
   next launch on 7522–7527 and add A for one to three
   updates. From the first ensuing Y64 support, try a fresh
   second Right+B+A after one to three updates, with A held
   one to three updates. End by 7560. This admits at most
   324 schedules and 24,000 local movement advances. Match
   the E155 model to the unchanged E311 and E310 traces.
2. Only retain observed Y32 supports at an eligible X and
   date with a complete movement state or fall signature
   absent from E310 and E397 at that update. Verify at most
   two selected controller movies with the native harness
   and original-start FCEUX. Use up to 20,000 native and
   20,000 pinned advances in this verification. Recover
   actual controller masks and preserve both direction
   pairs. If a new pair survives, compare it to E345's
   checked 7630–7631 ordinary release gates with the E362
   necessary state bitsets. Limit this stage to 35 million
   represented movement updates, 220,000 states per layer
   and 120 seconds total. Report a capped comparison as
   incomplete. Any path must actually obtain warp control 6
   and camera X770 before its matched release.
3. Try at most eight qualifying fall and return paths, with
   the actual World 8 Down request by 7710 and at most 20,000
   further native advances. Verify any earlier World 8 latch,
   playable 8-1 and the calibrated displayed axe in pinned
   FCEUX from the original start. Store unselected movies and
   bulk evidence under `local/experiments/E400/`.
