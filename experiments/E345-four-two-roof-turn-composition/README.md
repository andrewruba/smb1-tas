# E345 · Compose the full 4-2 roof turn with shifted arrivals and both fall phases

E122 and E311 enter the correct World 8 pipe on 7711. A correct
7710 latch would catch the earlier timing boundary with the same
loading path. The success metrics are actual playable 8-1 at 7912
and an earlier calibrated displayed axe than R000's 17,868.

E162 uses the zero vertical fraction on 912 selected releases after
a cap-preserving 7620 checkpoint. E343 covers exact releases with
shifted X from ten measured E278 ground setups, all at fraction 248.
The E342 dry envelope admits additional releases with both measured
fractions. Braking before the 7620 checkpoint could change launch X,
speed, facing and force together. Test whether a controller can
produce a qualifying fall from any of those combinations.

## Roots and bounded comparison

Use E122's pinned original-start movie and E162's pinned
`zero-fraction-roof.fm2` through their locked Y32 roof states on
7596. The parent position is X882.0625 at raw 40, camera X770
and warp control 6. Validate the terrain, both stock roof phases,
ordinary motion, and the two E145 corner collision paths against
retained original-start traces. Compare left/right/friction in
`X_Physics`, `OnGroundStateSub` and `ImposeFriction`, and the landing
and side probes in `PlayerBGCollision`, against the validated model.

1. Reuse E162's measured zero-fraction jump on 7542. Permit B-only
   for the first 0–15 airborne updates after its first A update,
   then use Right+B until the roof landing on 7558. As in E162,
   compare Right+B or B-only on each subsequent grounded update
   through 7596, keeping raw 40. Keep distinct horizontal setup
   states with their input paths. Include the exact pinned 7596
   states from the two parents.
2. Use E342's fraction-specific, from-lock release gate on
   7627–7632 and its relaxed reverse ground reachability to
   eliminate positions and speeds that cannot enter a qualifying
   release. Keep one path per exact X and horizontal state per
   frame. Compare the E121 distinct grounded movement classes
   including both directions and Up/Down filtering. No jump once
   the camera has locked. Stop at 20 million exact updates or
   130,000 states per ground layer per phase. Report any
   interrupted cohort explicitly.
3. Compare all four independent horizontal masks on each fall
   update, including below Y56, through first support at Y128.
   Use the E266 return projection for the correct pipe at
   X812.9375 on 7710 and the separately bounded E342 wall route.
   Allow 21 million exact advances and 200,000 states per
   fall layer per phase. End on roof reland, right-pipe bypass,
   or first support. The plan covers ordinary initial falls
   with gravity 144 and no post-lock jump.
4. A modeled qualifier earns up to eight controller replays
   through the World 8 pipe and actual playable 8-1. Verify both
   ports and all FM2 commands in the export, plus the exact
   contact and destination against pinned FCEUX from power-on.
   Use the E122 leftward return shape, including the late jump,
   and an independent Down pulse on or before 7710. Verify the
   displayed axe for any earlier split. Store full evidence
   under ignored `local/experiments/E345/`.

Use exact state search to compose input choices across windows.
Explicit trials in the native harness remain the gameplay check if
a model result qualifies. Retaining a mathematical projection alone
does not establish an earlier pipe or 8-1 split.

## Alternate bound after the ground frontier reaches its limit

If the complete lock search does not reach the lip within its
state limit, test the fall before asking how to reach it. Use every
E342 admitted from-lock release position and raw speed, separately
by date and fall phase. The first departure from the roof has
positive speed, equal cached speed, rightward movement, and no
collision bits cleared. Grant every force byte divisible by four
and facing value 1, 2, or 3, with either running speed flag. The
verified dry friction adders preserve the force byte modulo four
from the observed lock roots. RunningTimer counts down in air but
cannot affect air cap, friction or collision, so initialize it to
zero in this bound. These starting states include the exact
reachable movement states, regardless of the grounded input prefix.
Granting starting states does not claim controller reachability.

Use the same four exact masks, collision step, return gate, and
phase-specific dates. For positive motion in the open shaft, before
the first reversal there is no obstacle to reset speed except the
separately excluded east wall. Use E266's required braking distance
in this band before the first possible support. Force variants with
identical states can merge without discarding an input option.
Allow 36 million updates and 250,000 distinct states per width for
each phase. Test the earliest qualifying cohorts first and record
any unfinished dates explicitly. The bound ends at the first
ordinary Y128 right-pipe support or bypass. If a support qualifies,
seek an exact matching departure with the original grounded
movement and compare the actual World 8 latch at 7710.

## Reachability follow-up for the granted fall roots

The widened fall comparison projects 7710-mouth access only for
fraction zero on 7630 and fraction 248 on 7630–7631. The leading
hypothetical release is X957 with raw speed +12, force zero,
facing 3, and the running speed flag. Simultaneous Left+Right
can set facing 3 on a grounded update. It can also reset a very
slow grounded skid or consume position during earlier braking.
Test that constraint with the actual controller model.

