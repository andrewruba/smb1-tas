# E417 · Check later slower first roof supports in 4-2

E311 enters the World 8 pipe on 7711 and starts playable 8-1 on
7933. A correct latch on 7710 can catch playable 8-1 on 7912.
E413 checks slower ordinary supports on 7546. E414 checks the
later dates 7547–7569 at raw speed 40 for both fall signatures.
This comparison adds later first supports with lower speed and
keeps the same stock ground movement through the first east fall.

## Controls and cap line

Use E414's pinned E364 and E132 late supports, the E400 cap line
of X757.0625 on 7546 and 2.5 pixels per update, and E025's X756
west support threshold. Verify E413's fixed-date dry speed-loss
arithmetic and the E411 native and pinned brake evidence. Use
small Mario in the intended room with ordinary stair feet and
no side or actor impulse. Retain the zero and 248 collision
signatures, rightward movement, both facings, and all four-aligned
forces. A hypothetical support must still be reached by earlier
controller inputs before it can earn a movie.

## Independent arithmetic and necessary mask checks

1. Reproduce the 56 E364 zero-signature release states and
   the 416 and 528 E345 248-signature states on 7630 and 7631.
   Use the existing 18-million-update fall cap per cohort.
   At every planned support date, calculate the maximum
   remaining ground displacement separately for every retained
   `(release date, X, raw speed)` pair. Use a backward signed
   speed recurrence built independently of E397's position
   instrument. Allow the stock two-unit speed change, grounded
   cap-to-24 transition and near-idle resets used by the relaxed
   E342 movement proof. Ignore force, blocking roof geometry,
   and facing in this first projection to favor eligibility.
   Keep the maximum displacement and resulting minimum X per
   release pair, starting speed and date, within five million
   signed-speed relaxations. Compare E414's actual necessary
   position masks against this independent upper movement
   bound at each starting date and raw speed. Reproduce its
   eight raw-40 positions per date for zero and 25 for 248.
2. Independently bound the dry motion before the support.
   If raw speed on the foot is `40 − d`, the last update alone
   spends at least `d` units of the cap-line deficit. This
   weaker bound remains available even if the longer last-air
   proof needs a wider scope. For a high-speed last flight
   with at least four motion updates, working backward gives
   `d + max(0,d−2) + max(0,d−4) + max(0,d−6)` minimum loss.
   Check the last-air hypotheses from verified PRG0 movement
   and dry jump code and the retained E411/E412 flights. Use
   the maximum forward recovery of two units per update to
   charge the further speed deficit after landing before the
   compulsory late braking. Count the landing update once.
3. The expected remaining loss before the compulsory release
   tail is at most seven raw-position units in the zero
   signature and 24 in the 248 signature. Check these values
   per release pair and starting date. The f7630 raw-12 tail
   requires 154 units, while the f7631 raw-10 and raw-11 tails
   require at least 184 and 177 units respectively. Before
   applying the exact masks, the tighter last-air projection
   should leave at most 16 X/raw pairs per date at raw 37–39
   in zero and 103 at raw 34–39 in 248. Check that raw speed
   27 or less at a last-jump launch exceeds the spare budget
   once its next two updates are counted before the late tail.
   The running-class initial velocity of −5, first rise force
   40 and subsequent maximum dry gravity 144 require at least
   ten motion updates before normal feet can land, enough for
   the running timer to expire.
   Check the cached-speed and running fields. Check the grounded
   simultaneous Left+Right cap of raw 24 before excluding a
   third facing on arrival. Preserve both simultaneous
   direction pairs in every ground layer.
4. Keep the tighter and weaker eligibility counts separately.
   Explain any difference between the per-pair projection,
   E414's masks and the independent last-air bounds. Retain
   additional possible roots under the one-update loss bound
   when a stricter exclusion lacks a verified stock basis. If
   an unexplained mask discrepancy could prune an otherwise
   eligible continuation, admit its state and use the union
   with the independent relaxed masks through later steering
   layers where needed. Keep any supported extra timer, facing
   or speed class under the same limits. Identify the uncovered
   dates, speeds, positions or motion fields if either arithmetic
   audit or the wider search reaches its cap.

## Bounded joint comparison

1. Use E397's exact movement bitsets and E414's dated origin
   insertion. Add the slower roots for 7547–7569 and keep the
   original E414 full-speed starts in the comparison. Record
   how many slower roots are admitted and how many add states
   beyond ground movement already available that date. Report
   ordinary grants separately from any authenticated observed
   first support. Allow up to one million admitted slower
   roots per signature including discrepancy allowances, 20
   million forward advances for zero and 65 million for 248,
   250,000 states in a layer and 120 seconds per signature.
   Record the completed horizon and any interruption. A cap
   leaves the affected portion open.
2. If a release survives, recover its frame, X, raw speed,
   facing and force with the exact ground and fall inputs.
   Allow at most eight million predecessor checks and 45
   seconds per signature. A surviving hypothetical origin is
   a target for actual staircase inputs. Later confirmation
   would require the exact support, warp control 6 and camera
   X770 before departure, the 7710 World 8 latch, playable
   8-1 and the calibrated original-start axe in pinned FCEUX.
   This comparison uses the existing local traces. Store bulk
   receipts under `local/experiments/E417/`.

The dated bound covers first ordinary Y32 support and continuous
ground steering to its first fall. Earlier room entry, impulses,
renewed roof jumps and later first arrivals are separate.

## Completed audits and release comparison

The independent displacement recurrence checks all 25 release X,
speed and date pairs across all 23 landing dates. It reproduces
the compulsory late braking costs and leaves at most 7 spare
position units for the zero signature and 24 for 248. A separate
reverse position pass agrees with E414's masks at every scanned
date and speed. The independent displacement bound and E414's
position masks also agree on the starting dates. The two audits
use 1,142,778 signed-speed relaxations combined. The full per-pair
displacements are saved locally with a hash in the evidence.

The union keeps the broader one-update allowance for both
signatures. It adds three X/speed pairs per date beyond the
four-update bound in zero and 27 per date in 248. The resulting
raw-speed ranges are 36–39 and 32–39, respectively. The motion
fields and fall signatures match the pinned dry controls. Every
new slower starting state is a grant. The counts below distinguish
admitted slower grants from states they added beyond the ground
paths already present at that frame.

| Signature | Slower pairs per date | Admitted slower grants | Slower states added | Ground moves | Peak states | Completed through | Matches |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Zero | 19 | 55,936 | 15,544 | 7,493,883 | 24,235 | 7630 | 0 |
| 248 | 130 | 382,720 | 86,424 | 42,990,447 | 146,919 | 7631 | 0 |

Both comparisons complete within the arithmetic, root, movement,
width and time caps. No unexplained mask discrepancy or earlier
release remains inside the compared scope. The verified World 8
latch remains on 7711, with playable 8-1 on 7933.

[Evidence](evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E417-four-two-delayed-slower-roof-envelope/delayed_slower.py \
  | diff -u experiments/E417-four-two-delayed-slower-roof-envelope/evidence.json -
```
