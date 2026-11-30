# E374 · Compare unobserved first-hop relands from the earliest 4-2 roof support

The verified World 8 pipe latch is 7711 and playable 8-1 starts on
7933. A comparable latch by 7710 can reach playable 8-1 on 7912.
Verify the real destination, comparable playable split, and calibrated
displayed axe from the original start for any gain.

E371 checks uninterrupted ground from E310's pinned frame-7546
roof support. E356 and E360 begin their varied first hops on 7585.
E360 includes E310's pinned frame-7610 reland. The other measured
E310 reland on 7611 is X919.5625/Y32, raw 40, force 96, timer zero
and fraction 200. It shares the motion and collision profile of a
27-update running hop from the E197 state on 7584. Holding A for
five updates gives the pinned E315 reland profile with fraction 144.
Two Right updates and 25 neutral air updates preserve raw 40 and
give `(152 + 2 × 228) mod 256 = 96`. This places the measured state
inside the E356 and E360 comparisons. Earlier first hops can still
produce unobserved reland combinations, especially a raw-40 landing
with timer zero and a different retained fraction or force.

## Bounded comparison

1. Verify the pinned E310 frame-7546 Y32 support, X757.0625, its
   complete horizontal motion and retained fraction 168. Check the
   original E197 and E315 controls, the two E310 reland observations,
   and the loaded E025 roof. Grant the stock active warp for the
   model screen. Actual candidate playback must verify activation.
2. Use E342's relaxed ground moves and E356's direct-jump profiles
   from the earlier E310 pace to establish the necessary latest
   second launch and downward gate. Cover the full 99 held-A dry
   profiles, with at most eight million geometric movement checks
   and 120,000 states per layer. Check E357's lip reversal bound on
   the earlier pace. A slower initial hop before an ordinary run-off
   has E348's separate pace bound. For a slower initial hop before
   a second launch, charge at least 21 or 24 updates at raw cap 24
   and the independent loss needed to reach the second gate speed.
   Record any slower-class timing overlap without assuming a usable
   controller path. The detailed reland arm concerns running first
   hops.
3. For first launches 7547–7584, compare all running held-A profiles
   that can achieve a normal Y32 reland before a returnable release
   or second launch. Use exact horizontal movement with all ground
   classes and air directions. Keep the farthest X by complete motion
   tuple and reland date, separately for the two retained fall
   profiles. Grant every lesser in-roof X as needed. Use at most
   30 million movement checks, 150,000 states per layer and 120 seconds
   for the first-hop envelope. Exclude other supports, contacts above
   the roof or a prior fall off its far edge. Report any limit reached.
4. For the ordinary run-off, compare the reland states with the
   56 and 944 exact E345 target states using E362's lossless position
   bitsets. Remove overlap only at an identical X, motion, date and
   retained collision profile from E371 or the fraction-zero E364
   envelope. For a direct second jump, use E360's maximum-X dominance
   rule and the same exact feet and sides. Reuse the earlier covered
   relands and propagate only differences. Allow 20 million phase
   operations, 400,000 exact states per bitset layer and 120 seconds
   for the ordinary arm, plus 15 million movement checks, 150,000
   states per layer and 90 seconds for the direct second-jump arm.
   The existing backward fall limit is 18 million moves per cohort.
5. A projected survivor earns up to 15 million additional represented
   movements and 90 seconds to recover an exact first-hop position
   and normal controller path. Try at most eight native continuations,
   preserving simultaneous directions, controller 2 and FM2 commands.
   Require actual warp control 6 and camera X770 before the final fall,
   a correct World 8 latch by 7710, and the earlier playable split.
   Verify any qualifying movie from the original start in pinned FCEUX
   through the calibrated displayed axe. Keep exhaustive output in
   ignored `local/experiments/E374/`.

## Initial bounded result

The earlier E310 pace envelope again ends at launch 7616 and first
downward sample 7636. Charging the slower first hop's missed capped
distance and the independent braking deficit in the second flight
removes every slower-first projected gate.

The broad running first-hop arm finishes launches 7547–7566 before
reaching 30 million movement checks during the next launch. The
ordinary follow-up reaches both release dates in 3,730,139 bitset
operations and finds no projected release from those earlier or
partially processed running hops. The second-jump arm reaches its
15-million-check limit while propagating the new grounded states,
before it reaches any second downward gate. The earlier roof reland
question remains incomplete. No candidate earned a timing replay.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
mkdir -p local/experiments/E374
python3 -B experiments/E374-four-two-earlier-first-hop-relands/early.py screen \
  > local/experiments/E374/screen.json
python3 -B experiments/E374-four-two-earlier-first-hop-relands/early.py report \
  | diff -u experiments/E374-four-two-earlier-first-hop-relands/evidence.json -
