# E498 · Reverse the first 4-2 source deep-foot correction

R000 is the timing reference. E494's original-start A17
movie first stops at X1332.4375/Y137 on 7145, with camera
X1211 and the right collision bit clear. Right+B on the
next two updates repeats the west correction. E495 removes
the dangerous source plant without changing running X.

`DoFootCheck` chooses the deep correction from the signed
movement direction. Left could turn the first repeated deep
foot into a one-pixel east push while leaving the camera held.
That push may place the next probe on an interior Y144
support. A fresh jump from such support would still need to
return to the Y128 source lip by 7160. The existing isolated
west-stop bound allows no second or opposite correction.

## Bounds

1. Authenticate the E494 and E495 original-start movies and
   native replay receipts. Confirm E495 retains the vine and
   lacks the source Piranha. From E495's real Y112 7096 footing,
   replace the A20 tall jump on 7097 with A17. Verify the same
   actual 7145 deep-foot stop, movement force, tile rows and
   all camera/position fields. Retain the E494 comparison if
   the measured plant-free candidate differs.
2. Start after the actual 7145 west correction. Check each
   three-update sequence through 7148 from Right+B, Left+B,
   Left+Right+B, B only and neutral. Use Right+B elsewhere
   through 7163. Compare at most 125 histories and 9,600
   native moves. Track the first real east correction and any
   interior Y144 support. Grants of a known jump from a
   non-ground state do not count as support.
3. From up to four farthest actual safe Y144 supports, try
   a fresh A on one or two following updates, each held for
   1, 2, 3, 6 or 12 updates, with Right+B or Left+B on the
   launch update. Allow at most 80 changed histories and
   10,000 additional native moves. Preserve the actual support
   setup. Compare camera, pace and shallow Y128 across the
   remaining horizon, with one separately pinned useful state.
4. If a live shallow mouth holds 47/0 with camera X1216 or
   earlier, check effective Down by 7160, actual World 8
   pipe by 7710, playable 8-1 by 7912 and the calibrated
   original-start displayed axe. Preserve controller 2,
   commands and simultaneous directions. Keep bulk output
   under ignored `local/experiments/E498/`.
5. From the actual zero-speed 7145 stop, calculate a generous
   position bound that allows two raw speed units per update
   through cap and an unconstrained one-pixel east correction
   with zero-speed reset on every preterminal update. A terminal
   foot must reach the mouth before a side correction. Compare
   this bound with the best actual interior support and relaunch,
   and record the fraction a future origin would need to gain.

## Results

The plant-free A17 replay reproduces all 19 checked movement
and destination fields and the source terrain at the 7145
contact. Among 125 short steering histories, 50 reverse the
next correction to the east. Left+B on 7146 moves one
sixteenth west before the one-pixel correction and finishes
at **X1333.375/Y141**, up 15/16 from the first stop and
31/16 ahead of uninterrupted Right+B. Camera stays X1211.

The next ordered foot test can ground Mario inside the pipe
on Y144. The best measured 7147 support is X1332.5 after
the side probe pushes west again. Of 14 distinct tested
interior phases, four earn 80 rehop comparisons. Fresh
Left+B+A on 7149 followed by Right+B+A through 7154 reaches
**X1336.9375/Y108/raw 15** on 7160, with camera X1211.
The [original-start FCEUX movie](candidates/deep-foot-return.fm2)
matches all 19 native samples and preserves 47/0. None of the
rehops reaches a shallow mouth by the deadline. Including the
plant-free contact check, all batches use 25,349 native moves.

Even allowing unlimited preterminal east corrections of one
pixel or two raw speed units of acceleration per update, the
actual 7145 origin at X1332.4375 reaches at most X1347.4375
before the terminal foot on 7160. A same-date origin needs
at least **9/16 additional pixel** to pass that generous
screen. It would still need real terrain, support and input
timing to realize the movement.

[Compact evidence](evidence.json)

```sh
set -o pipefail
python3 -B experiments/E498-four-two-source-deep-foot-return/return.py \
  | diff -u experiments/E498-four-two-source-deep-foot-return/evidence.json -
```
