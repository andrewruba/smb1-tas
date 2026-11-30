# E518 · Land on the first two high pipes in the 4-2 warp room

R000 is the displayed-axe reference at 17,868. E123 preserves
the verified 7161 source and first reaches Y112 on 7316 at
X182.0625/Y112 with raw 40. Its next long jump passes the high
pipe at X256–303. On 7363 it is still above the Y48 landing
band at X299.5625. The next update carries its left foot east
of the pipe. The movie lands the later low tread on 7388 and
reaches the next Y80 support on 7416. A slightly shorter or
earlier jump may land on that missed high pipe at the same
running pace. This precedes the late-roof and right-pipe
comparisons in E486, E497 and E513.

## Bounds

1. Match E123's original-start source prefix against pinned
   E122 and verify its first Y112 support and the loaded X256–303
   and X352–399 Y80 pipe tiles. From 7316, hold Right+B and test
   independent fresh A on 7317–7329 for 16–32 updates. Compare
   221 native movies through 7367 within 25,000 advances with a
   restored baseline. Retain a real Y48 support at raw 40 on
   the inherited position line. Record the earliest measured
   frame and horizontal and vertical phase.
2. Take up to four distinct measured first-pipe profiles,
   preferring earliest capped support. On the first four fresh
   dates after that footing compare a new Right+B+A for 1–8,
   10, 12 or 14 updates. Compare up to 176 changed movies and
   38,000 native advances through 7480. Keep the first cap-speed
   Y48 support on the X352–399 pipe. Also log the first Y80
   support on the later X416–463 pipe and first ordinary Y32
   roof. Record exact loaded feet and first support independently.
3. From at most two capped second-pipe roots, try a fresh jump
   one to four updates later for one to eight updates. This
   allows at most 64 native continuations and 24,000 advances
   through 7440. Score any earlier actual Y80 or Y32 support.
   Pin up to two verified physical leaders from power-on in
   FCEUX. An on-pace leader that reaches matching support by
   7416 may inherit the original return route. Only a real 7710
   World 8 latch, playable 8-1 on 7912 and confirmed displayed
   axe count as timing success. Preserve both ports, FM2 commands
   and opposing directions. Keep full trial data under ignored
   `local/experiments/E518/`.

### Fixed suffix check

The verified chain stands at X432.0625/Y80 on 7416 at raw 40,
matching E123 position and support with different facing and
force. Keep the three changed jumps through 7416 and restore
E123's complete original inputs from 7417. Replay this single
movie from power-on in FCEUX through 7940, preserving both
ports and every command. Compare the first Y32 roof at X480,
warp lock, intended World 8 latch and playable 8-1. If the
unchanged suffix reaches the actual mouth one update sooner,
try a single retimed Down through the earlier playable gate.

The unchanged suffix reaches the usual roof date but loses a
sixteenth before the lock and turns while still on the roof.
Test one force-matched splice from the same three high contacts.
On 7345–7374 clear Right while retaining A and B. All 30 updates
are airborne at raw 40 and facing right in the pinned chain.
With no horizontal direction, the airborne routine skips friction.
Each omitted Right avoids the +228 force add, giving +72 modulo
256 across the 30 coasts. On grounded 7416 use Left alone to
spend 208 force units and prepare the left facing. This predicts
X432.0625/Y80 at raw 40 and force 44, as in E123. Verify the
same pipe contacts, actual roof and World 8 and 8-1 dates by
one further original-start FCEUX replay through 7940.

## Results

The inherited route's last overlapping foot sample is 7363,
**X299.5625/Y47**, one vertical pixel above support. On 7364
Mario is at Y51, but both feet are east of the pipe. The 221
first-jump trials find 174 shallow Y48 landings at full pace.
The 176 second-jump trials find 31 full-speed Y48 landings on
the next high pipe. All 64 third-hop trials reach the later
Y80 support. In total the three native batches take **70,697**
advances including their restored controls.

The [pinned chain](candidates/third-high-pipe.fm2) holds A for
16 updates from 7317, 12 updates from 7344, and one update on
7382. Original-start FCEUX matches all 62 sampled native RAM
states through 7440. The first two supports are the earliest
possible dates on the inherited cap line because of the
X+12 foot-probe thresholds. The third is six updates earlier
than the E123 control. It ties the original X on those dates.

| Support | First frame | X | Y | Raw speed |
| --- | ---: | ---: | ---: | ---: |
| First high pipe | 7341 | 244.5625 | 48 | 40 |
| Second high pipe | 7380 | 342.0625 | 48 | 40 |
| Next lower pipe | 7410 | 417.0625 | 80 | 40 |
| E123's next lower pipe | 7416 | 432.0625 | 80 | 40 |

The direct splice restores E123 from 7417, reaches the same
Y32 roof on 7431, and activates the warp on 7596. It loses one
sixteenth before the warp lock. On 7659 it is still on the
roof, so the fixed return reaches no World 8 latch by 7940.

The [force-matched splice](candidates/third-high-pipe-repaired-suffix.fm2)
preserves all three earlier contacts. The 30 cap coasts and
Left on 7416 restore X432.0625/Y80, raw 40, force 44 and left
facing. Pinned playback through 7940 matches the stock first
Y32 roof on 7431, X882.0625 at warp lock on 7596, and the
right-pipe landing at X937.75/Y128 on 7659. It enters World 8
on **7711** at X812.6875 and starts playable 8-1 on **7933**.
On 7710 it still has X815.1875/Y125. The earlier high contact
chain gives a different local route at the same longitudinal
pace. It saves no frame rule.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E518-four-two-early-high-pipe-chain
mkdir -p local/experiments/E518
python3 -B "$experiment/high_pipes.py" --pin > local/experiments/E518/final.json
python3 -B "$experiment/high_pipes.py" --return > local/experiments/E518/fixed-result.json
python3 -B "$experiment/high_pipes.py" --force-match > local/experiments/E518/force-result.json
python3 -B "$experiment/high_pipes.py" --report | diff -u "$experiment/evidence.json" -
```
