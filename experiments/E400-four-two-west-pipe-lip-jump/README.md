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

## First results

All four floor launches replay from the original start in
pinned FCEUX and match all 52 native RAM samples each. The
7485 attempt first produced a zero-row startup timeout. An
isolated retry supplied its complete pinned trace.

| First A | First support | Position | Stored Y fraction |
| --- | ---: | ---: | ---: |
| 7484 | 7520 | X692.0625/Y96 | 32 |
| 7485 | 7520 | X692.0625/Y96 | 224 |
| 7486 | 7521 | X694.5625/Y96 | 224 |
| 7487 | 7522 | X697.0625/Y96 | 224 |

All four retain raw speed 40. The two earliest land two
updates before the pinned E310 contact. The next launch pass
tests 216 complete schedules in 4,372 updates. It finds nine
Y32 states absent from the archived E397 observations. Two
new phases reach X757.0625 on 7546 with raw speed 40 and
horizontal force 140. Both are independently pinned and
match their native traces. The zero-signature state is 11
updates earlier than E397's earliest recorded state in that
signature.

| Roof movie | Second A | Stored Y fraction | Fall signature |
| --- | ---: | ---: | ---: |
| [248-signature](candidates/west-lip-248-roof.fm2) | 7534–7535 | 136 | 248 |
| [Zero-signature](candidates/west-lip-zero-roof.fm2) | 7536–7537 | 56 | 0 |

The zero-signature gate comparison completes 5,420,309
represented updates and matches none of its 56 releases. The
248-signature comparison exhausts the remaining part of the
35-million combined allowance while forming 7620. Its receipt
includes the first batch excluded by the movement check. It
therefore reports 29,579,703 attempted represented moves against
the remaining allowance of 29,579,691. No matched path has
qualified. [First receipt](evidence-first.json)

## Final 248-signature comparison

Repeat only the exact pinned 248-signature root at X757.0625
on 7546 with stored fraction 136, raw 40 and force 140. The
first pass did not export its partial frontier, so reconstruct
from the same root and authenticated 944 E345 release states.
Keep the original ground masks, reverse position constraints,
and original-start validation. Allow at most 45 million
represented movement updates, 220,000 states per layer and
120 seconds. Keep the first receipt and completed zero-signature
outcome. The other seven modeled roof states stay outside this
pin-and-match comparison. A match still earns the previously
defined live warp, pipe and timing check within its original
controller replay allowance.

## Final result

The full 248-signature comparison finishes through 7631 in
33,083,147 represented updates with a peak of 146,919 states.
It matches none of the 944 releases. The completed zero- and
248-signature comparisons cover both pinned force-140 roots
and all 1,000 E345 releases. Other horizontal phases remain a
separate comparison.

The earlier Y96 foothold and zero-signature roof phase are
verified setup improvements. No path earns a changed pipe
replay. The verified World 8 latch stays 7711 and playable 8-1
stays 7933.

[Final 248-signature receipt](evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E400-four-two-west-pipe-lip-jump/floor.py native
python3 -B experiments/E400-four-two-west-pipe-lip-jump/floor.py pin
python3 -B experiments/E400-four-two-west-pipe-lip-jump/floor.py roofs
python3 -B experiments/E400-four-two-west-pipe-lip-jump/floor.py release
python3 -B experiments/E400-four-two-west-pipe-lip-jump/floor.py final \
  | diff -u experiments/E400-four-two-west-pipe-lip-jump/evidence.json -
```
