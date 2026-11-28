# E179 · Change the upper-row landing phase at the first 4-2 brick strip

R000 finishes at 17,868 displayed frames. E122 reaches the correct source
pipe on 7161, the World 8 pipe on 7711, and playable 8-1 on 7933. An actual
47/0 source entry by 7160 can test the conditional World 8 pipe cutoff
on 7710. Any qualifying route needs actual 8-1 and original-start finish
timing.

## Hypothesis

E178's running approach to the X864 strip still cannot hold the camera
long enough. The earlier stacked X800 formation is a separate route.
E130's 6899 jump contacts the upper row at Y54 on 6915 and transfers to
ground at Y112 on the lower row. Its best last camera hold is X812.625
at camera 681 on 6938, 3/8 pixel short of separation 132. The route
reaches X915.6875 at raw 40 on 6982. E147 varies grounded steering after
the observed lower-row transfers and ties that last-held position.

The upper row occupies Y80–95. `DoFootCheck` can call
`ImpedePlayerMove` on a descending deep sample at Y53–63, refreshing
the side timer. At Y64–71, the side probe at Y+24 can extend that hold.
A different continuous A length can change the first descending foot
height or let Mario reach the top instead. A later or deeper valid
inward response could change the lower-row position or the number of
held updates there. Observe the upper foot, subsequent side contact,
and both camera and motion at the lower row.

## Bounded controller comparison

Replay the exact E130 `early-shelf-ground.fm2` through 6896, grounded
on Y112 at running speed. Compare fresh A on 6897–6902, held once for
8–14 updates. Compare Right+B and Left+B on the update before the
jump when editable. After launch use either continuous Right+B or a
six-update Left, Left, neutral, neutral, Right, neutral sequence with
B. Independently coast with B on zero or one of 6908, 6910, 6912,
6914, keeping the A hold and all source controller 2 inputs and commands.
Earlier than launch, only the named preparation input changes. The
scout has at most 840 schedules plus its restored comparison through
6927, with a ceiling of 32,998 native updates. Observe the first deep
upper-row correction at X788–803, Y53–63, nonnegative vertical speed,
speed zero and side timer 16. Keep at most one candidate from each
exact contact frame, vertical phase and camera group, ranked by
camera-relative X. Recover up to five groups, using at most one from
each contact frame and height while giving preference to larger
relative X and earlier contacts with useful eastward room.

From each selected stop, press Left+B on the first or second update,
then coast with B until a sustained Right+B on relative update 7–10.
Compare no early pulse with one Right+B pulse on relative update 6.
Compare no lower-row boost with four Left+Right+B updates beginning
on stop plus 18, 19 or 20. Compare a one-update running bridge hop
from the lower row on 6944, 6946, or 6948. This is at most 192
changed schedules per group and one restoration check through 6982,
for at most 105,740 total recovery advances.

Record lower-row support, last held-camera position and live X on 6982.
The combined target is 132 integer camera pixels and X911.625 on 6982.
Any route meeting both gets a separate gap and source-pipe test under
the same intended direction and warp destination checks. Replay
representative new movement histories from power-on in pinned FCEUX.
Bulk output stays under ignored `local/experiments/E179/`.

```sh
python3 experiments/E179-four-two-stacked-strip-crest/scout.py check
python3 experiments/E179-four-two-stacked-strip-crest/scout.py scout
python3 experiments/E179-four-two-stacked-strip-crest/scout.py recover
```

## Results

The scout completes 770 changed histories and its restoration comparison.
Forty histories produce an eligible upper-row contact. Another diagnostic
records 252 landings on top of that row. The four recovered contact groups
cover frames 6913–6915 and Y54 or Y61. All 768 changed recoveries reach the
lower row with one restoration comparison for each group.

The [west-camera stop](candidates/west-camera-stop.fm2) reaches
X791.875/Y54 on 6914 with camera 680. It holds the camera one pixel
farther west than E130's 6898 line while giving up only 3/16 pixel of X
at that frame. Six consecutive eastward foot corrections reach
X797.8125/Y63 on 6920. When the feet drop below the row, X is 3/16
pixel short of the X798 required to reach the upper brick with the left
side probe. The next side collision pushes Mario west. The last held
sample is X802.25 with camera 680 on 6937.

The [deeper foot contact](candidates/deeper-foot-contact.fm2) stops at
X788.4375/Y61 with camera 677 on 6913. It gets two eastward foot
corrections to X790.3125/Y62 before the 6916 side response moves west.
Its bridge reaches X906.625/Y112 at raw 40 on 6982 with 119 integer
pixels of separation.

The largest held offset across the recoveries is X813.25 with camera
682 on 6938, matching the E130 replay's 131 integer pixels. Seven
recoveries reach separation 132 or greater on 6982 after a later stop.
The furthest of those reaches X868.5625. Sixty-five reach the
X911.625 forward-position cutoff. None meets both.
Pinned FCEUX 2.8.0 reproduces both new contact histories from power-on,
matching all 148 overlapping full RAM samples. No qualifying source-pipe
entry or new timing was measured. [Compact evidence](evidence.json)

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E179-four-two-stacked-strip-crest/candidates/west-camera-stop.fm2 \
  --out local/experiments/E179/fceux-west-001 --start 6909 --end 6982
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E179-four-two-stacked-strip-crest/candidates/deeper-foot-contact.fm2 \
  --out local/experiments/E179/fceux-deep-001 --start 6909 --end 6982
python3 experiments/E179-four-two-stacked-strip-crest/catalog.py
```
