# E511 · Check an extra camera pixel at the running 4-2 pipe edges

R000 is the full-run benchmark. E481 carries gap 131 into 4-2's
last pipe. E500 carries gap 123 with greater running pace. E485
relaunches at raw 40 from E481's ordinary Y128 near-pipe top.
E409 studies a grounded Y144 restart after a stop. Test whether
a fresh, lower ascent from the near top can brush a pipe side
and keep the full-speed step while gaining a camera pixel.

## Bounds

1. Authenticate the original-start E481 and E500 traces, the E485
   short near-jump archive, and the verified local PRG0 source.
   Check the near-pipe floor, the intervening ledge and the tall
   pipe body. Read `MovePlayerHorizontally`, `ScrollHandler`,
   `DoFootCheck`, and both branches of `ImpedePlayerMove`.
   Classify a side-bit change at nonzero speed separately from
   a position correction. The moving-away side branch can clear
   a collision bit without setting a timer or changing X. Normal
   horizontal scrolling takes the full positive integer step
   at the inherited separation, and the terrain correction only
   runs afterward. For any actual first stop through 7118, grant
   the cap step and an additional eastward pixel at contact, then
   E501's doubled-force and repeated-correction allowance to
   7160. Derive this pace screen separately for both cap lines.
2. Read E485's already measured near contacts from E481. Separately
   start from E500's trace on 7052 and compare fresh Right+B+A on
   7053–7056 held for 9–22 updates. Use Right+B otherwise through
   7090. Check complete native restoration and require live Y128
   support on X1137–1181 at exact cap X and raw 40. A fresh launch
   must follow an actual supported sample with A released. Select
   up to three distinct dates per root, favoring the last real
   opportunity at the east edge and different support dates.
3. At each selected date hold A for 7–16 updates and compare
   Right+B, B-only coasts for one or three updates starting at
   launch, or Left+B on the launch update. Keep the A hold
   independent of the direction mask. Use Right+B after the
   short pulse. Compare all 240 or fewer tapes through 7120.
   Track actual cap X, grounded tall support, nonreset side
   brushes, real resets and integer camera gap. Keep any cap
   route that gains a pixel and clears the X1256 plant. At most
   45,000 native moves across the initial and edge batches.
4. A distinct useful support or camera gain earns one original-
   start FCEUX replay and selected FM2. A safe 47/0 source mouth
   by 7160 earns a Down replay, World 8 by 7710, playable 8-1
   by 7912 and calibrated displayed axe. The early pipe screen
   covers ordinary terrain and supported launches. Separate
   locomotion from actors or scroll-lock state is outside the
   pace model. Preserve commands, opposing directions and both
   controllers outside the defined edits. Bulk output stays
   under ignored `local/experiments/E511/`.

### Clear the plant from the newly measured tall footing

The first screen finds a new E500 tall-pipe support on 7106 at
X1236.375/Y64, raw 40 and gap 123. This is four updates earlier
than E485's corresponding wider approach, at a different plant
phase. Select one capped support history per date through 7110,
keeping at most the earliest four dates. Require a released A bit.
On the following update hold Right+B+A for 1, 2, 3, 4, 6 or 8
updates, then Right+B through 7163. Allow 24 changed movies and
at most 10,000 additional native advances. Track live cap at the
plant, the best actual 47/0 position and the real shallow source
foot. Verify the leading useful geometry from power-on even if it
does not improve camera separation or source timing.

## Results

The E485 archive provides 24 valid near-pipe support samples.
The 56 new E500 jumps provide five, including live support
at X1178.875/Y128 on 7083. The 200 real rehop schedules from
both cohorts preserve the full horizontal step and camera scroll
on all 7,414 matching capped updates. There are no nonreset side
brushes at cap and no extra camera pixels. The branches that
do set a fresh side timer stop raw speed. Even granting the cap
step plus a free eastward pixel at the first early reset, then
favorable repeat corrections, the best 7160 positions are
X1337.4375 from E481 and X1346.25 from E500. Both fall short of
the X1348 mouth.

The [pinned E500 alternate ascent](candidates/early-tall-rehop.fm2)
uses A17 on 7053, fresh A14 on 7084, then A2 on 7107. It reaches
**X1236.375/Y64 at raw 40 on 7106**, four updates before the
corresponding E485 footing. It clears the tall-pipe plant on its
new jump, and remains on E500's exact cap line and gap 123 through
7163. Original-start FCEUX matches all 46 sampled native states.

Eleven of the 24 third-jump variants reach shallow Y128 at raw 40
on 7147. The best safe X remains **1338.875**, camera 1215 and
destination 47/0, 9.125 pixels short of the mouth. The selected
movie still switches to 66/8 on 7148. There is no eligible earlier
Down entry or playable 8-1 split. The changed batches complete
46,807 native advances including the restored controls.

```sh
experiment=experiments/E511-four-two-running-pipe-edge
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie "$experiment/candidates/early-tall-rehop.fm2" \
  --out local/experiments/E511/fceux-early-tall-rehop --start 7052 --end 7163
set -o pipefail
python3 -B "$experiment/edge.py" --pin | diff -u "$experiment/evidence.json" -
```

[Compact evidence](evidence.json) · [Result rows](results.csv)