For these three date/fraction cohorts, walk the scored falling
graph backward from the projected mouth qualifiers, retaining
the exact release X and horizontal state (ignoring RunningTimer
while airborne) and one verified fall path to support. Reuse exact
states from the forward fall search. Permit 18 million additional
forward and backward advances per cohort and up to 250,000
states per fall layer. Then run the exact lock-ground movement
toward only the qualifying release position/speed pairs and
filter the first fall against its exact state, including force
and facing. Test the latest free-steering branches first. Use
a cap-preserving prefix through 7620, 7616 and 7612 in turn,
then attempt fully independent steering from the lock if the
earlier branches require it. Prefixes after the lock compare
Right+B and B alone and keep raw 40. Test at most 25 million
grounded advances and 220,000 states per layer per phase total.
For a controller-reachable fall, first try the independent
Down pulse and Left+B return from the reached support. A real
7710 World 8 latch earns pinned playable 8-1 and full timing.

## Measured pre-lock force phases and nearest reachable comparison

The exact ground comparison finds no projected-mouth release from
the two pinned parents. The closest matching position and speed
from the fraction-248 parent is X957 on 7631, with raw +11,
cache 11, facing 3 and running speed true. Its force is 160,
outside the qualifying force range for that pair. E132 archives
a distinct setup family before this ground turn. Its inputs vary
two airborne runs at cap. Test all exact E132 frame-7596 states
that match the pinned X, roof fraction, lock and camera. Require
the measured movie and trace hashes. Use one exact input history
per state and the preceding 25-million-advance and
220,000-state limits as a separate budget for this root family.
Keep the same release gates and latest-first branching schedule.

For diagnostic playability, retain the closest measured
position/speed/facing/force comparisons and give up to eight
exact releases with no matching fall up to three million total
fall updates under all four direction classes. In this arm, relax
the mouth projection by up to four pixels so an exact first
support can survive to the endpoint. Score existing positive
qualifiers at the real mouth, irrespective of the wider
diagnostic screen. Replay the strongest distinct support from
power-on in pinned FCEUX, preserving only a compact receipt
and useful movie. If its optimistic projection still misses
X812.9375, record the physical shortfall without a timing claim.

## Results

The initial general ground searches reached the 130,000-state
limit on 7605 (fraction zero) and 7610 (fraction 248), before any
fall. The alternate check completes all 386 release position/speed
pairs and all **148,224** granted horizontal states in **10,718,368**
air updates. The backward pass finds 1,000 distinct hypothetical
release states that can project far enough west, across the three
cohorts below. Every one is facing 3 with the running flag set.
None is compatible with the recorded ground preparation.

| Retained Y fraction | Release frame | Granted roots with a qualifying fall | Best relaxed projection on 7710 |
| --- | ---: | ---: | ---: |
| 0 | 7630 | 56 | X812.6875 |
| 248 | 7630 | 416 | X811.6875 |
| 248 | 7631 | 528 | X811.8125 |

The narrower search completes all branches from the original lock
parents, including all 71 cap-prepared fraction-zero starts, in
9,993,066 ground updates. A separate **16,364,135** ground updates
complete the same matching from all 64 original E132 force phases.
The independent 7596 search is complete within this no-jump
scope for both preparations. The reachable facing-3 setup at
X957 and raw +11 on 7631 has force 160, outside the hypothetical
qualifying residues for that exact release. The fraction-zero
parents do not reach any of their five qualifying X/raw pairs.

The [original-start witness](candidates/facing-three-return.fm2)
takes X957/Y32 at raw +11 on 7631 with facing 3 and force 160.
Pinned FCEUX matches all 35 modeled grounded updates and all 28
modeled fall updates. It lands on 7659 at **X937.75/Y128**, raw
−24 and force zero. Its optimistic return reaches only **X813.75**
on 7710, **13/16 pixel** east of the pipe mouth, tying the earlier
best projection. The diagnostic replay stops at the right pipe.

This closes the checked 7627–7632 ordinary first falls from the
specified locked states and preparation families. On 7633 the
E342 relaxed envelope already admits all 820 geometric
departure pairs. For each positive raw speed through 40,
exactly that many sixteenth-pixel positions could cross from
below X957 on one update. Both fall profiles miss the mouth
even from this full set. A later release in the same geometry
has less time through 7710, so allowing later ordinary
departures cannot help. Other lock states, fresh jumps, and
relands that change the drop geometry are outside this
comparison. The earlier World 8 latch and playable 8-1 split
remain unverified.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
mkdir -p local/experiments/E345
for pair in screen:screen envelope:fall-envelope match:match measured:measured replay:replay; do
  python3 -B experiments/E345-four-two-roof-turn-composition/turn.py "${pair%:*}" \
    > "local/experiments/E345/${pair#*:}.json"
done
python3 -B experiments/E345-four-two-roof-turn-composition/report.py \
  | diff -u experiments/E345-four-two-roof-turn-composition/evidence.json -
```
