# E441 · Measure west-side 4-2 lift contacts and recovery

R000 is the full-run reference. E420's nearest west-side lifting
projection starts in the first-strip recovery on 6914 and grants
X928.3125 before a stop on 6978. The actual E130 upper-strip movie
is still X906.9375 on 6978. Determine how far real controller
schedules can close the joint vertical, camera and pace gap.
Look for stored changes of at least 1/16 pixel after the lift.

## Starting states and bounds

Use the pinned E130 `fast-far-floor`, `upper-strip-transfer` and
`earlier-thin-strip` FM2s from power-on. Branch after 6953 on the
fast floor at X890.5625/Y112, and after 6968 on each transfer at
X881.9375/Y112 and X885.4375/Y176, respectively. Use the exact
parent motion, timers, enemy slots and fractional force on those
updates. The pinned fast lift phase is 6892. Preserve controller 2,
opposing controller directions, FM2 commands and all untouched rows.

`LargePlatformCollision` and `ProcLPlatCollisions` first give
shallow downward overlaps to top support. `PlatformSideCollisions`
can instead call `ImpedePlayerMove` near an edge. A west collision
while moving right stops ordinary X movement, moves Mario one pixel
west and starts the 16-update camera hold. The lift has no horizontal
carry. The test distinguishes overlap, top support and actual west
correction using the measured lift and player boxes, collision mask,
speed and timer. It records the date and projected cap position on
7152 independently of the measured recovery.

1. Use the V2 native gameplay harness through 7044, with signed
   position, heights, platform boxes, force and full RAM snapshots.
   Authenticate the pinned parents and compare the restored controls
   to all overlapping original-start RAM samples. Test steady
   Right+B with no A, or one A hold on 6955–6962 (fast floor) or
   6970–6979 (both transfers). Use hold lengths 1, 2, 4, 6, 8, 12,
   16, 20 or 26. Try each jump with or without one Left+B input on
   the preceding update. Permit a separate no-jump fast-floor arm
   with one 2-, 4-, 6- or 8-row Left+B interval beginning on
   6961, 6963, 6965 or 6967. Keep the original suffix after the
   7044 checkpoint. Test at most 524 changed tapes and 65,000 NES
   updates in this arm.
2. Favor a west contact by 6980 at gap 119 or larger before the
   stop, any first live far-shore support after a measured stop, and
   greatest X at 7044 within each integer camera separation. For up
   to two recovered west-side histories, omit Right on the last
   one through eight eligible capped airborne approach updates,
   preserving A and B. `LRAir` skips horizontal friction with no
   horizontal direction. Same-position coasts can vary the force
   that survives the collision. Replay the original history and up
   to 16 changed tapes from their own checked starts through 7044
   in at most 17,000 additional NES updates. Score positive X in
   sixteenths only with a surviving approach and report any loss of
   separation, pace, height or live state.
3. Verify up to two distinct useful histories independently in
   original-start pinned FCEUX. A new 132-gap lead with at least
   X1336.625 projected on 7152 earns an actual source continuation.
   If a recovered full-speed shore path has that projection at camera
   gap 131, observe its unchanged inherited suffix to 7163 for the
   actual position, plant and area-parser state.
   A correct latch before 7161 must preserve 47/0 through descent
   and reach the World 8 pipe on 7710 or earlier. Playable 8-1 and
   the calibrated full-run displayed axe decide timing after that.

Keep all exhaustive output under ignored `local/experiments/E441/`.

## Results

The initial 522 changed movies use 63,447 NES updates. All 122
original-start RAM samples overlapping the restored native controls
agree. The fast-floor comparison yields three early west stops.
The first is on 6969 at pre-correction X929/Y127, gap 112, and
raw 40. All three fall into the pit. The upper-strip comparison
yields zero west stops. The thin-strip comparison yields 60 west
stops, the earliest on 6986 at pre-correction X927.75 and gap 131.
Three thin-strip west stops retain live far-shore support. From
the unchanged thin-strip X916.8125 on 6982, full-speed running
cannot enter the X927–934 side band until 6987. The earliest
changed thin-strip movie makes the stop on 6986, eight updates
after E420's granted stop on 6978.

The strongest surviving west stop uses Left+B on 6978 and A8
starting on 6979. From that history, omit Right on **6985 and 6986**,
keeping B and A. Both tapes make the same west stop on 6987 at
pre-correction X929.1875 and raw 40, with camera X798. The earlier
coasts change the force carried through the correction. They gain
**14/16 pixel** by first far-shore support on 7030 and carry it to
**X1035.875** on 7044 with gap **140** and raw 40. All six phase
changes keep the same live contact and shore. Their signed
frame-7044 gains are +6, +14, +3, −4, +2 and +10 sixteenths.
The winning phase still projects **30.75 pixels short** of
the ordinary source pace. Pinned FCEUX from power-on matches all 65
overlapping RAM samples for the selected [west-coast movie](candidates/lift-west-coast.fm2).

The [fast-shore movie](candidates/lift-fast-shore.fm2) takes the
same thin-strip branch with Left+B on 6969, A6 starting on 6970,
and A released on 7012–7044. The backward-facing airborne
acceleration reaches raw 40 on 6976, four updates earlier than the
control. A 15/16-pixel lead holds from 6979 through the live
bridge. Mario lands on the lift on 6987, reaches live far-shore
support on 7019, and arrives at **X1072.75/Y176/raw40** on 7044.
That endpoint is 6.125 pixels ahead of the cap projection needed
at the source, with **131 integer camera pixels**. The control
falls into the pit. Pinned FCEUX matches all 77 overlapping
native snapshots and follows the original suffix through 7163.
The X1352 plant is active by 7070. Mario loses his pace at the
near pipe and reaches only X1185.5625 with gap 137 on 7152.
On 7160 he remains in live gameplay at X1203.1875 with 47/0.
There is no source latch by 7163. This confirms a new surviving
lift transfer with source-approach pace at 7044 and a separate
wide-camera recovery for later combinations. World 8 and the
full-run finish were outside these trials.

Run the comparison or reproduce the compact report from the local
receipts. Remove `--screen-only` to include the original-start
FCEUX replays and the retained movies.

```sh
experiment=experiments/E441-four-two-west-lift-contact
python3 -B "$experiment/lift_contacts.py" --screen-only
python3 -B "$experiment/lift_contacts.py" | diff -u "$experiment/evidence.json" -
```

[Compact evidence](evidence.json) · [Result rows](results.csv)
