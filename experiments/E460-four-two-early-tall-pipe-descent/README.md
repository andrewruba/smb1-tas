# E460 · Bring the two-frame-earlier tall-pipe jump to plant-free 4-2

Use R000 as the time benchmark. The E447 plant-free movie has full
running pace but first takes the tall-pipe jump on 7100, and its source
pipe latch reaches 66/8. E455's later launch needs a 5/16-pixel brake.
In the E445 archive, the near-pipe A29 jump on 7059 grounds Mario at
X1205.25/Y112 at raw 40 on 7097. Fresh A on 7098 starts the tall-pipe
jump two frames earlier than E447. It clears the tall pipe and reaches
the source top on pace with A held for 20 updates. The original E445
composition still has the source plant. Transfer the earlier jump to
E447's plant-free line and check the different descending height and
small fractional changes before its source contact.

## Bounded check

Check the stock dry `CheckForJumping` branch, `ScrollHandler`,
and ordered feet/side samples. The fresh A requires grounded support
on the preceding update. The tall pipe's top-edge foot at X1205
makes frame 7097 an observable support threshold on this approach.
The source camera check still happens before a foot or side correction.
Require camera X1216 or earlier, both halves of the source at X1348,
and destination 47/0 through the entry. An entry by 7160 earns a check
for the World 8 pipe by 7710 and playable 8-1 by 7912 before calibrated
displayed-axe verification.

1. Authenticate the E445 donor replay and E447's power-on FCEUX
   observations. Branch after 7057 on the exact E447 state. Try near A
   on 7058–7060, holds of 25–32, tall A on 7097–7099, and four
   independent prelaunch pads (Right+B, Left+B, B, Right). Set the tall
   hold to 20 for this first comparison. Require real Y112 support,
   fresh rising A and a clear passage to 7112 at gap 131, with at most
   one pixel of loss against the unbraked E447 position. Cap this batch
   at 288 controller histories and 24,000 native advances.
2. Select up to three distinct on-pace clearance states from each
   eligible tall launch. Sweep tall holds of 12–40 updates with
   the near approach and prelaunch pad preserved. Native replay
   through 7163 with up to 261 controller histories and 36,000
   advances. Check restored control against the E447 original-start
   observations. Inspect all source stops, camera separation, the
   farthest safe support and remaining pace. Do a dedicated Down
   check if a qualifying 47/0 mouth is attainable in observed replay.
3. Screen up to six observed downward states on 7146 in ordered
   source geometry, choosing distinct heights from the 7098 and 7099
   launches at no more than one pixel behind the unbraked line.
   Verify the complete stock terrain and ordered transition against
   each root's 14 native pairs. Cap each screen at six million checks.
   Keep an independently pinned power-on FCEUX movie for a materially
   different early launch that keeps pace. Keep bounds, selected FM2
   inputs, and compact observations here, with full traces under
   ignored `local/experiments/E460/`.

## Results

The 288 clearance histories took 23,007 native updates. Fresh A
started 16 jumps on 7098 and 28 on 7099. None started on 7097. Three
distinct 7098 and five distinct 7099 states passed the pace and camera
checks. The two best 7098 states keep X1242.75 at raw 40 through
7112. Left+B before A produces an otherwise on-pace X1242.6875.

The [saved original-start FCEUX replay](candidates/early-tall-pipe-clearance.fm2)
uses A30 on 7058 and A20 on 7098. On 7097 Mario stands at
X1205.25/Y112, then launches from that support and reaches X1235.25/Y62
on 7109 at raw 40. He keeps that speed past the plant-free source,
reaching X1342.75/Y128 at camera X1211 on 7152. All 28 sampled native
states match the independent FCEUX replay. This confirms the earlier
jump with the same source pace and the same 131-pixel camera gap.

The 174 longer input histories took 25,713 native updates. All 27
first source stops occur on 7148. No live state at camera X1216 or
earlier has a 132-pixel gap, and the farthest camera-safe support is
X1347.75 on 7154 for both launch dates. The six ordered models
resolve **7,691,287** transitions and finish through 7160. Two of
the steeper descents admit a first west stop on 7148 or 7149.
The farthest camera-safe model support is **X1347.9375**, one
sixteenth before the mouth. The comparison found no qualifying
47/0 entry or frame-rule gain.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
python3 -B experiments/E460-four-two-early-tall-pipe-descent/early.py \
  | diff -u experiments/E460-four-two-early-tall-pipe-descent/evidence.json -
```
