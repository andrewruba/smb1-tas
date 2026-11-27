# E123 · Build speed on the 4-2 warp-room floor

R000 remains the record at 17,868 displayed frames. The pinned
[E122 full movie](../E122-four-two-facing-clip-exit/candidates/world-eight-7711.fm2)
starts the warp room on 7236, enters the World 8 pipe on 7711,
and starts playable 8-1 on 7933. Test a different opening of the
warp room for a faster approach to the stairs and roof. World 8
pipe entry by 7710 warrants measuring the actual 8-1 split from
power-on. Only an earlier calibrated displayed finish completes
the timing objective.

## Opening hypothesis

E122 is playable at X24/Y176 on 7236 with raw speed and force zero,
facing right and no movement direction. It uses Left+Right first
and takes off on 7238 at raw speed 2. Its first landing is 7258
at X42/Y176, raw 24 and facing both ways. Right+B on 7259 crosses
the running threshold to raw 26. Left on 7260 sets the opposite
facing, and the next jump reaches raw speed 40 on 7268 at X62.0625.
The last flat check before the terrain jump is 7300 at X142.0625.

In `GetPlayerMovement`, `X_Physics` and `ImposeFriction`, the
both-directions facing can double the acceleration without
forcing an initial jump. Holding the ground across the first air
landing may bring the running threshold one update earlier.
Grounded Right+B can also use the doubled friction after a
Left+Right preparation, with the next grounded input able to
reset the facing. The same-start ordinary horizontal model
places a 1.25-pixel ceiling on the 7268 improvement. A lead of
that size may cross an integer threshold in later roof geometry.

## Fixed opening scout

Replay the stock E122 movie through 7236. For 12–22 updates,
use Left+Right+B throughout, alternate it with Right+B, or
alternate on the final six updates only. Follow with one or two
Right+B updates, one Left or Left+B update, then Right+B+A for
6, 9 or 14 updates. Fill the remaining scout interval with
Right+B. End on 7302. The 396 parameter combinations give 366
distinct changed movies. Include the unchanged parent and one
restoration replay, bounded by 31,524 total advances. Record the first full-speed update, the
last grounded state at 7300, and actual horizontal movement.
Only controller 1 direction and jump masks change.

A faster grounded approach earns a continuation across the
climb with the terrain inputs copied at their original timing
or one to two updates earlier. Score the attainable roof turn
and actual World 8 transition. Preserve exhaustive output under
`local/experiments/E123/`.

```sh
python3 experiments/E123-warp-room-ground-start/scout.py --check
python3 experiments/E123-warp-room-ground-start/scout.py
```

## Earlier terrain jump after the first gap

All 366 changed opening movies and the restoration check
completed. The repeated grounded Left+Right masks repeatedly
meet the `OnGroundStateSub` low-speed reset. None of the tested
starts reaches raw 40 through 7290. The furthest changed
full-speed floor at 7300 is X96.875 versus the parent at
X142.0625. The inspected floor tiles also contain a real gap
at X64–79, so the parent hop crosses a terrain requirement.

Keep the original route through its cap on 7268. From
7271–7275 forward, release A and use Right+B until the
next terrain jump. Start the parent terrain inputs from 7301
at their original timing or one to four updates earlier.
Keep that phase through live 7326, 7597 or 7714, then use the
original timing again. A shorter gap hop may move the later
terrain jump earlier while retaining raw 40. Measure the actual
landing, World 8 pipe entry and playable 8-1 split through 7940.
The 75 parameter combinations give 65 distinct changed movies.
Add three neutral-coast counterparts with A released on 7274
and the terrain jump on 7299. The source model gives the
neutral witness floor contact on 7298 and first raised support
on 7316. The combined test has at most 54,308 frame advances
with both parent controls.

```sh
python3 experiments/E123-warp-room-ground-start/terrain.py
```

## Verified result

All 68 changed terrain movies and the restoration check
completed. A shorter hop reaches the flat floor on 7294, six
updates earlier. Twenty-four changed histories reach the
first raised floor on 7316, two updates earlier.

The [neutral witness](candidates/earlier-high-floor.fm2)
lands on the flat floor at X137.0625 on 7298, then launches
on 7299 and reaches the raised floor at X182.0625/Y112 on
7316. It rejoins the normal route at full speed and reaches
the same warp trigger on 7596 at X882.0625. It is the only
changed history to enter the World 8 pipe and start 8-1 this
batch. Pinned FCEUX confirms entry on 7711 and playable 8-1
on 7933. The earlier footing is available for another jump
setup. This use of it yields the same transition timing.

The [compact evidence](evidence.json) checks both native
batches and compares the selected original-start FCEUX
replay against the native trace.

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E123-warp-room-ground-start/candidates/earlier-high-floor.fm2 \
  --out local/experiments/E123/fceux-earlier-high-floor-001 --start 7268 --end 7940
python3 experiments/E123-warp-room-ground-start/catalog.py
```
