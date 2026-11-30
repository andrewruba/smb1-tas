# E344 · Try the isolated 4-2 power-up brick as an earlier camera hold

E311 reaches the correct source pipe on 7161, World 8 on 7711, and
playable 8-1 on 7933. E332’s ordinary zero-scroll approach needs X564.125
and 132 integer camera pixels on 6843. Aim for the correct 47/0 source
pipe on 7160, World 8 on 7710 and playable 8-1 on 7912. Measure the
calibrated axe from the original start before scoring a run gain.

## Starting point and hypothesis

Use E311’s original-start remake on 6756 at the running cap, before the
X448–463 Y144 brick. E137 verifies that this brick blocks the underside
of an earlier 6771 or 6772 launch toward the X480 wall. E317’s exact
comparison stops at that head contact and starts fresh jumps on
6771–6774. E324 tested an earlier X352 camera hold, where the approach
loses too much pace at the deep wall. Here the isolated single-row
X448 brick can supply its own descending foot contact, inward hold or
rebound before the X480 wall. The short open space between the two
faces might retain the offset while exiting onto the shelf.

In the verified game, `DoFootCheck` gives the deep foot path priority
over `DoPlayerSideCheck`. `ImpedePlayerMove` refreshes the camera
timer when it corrects X and stops the player. Underneath the isolated
brick, `PlayerHeadCollision` can initiate its item bounce. Distinguish
the unbumped or bumped block, first stop and any confirmed east
correction in the emulator. Verify loaded tiles and the inherited
movie against E311’s pinned full-RAM archive before interpreting
changes. Keep all commands and controller 2 intact.

## Bounded controller search

Use the native V2 harness with the E311 movie through 6756. Compare
fresh A on 6757–6772 with 1, 4, 7, 9, 11, 14, 18 and 24 updates
of A. Run Right+B outside the other edits. Before launch use the
inherited running facing or Left+B on the preceding available update.
For each of the resulting arcs, compare uninterrupted Right+B and a
brief Left+B pulse during approach or descent, then B-only through
the first contact window. Vary the pulse on launch +4, +7, +10, +13,
+16, or +19, holding it for two updates and coasting four updates after
it. Keep A independent of directions. Deduplicate identical masks
and split at most 1,792 changed trials into groups of at most 512.
Observe navigation through 6800. The ceiling is 110,000 native
advances, including controls and startup.

A stage-one witness needs either a new inward correction at the
isolated X448 brick with sufficient remaining 6843 pace, a rebound
from its Y112 support with a held camera, or a newly earlier deep
X480 state with both plausible pace and camera. Use the generous
ordinary upper bound of two raw speed units per update to 40,
allowing one-pixel corrections whenever stronger. Keep up to four
distinct states ranked by pace and camera, plus any routine
continuation witness. From the selected roots, test fresh A on
the first one to four updates for one, four, seven or eleven
updates with Right+B, B-only, or an initial both-directions row.
Also try sustained Right+B and the inherited suffix. Run through
6843 with at most 200 changed continuations and 65,000 native
advances. A useful changed state or the strongest new contact may
earn one original-start pinned FCEUX replay. An actual earlier
source candidate needs its own 7160 latch and 7912 playable split
verification. Keep bulk results and attempted movies in
`local/experiments/E344/`.

## Approach the same gap from the upper shelf

The lower-route scout never entered the isolated brick's X/Y collision
band while keeping a fresh camera stop. The loaded Y144 ceiling to
the west blocks the early launches from underneath. E128 already
crosses the isolated brick on top at Y112. Its first unsupported
update is 6782 at X463.0625 and its next normal support is 6784 at
X468.0625, with running cap throughout. At walking pace, a delayed
foot in the gap could descend into the invalid landing height at the
X480 face. Test whether this produces an earlier or deeper offset
setup while there is still room to recover to running pace.

Use E128's pinned `upper-shelf-run.fm2` after 6775, with the native
control checked against all corresponding archived RAM. Compare
Left+B and Left+Right+B on 6776–6782 with one to six updates of that
mask, and either no additional braking or one to four further
Left+B updates. Follow with Right+B or a four-update B release.
The A bit stays released for this comparison so the floor gap can
start the fall. Run through 6805 with at most 840 changed histories
and 46,000 native advances including controls. Score actual Y117–127
east and west corrections at the X480 foot, distinct first Y128
supports before the ordinary date, and their joint pace and camera
potential. If a new branch meets the earlier pace projection, reuse
the same 6843 continuation bounds and pin one strongest new witness
from the upper route. A later contact too near to judge by pace also
earns a comparison against the measured ordinary X480 floor.

## Results

The lower approach completes **1,736** changed controller histories
in **103,760** native advances, including controls. None achieves the
targeted foothold or new inward correction. In the loaded map the
continuous Y144 ceiling to the west blocks the tested early rises
from underneath.

The upper route adds **560** changed histories and **30,470**
native advances. Four histories make an inward deep-foot correction
at the X480 face, and three reach Y128 support before the usual
6796 support. The strongest early support reaches X469.25 with
camera X357 on **6790**. The retained
[upper-gap movie](candidates/upper-gap-contact.fm2) reaches
**X469.125/Y120 at camera X357** on **6788** with raw speed zero
and the camera hold refreshed. The pinned power-on replay matches
every byte across 31 native RAM samples.

Four distinct early contacts earn 196 changed restart histories and
four inherited comparisons. The best endpoint by camera separation
then X on 6843 reaches **X560.3125** at running speed with **119**
camera pixels. None of the branches meets both the pace and camera
requirements for the earlier source pipe. The earlier foot and
support are route diagnostics. No new 8-1 timing was measured.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E344-four-two-isolated-brick-hold/hold.py scout
python3 -B experiments/E344-four-two-isolated-brick-hold/upper_gap.py scout
python3 -B experiments/E344-four-two-isolated-brick-hold/upper_gap.py follow
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 -B \
  experiments/E344-four-two-isolated-brick-hold/upper_gap.py pin
python3 -B experiments/E344-four-two-isolated-brick-hold/hold.py report
python3 -B experiments/E344-four-two-isolated-brick-hold/upper_gap.py report
```
