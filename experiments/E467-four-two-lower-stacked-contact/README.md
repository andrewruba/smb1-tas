# E467 · Try the first 4-2 stacked strip from its lower row

R000 remains the full-run record. E458 and E461 reach X812.75
with camera X681 at the last upper-then-lower brick hold. They
need four more sixteenths before the timer expires. Their first
contact is the Y80 upper row. From the same pinned X748.0625
shelf pose, even 18 cap steps put the earlier 6898 jump at
X793.0625 before its first upper reset, 14/16 short of the
later E458 opening. Test the separate Y144 lower brick first.

A short shelf jump can move the downward Y117–127 foot sample
to the X800 row before its Y128–135 side probe. When the
incoming run hits the deep foot, stock `DoFootCheck` uses moving
direction and `ImpedePlayerMove` can clear raw speed and hold
the camera. The different vertical phase may permit a different
sequence of inward corrections and Y176 support. The earlier
E130 descent screen looked primarily for an uninterrupted pass
under the bottom row and ended its later jump range on 6897.
E458 and E461 vary the upper-row hold, rather than the lower-row
first contact.

## Bounds

1. Authenticate the E218 original-start west-camera movie at
   X748.0625/Y112, raw 40 and camera X636 on 6896. Verify the
   loaded E329 foreground, including the Y80 and Y144 rows.
   From that state compare fresh A on 6898–6903, held 1–7
   updates, with either Right+B or Left+B one update before
   launch. Independently omit Right for one airborne frame
   at launch plus 3 or plus 5, or leave the direction intact.
   Also test the no-jump Right+B run-off. Test at most 253
   changed schedules through 6944 and 19,200 NES advances
   including restored controls. Inspect raw speed, collision
   bits, camera, first reset, head contact and Y112/Y176 support.
2. Keep descending first resets at camera X681 on the lower
   row, including Y117–127 deep feet and Y128–135 sides.
   Exclude earlier upper contact or a head bump. For up to
   four measured first-reset roots, vary the Left+B reversal
   on the first or second update and resume Right+B after
   3–7 updates, with B alone elsewhere. Try the inherited
   bridge or one A on 6944. Cap this narrower batch at 80
   changed NES runs through 6982 and 27,000 NES advances.
   Compare resulting gap, held X, frame and X/raw on 6982.
3. Pin up to one new increase in held offset or a verified
   bridge gain that retains at least 131 integer camera pixels.
   A bridge with X911.625 at raw 40 and 132 pixels earns the
   E463 continuation and a correct 47/0 source check by 7160,
   World 8 pipe by 7710, playable 8-1 by 7912 and calibrated
   displayed-axe timing. Keep ordinary simultaneous inputs,
   both controller fields and FM2 commands outside edits.
   Write bulk receipts under ignored `local/experiments/E467/`.

### Lower-row approach bound

If no opening admits the target camera, read E130's two original
descent batches and classify each actual first stop at the X800 row.
Verify their archived manifests and traces. Compare the three stock
running and walking jump classes from Y112 for continuous A holds
of 1–40 updates, inspecting up to 100 vertical updates per class
and hold. Check that longer A has no effect by then, and check
the measured ordinary run-off. Test whether a dry descent from
above the lower row can pass through its entire Y112–116 shallow
landing band in one update. This bound requires a nondecreasing
X approach from the observed 112-pixel camera gap, no prior hold,
no earlier solid contact after takeoff and no second launch.

## Results

The 253 changed histories complete in **19,136 NES advances**.
All 49 sampled updates of the restored E218 control match its
pinned original-start FCEUX trace. None of the first contacts
at the X800 or X864 rows has camera X681. The 108 stopped short
jumps at the first strip contact its upper side at Y64–71.
The other 144 short jumps run past the lower brick and first
stop at the X864 strip. The no-jump run-off supplies the lone
new lower-row first stop, **X787.0625/Y132 at camera X676 on
6912**. The largest last-held separation among the new inputs
is X797.25 at camera X676, a gap of 121.25 pixels.

The authenticated E130 archives add 250 lower-row first stops.
Both batches also have X676 as their farthest camera. The
ordered vertical check covers 99 distinct dry arcs across the
three stock speed classes. Running arcs first cross Y112 at
Y112–115. Walking arcs cross at Y112–116. The measured
ordinary run-off progresses through Y112, 113, 114 and 116
before reaching Y118. These approaches all enter the shallow
landing band before reaching an eligible deep-foot height.

An ordinary downward foot already overlapping the bottom row
lands at Y112 while the sample is in that shallow band. A first
descending stop with no such landing has to reach the right
foot's X788 overlap on or after entering the deep band. At
ordinary cap the first overlap can advance from at most
X787.9375 to **X790.4375**. A first west-side stop can occur
even earlier because its right side probe starts at X787.
From the original 112-pixel scroll gap, the most favorable
camera for this direct approach is **X678**. The X681 branch
would need different geometry, such as a preceding contact
or a different vertical origin.

This comparison supplies no X681 lower-row root for recovery.
No new FM2 qualifies for pinning, and there is no verified
bridge or frame-rule gain.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E467-four-two-lower-stacked-contact
python3 -B "$experiment/lower.py" opening
python3 -B "$experiment/lower.py" report | diff -u "$experiment/evidence.json" -
```
