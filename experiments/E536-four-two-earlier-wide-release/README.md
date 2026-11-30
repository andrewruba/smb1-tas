# E536 · Carry the earlier gap-131 holds through the low brick

R000 is the full-run reference. From E470's late camera-X746
hold on 6966, E535's 6972 A5 reaches X903.5625 at the first
head check, seven sixteenths before X904. Its short A4 gets
past the brick and meets the lift too low. E525's A4 is also
too low and belongs to the distinct camera-gap-123 route. The
real E449 first contacts on 6941 and 6942 release one and two
updates earlier than E470. Both hold gap 131 at X876.75,
camera X745 and raw 24. Their previous suffix screen uses a
single preceding Left+B and ends on 6982.

## Bounds

1. Authenticate E449's `after-hold` archive, its original-start
   `control-6925` recording and the controller movie receipts.
   Use the restored real 6964 and 6965 held states for the two
   first-contact dates. Confirm real side timer one, loaded dry
   floor and overhead brick, and equal integer camera movement
   on the first released updates. Check stock `X_Physics`,
   `ImposeFriction` and head ordering. Compare E535's previous
   camera-X746 calculation and E525's measured short arc as
   separate benchmarks.
2. Compare every effective nonnegative grounded direction/B
   input from each measured last-held floor through 6971. On
   fresh A on 6972, require a genuine running cache. Compare
   independent ordinary air directions until 6982 for A5, A6
   and A7. Use the E535 collision-free head/side screen at the
   actual X and running-class Y on each update. Compare the
   first potential head column on 6979 and bridge pace while
   keeping the original gap. Allow four million movement
   checks and 120,000 retained states per layer.
3. From each earlier phase, replay at most the fastest physical
   route for each of the three A lengths through 7056. Require
   the native result to match the restored receipt and modeled
   X, speed and camera through the bridge. Read the actual lift
   support and capped dry shore. Allow six changed histories
   and 15,000 native advances. Pin the fastest new dry- or lift-
   support phase at gap 131 from original start. Compare the
   same-date E472 shore and the faster E441 wide benchmark
   separately. A real earlier source requires 47/0 and later
   game timing checks. Preserve controller 2, commands and
   both simultaneous direction pairs.

Keep bulk observations in ignored `local/experiments/E536/`.

### Test the earlier head sample on the faster hold

The verified 6964 release places the 6972 jump 2.75 pixels
past the head threshold. From that same measured stop compare
the exact A5/A6/A7 launch on 6971 with the same ground, air and
terrain checks. Allow two million additional checks. Replay
up to three qualifying earlier routes through 7056 in at
most 7,500 native advances. Rank the caps by real shore X,
then earliest dry support and earliest true lift support.
Pin the overall leading route from original start.

## Results

The initial comparison checks **524,392 movement updates**.
From the earlier 6964 hold, A5 on 6972 reaches the first head
column at X906.75 on 6979 and holds X914.25 at raw 40 on 6982.
A5, A6 and A7 all reach X1069.25/Y176/raw 40/gap 131 on
7044. A5 gives the earliest lift support on 6988. The 6965
hold clears the head at X904.625 with A5 and reaches the dry
shore at X1067.125. Those four native runs use 14,662 updates.

The earlier-date comparison adds 182,929 movement checks.
Only A5 on 6971 reaches the bridge in the collision-free
head and side model.
It passes its first head test at **X904.5625/Y141 on 6978**.
The [original-start replay](candidates/earlier-wide-lift.fm2)
reaches X914.5625/raw 40 on 6982 and lands on the moving lift
on **6987 at X927.0625/Y137**. It reaches dry shore on 7020
and **X1069.5625 on 7044 at raw 40 and gap 131**. This keeps
the 5/16-pixel gain over the same prefix's 6972 jump through
the shore. The native follow-up uses 7,240 updates and
FCEUX matches all 93 consecutive samples.

The selected movie is 61/16 pixels ahead of E472's later
wide shore and 51/16 behind E441's faster wide benchmark
at the same 7044 checkpoint. Uninterrupted cap would reach
X1339.5625 on 7152. The measured route clears the earlier
lift deficit and has the position for a later source comparison.
It still has 131 camera pixels, and no earlier source entry
or frame-rule gain is established.

[Compact evidence](evidence.json) · [Result rows](results.csv)

Reproduction uses the ignored E449 `after-hold` and
`pin-control-6925` archives.

```sh
set -o pipefail
experiment=experiments/E536-four-two-earlier-wide-release
python3 -B "$experiment/earlier.py" | diff -u "$experiment/evidence.json" -
```
