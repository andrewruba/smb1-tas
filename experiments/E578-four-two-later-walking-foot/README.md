# E578 · Delay the walking launch for a different stacked-brick footing

R000 is the displayed-axe reference. E571's
original-start witness gains one sixteenth on the
6933 side correction but reaches only X812.875
while camera X680 is still held. Its lower-brick
dry approach is two sixteenths short of gap 133.
The 6902 walking launch fixes its first dry
foot timing. E531 changes the duration of that
launch. E527 tests an earlier 6901 walking
launch. E487 tests a later running-class launch.

An extra grounded update before a walking launch
can hold the raw walking pace and shift the
contact height at the same X. In stock PRG0,
the fresh A branch uses the actual grounded state
and cached speed. The foot check precedes the
side check. A descending foot with vertical
nibble below five can land, while a deeper
foot can stop horizontal movement and hold the
camera. A different contact height may retime
the first reverse and the last east correction.

## Bounds

1. Authenticate the original-start E479 control
   and E571 one-sixteenth witness with their
   read-only local traces. Use their actual
   grounded 6901 movement phases. On 6902 use
   Left+Right+B or B alone as an extra walking
   update, then start fresh Right+B+A on 6903.
   Compare 15–19 total A updates. Keep the
   existing forward control through 6918 except
   for the A schedule, including the seed's cap
   coasts. Follow B alone (plus scheduled A)
   through 6944 to observe the first stopped
   contact and height at the upper exit. Allow
   20 changed native movies and 17,500 advances
   across both restored prefixes.
2. Keep up to six distinct actual raw-zero west
   contacts on 6922–6927 at X790.5 or farther
   east and camera at most 681. Preserve the
   earlier tape. Use Left+B once after the stop,
   then B alone until resuming Right+B on the
   native descent's first Y72-or-lower-on-screen
   update or its immediate neighbors. Keep the
   E479 ground controls, with its 6942–6947
   Left+Right+B on applicable dates and movement
   through 6964. Allow 18 changed movies and
   10,000 advances with one restored control
   against the common input prefix. Compare
   the actual lower support, last held X/camera,
   and X at raw 40 on 6964. Rank a gap of at
   least 133 first.
3. Apply E571's verified four-update dry bound
   to actual Y112/camera X680 roots with the
   same 6944 hold. An alternate lower footing
   with a genuine retained fraction or new
   hold earns one original-start FCEUX
   verification. If none improves, one genuine
   distinct first contact may be verified as a
   diagnostic. A quicker gap-133 cap result
   earns up to three neighboring taps with the
   existing lift route through 7054. A new
   shore before source may use the known
   47/0 continuation. Compare World 8 by
   7710, playable 8-1 by 7912 and calibrated
   displayed axe before scoring a frame rule.

Keep both ports, commands and opposing directions.
Bulk observations go under ignored
`local/experiments/E578/`.

### Move the later arc one walking update west

All twenty initial recipes cross integer X787
while the side probe still sees Y80 brick. They
stop at camera X676 on 6921. Restore the walking
cap before that check while taking 24, 25 or 26
sixteenths out of the preceding approach. Each
of those offsets keeps the foot west of the
earlier side contact and tests the next descent
against the unmodified X800 brick.

Use the two actual 6903 A17 Left+Right+B openings.
Match their dry horizontal recurrence through
6920. Model one to five consecutive Left+B or
B-only updates beginning on 6910–6917 and ending
by 6918. Otherwise use the inherited directions
or hold Right+B through 6918. Keep at most two
recipes per requested offset, preferring different
force or approach origins at raw 24 on 6921. Test
those six recipes with A16–19. Allow 24 changed
movies, 9,200 native advances and 12,000 movement
checks. Include this batch in the original shared
allowance of six restart roots, 18 restarts and
one independent original-start verification.

The A17 restart gives actual Y112 support at
camera X680 and timer five on 6945. Use the
same four-update grounded recurrence on those
later floor phases as well. Permit every
effective grounded mask without A and retain
nonnegative movement. Limit this bound to
100,000 movement checks through 6949.

## Results

The 20 unbraked launches take their first side
stop on 6921 at X787.1875–787.4375 and camera
X676. None qualifies for a restart. The offset
comparison matches 22 observed movement updates
and uses 3,264 calculations. Left+B on
**6911–6914** with Right+B afterward restores
raw 24 and removes exactly **24/16 pixel**.
This is the only requested offset that the
bounded preparations reach at the walking cap.
All four native A holds produce X786.9375/Y56
on 6921, clear of the earlier stop.

A16 stops on 6924 at X790.4375 with camera
X679. A17 moves the west correction one update
later to X791.9375/Y53 and camera X680 on 6925.
A18 and A19 stand on the upper bricks at
X794.4375/Y48 on 6926, with camera X682 and no
held interval. Only A17 qualifies for the
bounded lower-strip restart.

| A17 checkpoint | X | Y | Camera | Side timer |
| --- | ---: | ---: | ---: | ---: |
| West stop, 6925 | 791.9375 | 53 | 680 | 16 |
| Final inward correction, 6934 | 800.875 | 69 | 680 | 16 |
| Lower support, 6945 | 807.375 | 112 | 680 | 5 |
| Last held update, 6949 | 812.75 | 112 | 680 | 1 |

The later correction keeps the same X as E571
one update later. The best actual held line
falls **4/16 pixel short** of X813. The
four-update dry recurrence matches eight native
samples and takes 3,780 movement checks from
the two actual timer-five roots. Its maximum
also reaches X812.75. None of the three A17
restarts has both gap 133 and capped speed for
a shore continuation.

The four native batches use 29,335 advances
for 27 changed movies and their controls.
Original-start FCEUX matches all 78 samples
of the later correction and lower footing
through 6964. Its FM2 and original-start trace
are under ignored `local/experiments/E578/`.
No shore, source-entry or frame-rule gain.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E578-four-two-later-walking-foot
python3 -B "$experiment/foot.py" | diff -u "$experiment/evidence.json" -
```
