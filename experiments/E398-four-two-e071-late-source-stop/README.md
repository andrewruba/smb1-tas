# E398 · Close or carry the E071 late source-pipe contact in 4-2

R000 is the parent. E311 reaches the intended source pipe on 7161,
the World 8 pipe on 7711 and playable 8-1 on 7933. An improvement
needs an actual 47/0 source latch by 7160, the intended destination
through descent, World 8 by 7710 and playable 8-1 by 7912. Score the
full run at the calibrated original-start displayed axe and ending.

## Archived lead

E071's `first-pipe.fm2`, SHA-256
`09c7f55f512f9530d891c1b57f3513d0c61d147d74efa322289683cb6bdb08f7`,
seeds the 128 native tall-pipe trials at 7093. The native archive
`local/experiments/E071/tall-pipe-001/trace.csv` has SHA-256
`e0951a32cde1dc24a6df0a0047f16857094f2b7107cc6b22de382b8012a10aee`.
The preliminary review found 365 live 47/0 rows at camera X1216
or earlier on 7135–7147, including 49 grounded rows. The fastest
source approaches are distinct from E351's E320 frame-7148 roots.

The native `j7095-h14-prep0` is X1330.9375/Y132 at raw 40 and
camera X1208 on 7144. It first stops westward on 7145 at
X1332.4375/Y136, raw zero and camera X1211. `j7095-h21-prep0`
lands on top at X1333.4375/Y128 at the same camera on 7145,
then reaches X1338.4375/Y128 and camera X1216 without a stop
on 7147. The `j7096-h16-prep0` contact instead snaps to Y144
on 7145 with raw zero at X1332.4375. E077 begins its fixed
rebound recipes at the earlier lower stops. E395 only supplies
the final Down input. The untested comparison is independent
movement before the late contact and from the distinct top and
body supports in these E071 observations.

## Bounded comparison

1. Authenticate the E071 native receipt, controller movies,
   restored control, and all live source observations from
   7135–7147. Check the three E077 native recovery archives as
   lower-contact controls and the pinned E320/E260 source rows
   for the foot order and descent scroll. Read the byte-verified
   `DoFootCheck`, `DoPlayerSideCheck`, `ImpedePlayerMove`,
   `ScrollHandler` and `HandlePipeEntry` branches. Separate
   original-start FCEUX observations from archived native rows.
2. Check the first late east and west correction conditions.
   For the cap line, check whether a descending foot at X1333.4375
   on 7145 must stop or land shallow. Include a horizontal miss on
   that update, a rising right-side contact, and the stationary
   Y144 first support. Apply the actual first usable side after
   feet, maximum dry fall step, 2.5-pixel cap and signed collision
   response. From a reset, grant ordinary acceleration up to two
   raw units or one free east pixel with a reset on each remaining
   update. Any surviving mathematical first contact must still
   have both pipe-top feet and a legal saved scrolling state.
3. From each distinct pace-relevant live E071 start on 7142–7147,
   compare independent ordinary dry inputs through 7160. Include
   the measured Y128 and Y144 starts and airborne rising or falling
   rows on this approach. Record any earlier 7135–7141 support
   capable of a different running lower jump before declaring the
   pre-contact scope; such a support earns a separately reported
   comparison within the same budget. Use the ordered source collision
   model and allow independent legal A holds, horizontal directions
   and simultaneous directions. An optimistic screen may grant
   acceleration phases, actor clearance and legal input filtering,
   with 4 million checks and 450,000 states per layer. Any survivor
   earns the exact input and pipe descent check within 8 million
   advances and the same width. Keep the tile map, full motion,
   camera, and side timer in exact state deduplication and count
   unsupported mutable tiles or missing actor evidence separately.
4. At a possible latch require both correct feet at the actual
   input-effective Down update, camera X1216 or earlier, and no
   destination-changing scroll in the ensuing 48 updates. Count
   position before the correction, using the actual order of
   scrolling and feet. An exact pass earns up to four local
   controller replays through the room transition, and one pinned
   original-start FCEUX confirmation continued through the timing
   gates above. Stop without changed gameplay inputs if only a
   generous contact allowance passes. Keep FM2 commands and both
   ports except the intended controller 1 masks, and keep bulk
   output in `local/experiments/E398/`.

## Results

The E071 archive contains 365 live 47/0 poses at camera X1216
or earlier on 7135–7147. Its 49 grounded poses are on Y64,
Y112, Y128 and Y144. No earlier lower footing appears on
7135–7141. All eight grounded Y144 rows on 7142–7147 fail the
horizontal pace bound before ordered collision exploration.
The focused E071 and E077 controls match 82 ordered movement
pairs. The two pinned E260 latch rows reproduce zero and
+1 saved scroll and their respective descent destinations.

At X1333.4375 on 7145, the right foot already samples the
pipe. A descending Y128–132 sample snaps to Y128, clearing
the post-landing side probes. A descending Y133–143 sample
stops immediately. From Y127 or above on the prior update, a dry
fall of at most five pixels cannot skip the shallow band.
Delaying the horizontal foot sample instead must leave its
prior position west of X1332. A rising first side stop needs
the earlier X1331 threshold and reaches even less X after
its correction. These are necessary position bounds with
favorable movement after the reset.

| First reset | Latest pre-correction X | Post-correction X | Bound on 7160 |
| --- | ---: | ---: | ---: |
| 7145 cap line | 1333.4375 | 1332.4375 | 1347.4375 |
| 7146, previously outside the right foot | 1334.4375 | 1333.4375 | 1347.4375 |
| 7147, previously outside the right foot | 1334.4375 | 1333.4375 | 1346.4375 |
| 7146, previously outside the rising side | 1333.4375 | 1332.4375 | 1346.4375 |

The ordered comparison starts from 137 distinct achieved
full movement states on 7142–7147. It grants horizontal
acceleration and jump choices independently, checks actual
feet before sides and keeps the real camera and timer.
The comparison completes **866,105** ordered probe advances,
with no cap reached. The peak layer has 35,463 states. All
remaining states lose the camera condition by 7155. No
unheld east correction appears. The farthest granted Y128
landing is **X1338.9375** at camera X1216 on 7148, 9.0625
pixels west of the mouth, with +2 saved scroll.

No ordered branch can reach the mouth and preserve the
destination through descent. No exact input continuation or
new emulator replay is needed for these starting states. A
different earlier approach that already holds more camera
separation remains outside the comparison.

[Compact evidence](evidence.json)

```sh
python3 -B experiments/E398-four-two-e071-late-source-stop/late_stop.py screen \
  | diff -u experiments/E398-four-two-e071-late-source-stop/evidence.json -
```