```

## Follow-up with necessary position and speed bounds

Preserve the initial capped screen and receipt. Run a separate tranche
with earlier elimination of motion that cannot reach a return target.
Use the same pinned source, early running launch dates, loaded geometry,
scorers and final timing requirements.

- For an ordinary fall, work backward from the E345 target position
  and raw speed pairs in each retained profile. Use the relaxed E342
  ground relation, which also includes the unblocked first-hop air
  moves. Retain the earliest necessary minimum X at each raw speed and
  date. Keep exact position bits and exact motion for the later release
  match. The backward allowance only decides whether an earlier maximum
  can reach any necessary position, and grants lesser X as before.
- For a direct second jump, work backward from each admitted downward
  sample at its own date, raw speed and collision profile. Use E350's
  relaxed air relation for exactly that jump's age. At the launch
  predecessor, enforce the compatible absolute raw speed at takeoff
  for its class. Then compose the bounds backward through the earlier
  E342 relation. The first-hop pass may use the union of the two
  branches. The second-jump ground pass uses only its own bound.
- Recheck that the covered E360 cells match the post-lock E374
  launch, age, collision profile and relaxed X/raw gate pairs before
  removing motion through that covered ground maximum. If a broadened
  cell remains, carry it independently and remove only exact covered
  gate phases. Before lock, keep the new states unless the same exact
  gate was checked. Retain all actual ground and air motion fields
  for the scored descent, including any surviving phase absent from
  the earlier comparison.
- Allow eight million relaxed or backward relation checks. Recompute
  the first-hop envelope with 30 million movement checks, 150,000
  states per layer and 120 seconds. Prioritize first launches
  7567–7584, then complete the earlier dates with the same tighter
  rule. Use the initial arm limits again for the downstream checks
  and any exact witness recovery. Write a separate screen and compact
  receipt with any interrupted stage or remaining date range.

## Tightened result

The necessary raw-speed and position check completes in 3,542,283
relation checks. The first-hop envelope completes all 38 launch dates
7547–7584 in 18,414,171 movement checks. Its ordinary arm completes
both E345 release dates in 3,733,632 phase operations with zero
projected matches.

The E360 post-lock cells cover the new screen's corresponding relaxed
gate pairs. After checking 135 second-jump cohorts and 58,371 new
downward states with exact motion and granted X, the 15-million-check
limit stops during the descent for second launch 7592 and downward
sample 7635. No processed cohort yields a favorable return. All second
launches from 7593 through 7616 finish. Six cohorts on 7592 finish.
The full relaxed table has 288 cohorts, leaving up to **153** to close.

[Tightened evidence](tight-evidence.json)

```sh
python3 -B experiments/E374-four-two-earlier-first-hop-relands/early.py tight \
  > local/experiments/E374/tight.json
python3 -B experiments/E374-four-two-earlier-first-hop-relands/early.py tight-report \
  | diff -u experiments/E374-four-two-earlier-first-hop-relands/tight-evidence.json -
```

## Third tranche for the unfinished second launches

Keep both existing exact receipts. Reconstruct the tightened first-hop
envelope using identical rules and limits and compare its completed
launches, check counts and per-date horizontal-state counts with the
retained result. Record a digest of the reconstructed reland maxima.
Carry the same 8-million backward/relaxed and 30-million first-hop
limits for reconstructing the decision states.

Limit new descents to second launches on **7592 or earlier**. Skip the
six completed 7592 cells only after verifying that each launch, held-A
count and first downward date identifies one complete collision cell.
Reuse the same necessary X and raw-speed gates and the actual takeoff
class checks. Keep the exact horizontal tuple through the descent.

Recheck E356's completed single-jump cells from its E310 starting
state through 7584, and from its E197 starting state on 7585–7592.
Remove an earlier reland state at the second launch when its exact
motion and X maximum are already covered by that ground layer and
every X/raw downward target in the cell was admitted by the earlier
comparison. If only some target pairs were covered, remove dominance
only at the checked exact-motion downward states. Use at most 12
million relaxed and backward checks including reconstruction, with
the previous relaxed layer bound. Allow up to 30 million new movement
checks, 150,000 states per layer and 120 seconds for the remaining
ground and descent comparison. Any direct qualifier requires a real
controller path, actual warp activation and the same pinned timing
checks as the earlier tranches. Keep the third output separate.

## Remaining second-launch result

The reconstruction matches the tightened receipt's completed first
launches, per-date state counts and 18,414,171 movement checks. Its
full reland table now has a retained digest. The 135 earlier completed
second-jump cells match unique launch, hold and gate identifiers,
leaving exactly 153 cells on second launch dates 7572–7592.

All 153 finish in 13,716,518 movement checks, plus 8,168 for the
earlier E356 ground controls. There are 28,047 new downward states
with exact motion and a granted X. None returns to the mouth by
7710. Together with the tightened result, all 288 relaxed direct
second-jump cells are now covered. The earlier running hops also
produce zero ordinary release matches in both retained fall profiles.

No movie earns a timing replay. The comparison covers normal roof
relands from first launches 7547–7584, followed by an ordinary run-off
or a direct second jump. The best verified World 8 latch remains 7711.

[Remaining second-launch evidence](remaining-evidence.json)

```sh
python3 -B experiments/E374-four-two-earlier-first-hop-relands/early.py remaining \
  > local/experiments/E374/remaining.json
python3 -B experiments/E374-four-two-earlier-first-hop-relands/early.py remaining-report \
  | diff -u experiments/E374-four-two-earlier-first-hop-relands/remaining-evidence.json -
```
