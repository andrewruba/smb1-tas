# E487 · Check a head bump before the first stacked-brick hold

R000 is the full-run reference. The objective is the earlier
intended 47/0 source by 7160, World 8 by 7710 and playable 8-1
by 7912, verified through the calibrated displayed axe.

E477's dry 6899 and 6900 running starts both end their first
camera hold at X812.75 with camera X681. They need four more
sixteenths before the camera follows. The dry model rejects
a preceding head collision, while E467 screened replayed
head contacts out of its direct lower-brick recovery.

In the stock small-player collision order, the X+8 head
probe reads Y+18 first. A bump on the upper C0 row sets the
vertical speed to zero and substitutes metatile 23 while the
block bounces. The foot probes follow at Y+32. At Y62–63 the
same update may also sample the upper row with a deep foot.
The preceding side probe may block that path. At Y72–77 the
head can hit the brick above while the prior side probe is
outside the row. Test whether either order opens an earlier
floor or a useful different horizontal correction.

## Bounds

1. Authenticate the pinned E218 west-camera movie at
   X748.0625/Y112 with raw 40 and camera X636 on 6896, and
   the 253 E467 native openings. Check the loaded X800 and
   X816 Y80 and Y144 tiles. Identify real upper-brick head
   bumps by the block-buffer update and bounce timer, lower
   support and first post-bump raw-zero camera hold. Use
   the E467 tapes as existing observations.
2. Add uncatalogued running launches on 6899–6903 with
   A held 8–16 updates, preceded by Right+B or Left+B.
   Also test fresh A on 6904–6906 with holds 1, 3, 5 or 7,
   using a one- or two-row Left+Right+B preparation on
   the old shelf so the jump may start from its edge.
   Use Right+B elsewhere. Allow 114 changed histories and
   13,000 native advances in the new opening batch through
   6948. Compare the moment of head and side contact, exact
   X and camera, and the last held offset on the first strip.
   If the walking preparations produce no head contact,
   compare later running-class starts. Mario runs off at
   X765.5625 on 6903. A shorter ordinary brake may leave
   his left foot on the shelf at X764.9375 while retaining
   cached speed at least 25. For takeoffs 6904–6906, apply
   two through five B-only or Left+B updates immediately
   before A, with A held 1, 3, 5, 7 or 9 updates. This
   adds at most 120 histories and 13,500 NES advances.
3. If an upper head yields a new early Y112 support or a
   following first-strip reset, allow at most two distinct
   measured roots. Preserve their input through the bump.
   Change a single Left+B or Left+Right+B on the following
   first, second or fourth update, keep B alone for one or
   two further updates, then resume the moving route to the
   6982 bridge. Maximum 24 changed tapes, 9,200 native
   advances and two original-start FCEUX confirmations.
   Favor real 132 separation and source pace, and retain
   useful qualified fractional gains. Preserve both ports,
   opposing directions and commands. Keep bulk data in
   ignored local/experiments/E487.

## Results

None of the 253 archived E467 openings or the first 114 new
histories bumps the upper row. The 120 later-braked histories
give 15 running-class launches on 6904 and two actual bumps.
Five B-only updates on 6899–6903 leave Mario at **X764.9375**
with Y112 support and raw 36. That is 10/16 pixel west of
the uninterrupted run-off on the same frame. The grounded
running jump is now available one frame later.

| A hold on 6904 | Bump on 6914 | First Y112 support after bump | Last held X on first strip |
| ---: | --- | --- | --- |
| 3 | X792.0625/Y76 at raw 40, no side correction | 6926, X822.0625 at raw 40 | No hold |
| 5 | X791.0625/Y71 at raw 0 and camera X680 | 6928, X794.125 at raw 10 | 6930, X795.5625 at camera X680 |

With A held five updates, Mario bumps the C0 brick and
resolves the west-side stop on the same update. The Y71
foot probe is below the upper row, while the side probe
still sees it. The pinned side and correction hooks both
read metatile `$23` on 6914 and 6915. The next update repeats the west correction
at Y71 and resets the hold again at X790.0625. At Y72 on
6916 the side probe clears the row. Even a favorable raw
speed gain of two units per update starting at that last
measured reset would move 15 pixels during its remaining
15 held updates, reaching X805.0625. The gap-132 target at
that camera is X812.

The 24 changed continuations and the two opening batches
use 35,300 NES advances. The greatest live bridge separation
in the continuations is 119 pixels at X859.125 and raw 15.
No route qualifies for a source carry. Pinned original-start
FCEUX matches all 53 native observations on the
[head-and-side witness](candidates/simultaneous-head-and-side.fm2).
The FM2 preserves the confirmed contact order for later
comparison. It carries no split or full-run timing gain.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E487-four-two-first-strip-head-contact
python3 -B "$experiment/heads.py" | diff -u "$experiment/evidence.json" -
```
