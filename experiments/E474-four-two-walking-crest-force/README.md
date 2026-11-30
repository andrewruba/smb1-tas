# E474 — Retune the walking crest before the gap-132 bridge

R000 is the full-run reference. Start with the E466 early far-shore
movie, whose first strip is the E436 six-coast, earlier-jump
route. The E183 deep-walk, E436 and E466 power-on archives cover
its maintained facing, running direction, and side-contact resets.
E436 coasts on 6919–6924 but leaves the running directions during
the preceding capped A hold unchanged. E466 varies inputs after
6944, where the route's horizontal phase is already fixed.

The original NES `LRAir` takes the no-friction path with no
horizontal buttons. On the walking-class crest, `X_Physics`
uses walking friction 208 and doubles it while Mario faces 3
and moves right. The raw cap 24 discards the speed carry, so
omitting Right during this cap changes the acceleration force
by −416 modulo 256 without reducing X. The order in the actual
upper side clip, negative reversal and eastward corrections
decides whether any of the force residues improves recovery.
`ImpedePlayerMove` writes raw speed zero and the 16-update
camera hold and preserves the acceleration remainder.

## Trial definition

1. Authenticate the original-start E183, E436 and E466 RAM
   archives and reproduce the unmodified E466 movie through
   7054. Its observed crest is raw and cached speed 24 with
   Facing 3 on 6910–6918. Its 6924 stop is X791.9375/Y53,
   camera X680 and force 128. The 6925 reverse step pushes
   into the eastward corrections until the last refresh on
   6932. The 6947 release holds X812.4375 and camera X680.
2. Try one through seven consecutive B+A-only inputs ending
   on 6918, in place of Right+B+A. Keep the existing six
   B-only rows after that, and the remaining E466 rows
   byte-identical. These seven phase changes and the control
   span the eight residues reachable by coasting at this cap.
3. Test the two distinct even recovery dates 6932 and 6934
   surrounding the retained 6933 release, independently on
   the base force and the phase from coasting on 6918 alone.
   Change only one B-only or Right+B field for each date.
   E183 tested 6931, 6933 and 6935 on separate contact roots.
   All other E466 controls stay fixed, including the later edge hop.
4. Bound the comparison to 11 changed tapes and one control
   using pinned original-start FCEUX through 7054. Compare
   the first stop, reversal X and force, the last refreshed
   camera hold, first- and second-strip support, and X on
   6982 at raw 40 and gap at least 132. Track the last
   common shore sample on 7054. A useful result improves
   X in sixteenths or a support date at equal-or-better X
   with the required gap. Keep at most one useful verified
   FM2 and compact evidence. Preserve bulk trace files in
   ignored `local/experiments/E474/`.
5. On the two earlier 6932 recoveries, check the measured
   distance to X812 at their last held update 6946. From
   each measured Y112 support on 6944, use the verified
   ordinary motion recurrence to grant every effective
   grounded no-jump controller mask on 6945 and 6946.
   Verify the two observed steps before computing the dry
   maximum. Limit this calculation to 512 movement pairs
   per root. This bound is conditional on the same 6944
   contact and the last two updates of ordinary dry floor.

### Follow-up after the extra correction

The unchanged-force later recovery makes one extra east correction
on 6933. It reaches X813.375 with camera X680 and timer 1 on
6948. The unchanged 6951 launch uses cache 24 and remains slow.
Test three fixed ways to enter the ordinary running jump class
while keeping this earlier play and the 133-pixel release.

1. Hold Left+Right+B on 6947 as an extra facing update, so
   the existing Right+B on 6948 can use doubled running friction.
2. Shift the 6950 Left+B preparation and 6951 A tap one update
   later, supplying Right+B on 6950.
3. Combine those two changes.

Allow three new original-start FCEUX tapes through 7054. Score
true gap 133 and raw 40 on 6982, retained physical X, and shore
support with the E466 edge input held fixed. A qualifying state
may retain the additional camera pixel with faster running than
the unretimed 133-pixel root. The faster gap-132 parent remains
the same-date horizontal comparator.

The first facing-update replay reaches the bridge at X893.25
and raw 40, then descends to Y177 at X995.75 on 7023. The edge
tap inherited from E466 therefore reaches the far wall too low
on 7024. Allow one additional carry movie of this exact prefix
with the rightward A tap moved from 6987 to 6988. Require its
observed running X and camera to match through 6986 and check
dry shore support, raw 40 and gap 133 through the same horizon.

## Results

The unchanged original-start play matches all 145 assembled archive
samples. The seven coast histories keep every X through the 6924
stop, producing all eight force residues spaced 32 apart. One, three
or six coasts advance the 6925 reversal by 1/16 pixel. Each loses
that lead during the Right+B recovery. The best changed coast with
gap 132 is the five-coast movie, which trails the control by 3/16
pixel on 6982 and 7054.

Right+B on 6932 gains 14/16 pixel on the bridge and shore. The camera
starts moving one frame earlier, leaving a gap of 131. The last held
update is 6946 at X811.375. Granting all 225 effective no-jump input
pairs from its measured 6944 support gives at most X811.4375, still
9/16 short of the next whole camera pixel. The separate one-coast
earlier recovery remains at least 18/16 short in the same bound.

With B alone on 6933, Mario keeps raw speed zero through the side
probe at Y69. The probe moves him from X799.8125 to X800.8125
and refreshes the hold to 16. Keeping Left+Right+B on 6947 gives
the following Right+B its doubled running adder. On the last held
update, **6948**, Mario reaches **X813.4375** at camera X680, raw
25 and timer 1. His X minus camera left is exactly one pixel wider
than on the E466 movie's final held update. The original 6951 tap
again selects the running jump and reaches raw 40 on 6959.

| Pinned continuation | X on 6982 | Bridge raw | Bridge gap | First far-shore support |
|---|---:|---:|---:|---:|
| E466 control | 894.4375 | 40 | 132 | 7023 |
| 6933 B alone | 866.875 | 32 | 133 | 7035 |
| Also extend Left+Right+B to 6947 | 893.25 | 40 | 133 | Falls after the shore wall |
| Also move the edge A tap to 6988 | 893.25 | 40 | 133 | 7024 |

The [retained shore FM2](candidates/gap-133-shore.fm2) moves the
edge tap one update later. The playback matches the facing-only
movie byte for byte in RAM through 6986. Mario reaches X995.75 at
Y173 on 7023 and stands at X998.25/Y176 with camera X865 on 7024.
He reaches X1048.25/camera X915 on 7044 and X1073.25/camera X940
on 7054. He preserves the live 133-pixel gap and full horizontal
speed throughout that bridge-to-shore stretch. At matched frames
the movie trails E466 by **19/16 pixel** of X. The gain is one
camera pixel of setup, and the bridge remains 18.375 position
pixels short of X911.625.

The remaining interval and correct warp require separate source
and timing measurements. The initial observer launches that
timed out wrote no samples. Fresh processes completed the same
controller movies and supplied the verified traces.

```sh
python3 -B experiments/E474-four-two-walking-crest-force/crest.py \
  | diff -u experiments/E474-four-two-walking-crest-force/evidence.json -
```
