# E397 · Carry alternate archived 4-2 roof supports into the turn

R000 finishes on displayed axe 17,868. E122 and E311 reach the
World 8 pipe on 7711 and playable 8-1 on 7933. A correct latch on
7710 can start playable 8-1 on 7912. Verify the original-start
displayed axe through the pinned setup if the split advances.

E345 finds 1,000 hypothetical no-jump release states whose fall
could reach the World 8 mouth in time. None matches the starts
used by E345 or E362. E371 completes steering from the earliest
pinned roof support on 7546. E364 starts from the pinned
fraction-zero support on 7558. Those runs fix the entering X,
cached running speed and other movement fields at their dated
roots. The staircase replays also contain early landings and
later relands with different starting positions and phases.
Check the exact observed poses for access to the known release
targets without repeating every earlier staircase input.

## Bounded comparison

1. Authenticate complete original-start pinned and native E123,
   E146, E162, E197, E310 and E122 archives with full RAM over the
   warp roof. Read at most 18 specified files, 55 MiB, 80,000 trace
   rows and at most 15,000 accepted dry roof samples on 7546–7620.
   Retain actual dry grounded Y32 at X756–956 with support, clear
   side bits, zero vertical speed and move force, and a retained
   fall force of 144 in the intended warp room. Group every
   observed position fraction in the two E342 collision signatures.
   Record last known activation status, origin controller movie
   and date. Count dark, nonroof or unsupported motion separately.
2. Reproduce the 56 fraction-zero and 944 fraction-248 exact E345
   release targets on 7630 and 7631 with existing verified E025
   terrain and the original 18-million-update backward fall limit
   per cohort. Seed the E362 position-bitset comparison with each
   accepted pose on its observed date. Use exact horizontal
   inputs before the first unblocked fall and preserve both
   simultaneous direction pairs. Use the necessary backward
   position/speed masks, the leftmost verified roof support and
   the 7268 full-speed bound. Grant the same favorable eventual
   warp lock used before. Store separate evidence for each
   vertical signature. Count at most 65 million represented
   movements and 500,000 exact positions in a layer per signature,
   with a 120-second limit per signature. A cap is inconclusive.
3. For up to eight matched releases, recover the actual previous
   rows and preserve both controller ports and movie commands
   outside the specified controller 1 changes. Require original
   movie identity, an unchanged local control and actual activation
   before the release. Use the matched fall and at most 64 local
   Left+B/short jump/independent Down continuations through 7935,
   capped at 20,000 native advances. Any actual 7710 latch and
   earlier control earn original-start pinned timing. Keep bulk
   evidence in ignored `local/experiments/E397/`.

This comparison begins from archived support poses and grants
ordinary steering on the continuous roof through the first
departure. Fresh jumps, nonstandard fall forces and new control
histories before those starts remain separate.

## Result

The 18 authenticated archives contain 4,578 observations in the
roof window. Of these, 1,813 are eligible dry support samples with
11 distinct stored vertical fractions. The E146 archives end at
the opening and contribute no roof samples. After deduplicating
by date, horizontal position, complete movement state and fall
signature, 425 distinct supports pass the backward position and
speed screen. Thirty add a state the earlier supports have not
already reached by the same update.

The earliest fraction-zero support in this set is E162's native
`j7541-a1` on 7557 at X784.5625, raw 40, facing left and force
184. It is one update earlier than E364's pinned fraction-zero
start. The other signature adds eight measured positions from
1/16 to 1/2 pixel behind the running ceiling, as well as new
movement combinations at the ceiling.

| Fall signature | Distinct starts | New compared to earlier seeds | Exact movement checks | Matches |
| --- | ---: | ---: | ---: | ---: |
| Fraction 0 | 119 | 9 | 5,037,290 | 0 |
| Fraction 248 | 306 | 21 | 33,358,255 | 0 |

The backward check reproduces all 1,000 earlier-mouth release
targets. Both steering passes finish, with the largest frontier
holding 146,919 position and motion combinations. No archived
support reaches a matching release and no changed movie qualifies
for replay. The verified World 8 latch stays 7711.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
mkdir -p local/experiments/E397
for phase in 0 248; do
  python3 -B experiments/E397-four-two-archived-roof-roots/roots.py --phase "$phase" \
    > "local/experiments/E397/phase-$phase.json"
done
python3 -B experiments/E397-four-two-archived-roof-roots/roots.py --report \
  | diff -u experiments/E397-four-two-archived-roof-roots/evidence.json -
```
