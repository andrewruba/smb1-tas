# E395 · Recheck actual early source-mouth states across 4-2 route archives

R000 is the parent. E311 enters the intended 47/0 source pipe on
7161 and the World 8 pipe on 7711. Aim for a correct source entry
by 7160, World 8 by 7710, playable 8-1 by 7912 and the calibrated
original-start displayed axe. E260 actually latches on 7160 with
47/0 and saved scroll +1, then loads the later 66/8 room. E332
rules out zero-scroll entry from its capped starts. E351 checks
eight fast-release roots. The other achieved late approaches may
contain a different raw speed, fraction or camera hold on the
actual Down input date.

## Bounded comparison

1. Read full-RAM archives from three E077 source-pipe batches,
   E128's camera, late and vine transfers and three selected
   FCEUX source movies, the four E260 FCEUX controls and early
   entries, E288's remake and wide transfers, both E289 FCEUX
   brakes, E311's pinned remake, E320's three entry batches and
   both pinned releases, and the E327 native release. Use at most
   26 files, 600 MiB of trace data and 250,000 selected rows. Verify
   complete receipts, ROM and trace hashes and retain the source
   movie provenance. Only count actual latches with a preceding
   playable source row. Follow the destination through the last
   archived descent sample. Count incomplete windows separately.
2. On every observed live source row on 7156–7159, admit an
   independent Down input on the next row if a raw-40 step can
   reach either side of the physical X1348–1356 mouth. Reuse
   the E333/E129 exact input filtering, friction and fixed-point
   X update, granting every legal pipe foot height. Test all
   combinations of A, B, Left, Right and Up with Down, including
   simultaneous directions. Verify the movement and whole-pixel
   scroll against the E260 controls including their actual 7160
   and 7161 latches. Record the strongest available pre-entry pose
   by date and native route family even when it misses the screen.
3. Read `ScrollHandler`, `VerticalPipeEntry`, `HandlePipeEntry`
   and source top geometry. The normal pipe support snaps Y128
   before the side checks, whose Y152 row is empty at the mouth.
   Thus it creates no new wall hold. Score the current camera,
   exact saved whole-pixel movement and remaining side timer.
   Preserve ordinary scroll-safe cases and separately catalog
   those which need a parser stall or new scroll lock. Existing
   active platform motion, ScrollLock, a different source tile
   layout or an unknown state is a separate result. A fully
   observed earlier 47/0 descent or a new scroll-safe terminal
   input earns at most four local controller replays through
   7245 and one pinned FCEUX timing continuation. Original
   commands and both controller ports remain intact outside the
   explicit controller 1 edits. Keep bulk evidence under ignored
   `local/experiments/E395/`.

The archived comparison only scores the explicitly named inputs
and available frame windows. It does not combine unmatched input
and state histories across route families.

## Result

The 26 authenticated archives yield 100,363 samples from 3,872
trace episodes in the selected window. They contain 382 source
latches by 7160 with a preceding playable sample. All 382 reach
destination 66/8 in the observed window. Of these, 370 already
have 66/8 at the latch. The other 12 begin with 47/0 and change
during descent, including both pinned E260 entries on 7160.
The later destination is already observed in all 377 cases
whose traces end before the full 48-update descent completes.

All 89 near-mouth playable poses with destination 47/0 fit the
terminal movement model. The 2,848 Down masks give 1,376 mouth
positions by 7160 with pipe foot height granted. Of these, 1,312
save positive whole-pixel movement and cross the camera limit
within the descent model. The remaining 64 save zero and all
already have camera X1217. No tested terminal input both reaches
the mouth and holds camera X1216 or earlier.

| Pose frame | Farthest X with destination 47/0 and camera no greater than X1216 | Archive |
| ---: | ---: | --- |
| 7156 | 1347.4375 | E128 vine transfer |
| 7157 | 1347.5625 | E128 vine transfer |
| 7158 | 1347.5625 | E128 vine transfer |
| 7159 | 1347.0625 | E260, E288 and E311 |

The terminal movement calculation reproduces X, raw speed,
saved scroll and camera at all four pinned E260 latches. Both
early replays save +1 and finish descent at 66/8. Both late
controls save zero at X1216 and retain 47/0. The comparison
produces no candidate for a new controller replay. It covers
one input update from the archived poses with ordinary dry
scrolling. Earlier input changes and new ways to stall the
destination remain outside this check.

[Compact evidence](evidence.json)

```sh
python3 -B experiments/E395-four-two-early-source-archive-check/archive.py \
  | diff -u experiments/E395-four-two-early-source-archive-check/evidence.json -
```
