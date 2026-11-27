# E069 — Test the 1-1 bonus-room double walljump route

## Hypothesis and objective

Parent R000 reaches the 1-1 underground bonus room at 655, enters its exit at
766, returns to the surface at 1048 and starts playable 1-2 at 2486. The
[E047 flag-ending audit](../E047-flag-moving-direction/plan.md) measures
an earlier same-path interval gate at 1816, one frame before R000 sets the
timer. A gain must survive both the surface continuation and the ending. Use
actual 1-2 control with an original-start full-run check for any promotion.

[Asumeh's minimum-contact submission #9437S](https://tasvideos.org/9437S)
describes a route using two left-wall jumps instead of R000's first jump from
the floor and second jump from the coin ledge. The two wall contacts may allow
a higher release with speed left to accelerate across the room. The author
also brakes at the sideways exit to avoid a collision while collecting as
few coins as possible. Separate the changed launch from that category-specific
constraint and measure both the downstream pipe and the 1-2 boundary.

In the measured bonus room, the wall is X0–15. Its right face can interact
with the left foot before the ordinary floor at Y208. The next raised floor
is X64–175 at Y160. Both routes must reach the sideways pipe near X208. The
relevant source is `L_UndergroundArea3`, `PlayerBGCollision`, `LandPlyr`,
`ImpedePlayerMove`, `CheckForJumping`, `SideExitPipeEntry` and
`DisplayIntermediate`. [E028](../E028-transition-discovery/BONUS_ROOM.md)
varied the falling entrance and first ledge jump but used the inherited
suffix after 706. An actual successive walljump is a separate launch.

## Fixed observations

Exactly two original-start replays through 2650, one unchanged official
Asumeh input movie and one unchanged R000 control, each with a 180-second
wall limit. Use the shared pinned FCEUX 2.8.0, NTSC, original PPU and PRG0
ROM. Reuse the unchanged E028 original-start observer, with RAM snapshots
and read-only instruction rows from frames 540–2650. Both movies run from
their own power-on and preserve all controller bits, reset commands and
port settings. There are zero changed inputs in this phase. Retain full
local observations under ignored `local/experiments/E069/`.

The observed first 1-1 control and first bonus control distinguish startup
and pre-bonus differences from the launch itself. Compare first wall or floor
support, fresh jump, sustained travel above the ledge, pipe entry, surface
control, and playable 1-2 both in absolute frames and elapsed from the room
start. An earlier local result or a source-backed alternative contact can
justify a separately defined bounded input trial. The original-start
observer is used here because there are no branches and the decisive
wall contacts require instruction observation.

```sh
python3 experiments/E069-bonus-double-walljump/observe.py --check
python3 experiments/E069-bonus-double-walljump/observe.py donor
python3 experiments/E069-bonus-double-walljump/observe.py baseline
```

Retrieve the existing donor with the official submission's Download button.
The archive and its exact sole FM2 member stay in ignored `local/reference/`.
Their SHA256 pins and those of the observer, source and control are recorded
in `definition.json`. A record gain is unmeasured at definition time.

## Original-start comparison

Both frozen movies start the bonus room at 655 after entering the first pipe
on 564. Asumeh first lands on the ordinary floor at 689, then grounds on the
left wall at 708, X13.9375/Y128, and at 741, X13.9375/Y64. Fresh jumps on 709
and 742 are visible in the post-frame state. The second walljump crosses
above the screen; the later route takes the wide path above the coins.

| Event | R000 | Asumeh |
| --- | ---: | ---: |
| Bonus control | 655 | 655 |
| Side-pipe entry | 766 | 872 |
| Surface control | 1048 | 1154 |
| Flag attachment | 1288 | 1394 |
| Six-interval timer set | 1817 | 1919 |
| Playable 1-2 | 2486 | 2570 |

Even omitting the second walljump and granting instantaneous full rightward
speed from the first retained wall support, Mario needs 73 updates to reach
X195, a generous threshold just left of the earlier observed entrance
sample. That puts the first possible exit at 781, 15 frames late before any
vertical or recovery cost. The existing double-walljump chain is an
established route for avoiding the coins, with no timing gain over R000.

## First-fall wall contact pilot

A distinct route would reach the left wall **during the initial descent**,
before the floor and the donor's first walljump. Earlier support would allow
a fresh jump straight to the coin ledge or toward the exit. Retained E028
full-Left evidence reaches X14.625/Y99 at 670, then collides at Y103 on 671
with speed reset at X14.4375. This is side impedance and never supplies
ground at that sample. The left foot uses X+3, so it needs integer X≤12
to sample the same wall as support. The support also needs a descending
foot sample with Y low nibble below 5. An allowed left history can prepare
a different amount of horizontal speed before its first side overlap.

Branch after R000's 655 and stop every episode at 800. Use Right preparation
for 0–8 updates, followed by neutral for 0, 2 or 4, followed by Left.
Each of the 27 prefixes has one Left-only continuation and 18 jump policies.
The latter switch to Right+B with a fresh A at 672, 674, 678, 682, 686
or 689, hold A for 3, 9 or 18, and continue Right+B through 800. On the
unchanged vertical fall these launches immediately follow Y sample
opportunities around the wall's 16px tile boundaries. The 27 no-jump
policies observe the entire contact window independently of these launches.

This is 513 changed histories, one automatic R000 baseline, and one
restoration control. The native budget is 75,330 updates and up to 12,850
event-context snapshots. Observe left-wall support before frame 689, first
bottom and ledge supports, and actual pipe entry. Any first-fall success is
a setup until carried through a living continuation. A useful entry must
advance past the measured 766 milestone and preserve an earlier comparable
1-2 start to become a record candidate. The pilot does not authorize an
automatic continuation.

```sh
python3 experiments/E069-bonus-double-walljump/pilot.py
python3 scripts/try_inputs_v3.py --config local/experiments/E069/generated/first-fall.json --check
python3 scripts/try_inputs_v3.py --config local/experiments/E069/generated/first-fall.json \
  --out local/experiments/E069/first-fall-001
```

## First-fall result and original-start verification

The native screen completed all 514 logical episodes and the restoration
control. Twenty-six changed histories reach first-fall wall support at 677.
Two short preparations reach it with no A input. The first uses Right on
656, neutral on 657–658, then Left. It grounds at X13.9375/Y128 with speed 0
and cached speed 20. Right+B+A on 678 launches at X14/Y124. This reaches the
same left-wall height 31 frames before the donor's first walljump. No changed
history reaches the ledge or the exit in the measured windows.

For the direct first-fall route, Mario begins the observed launch from
speed 0 with a cache below 25. Without an intermediate support or another
position effect, the airborne cap is raw 24. Grant an increase of two raw
units each update. By 707 the largest X is 50.6875, below the ledge's minimum
52. The first possible crossing is 708, with X at most 52.1875. Grant full
2.5px/update from then onward, ignoring collisions and exit height. On 765
the upper bound is X194.6875. The sideways pipe begins at X208 and the
right-side probe is X+13, requiring X≥195. This excludes an earlier entry
for the observed 677 wall support followed by direct low-cap flight and
a single ledge recovery. A different contact, intermediate support or
displacement is outside the bound.

Replay the selected exact native export from power-on in pinned FCEUX
through 820. The timing probe checks position, game state and the transition
around the accepted 678 jump against the native snapshots in 669–688.
The original R000 inputs then resume after the defined 800 horizon, with
no claimed useful suffix or full-run score.

```sh
python3 scripts/measure_timing.py --limit 820 \
  --movie experiments/E069-bonus-double-walljump/candidates/first-fall-walljump.fm2 \
  --out local/experiments/E069/walljump-fceux-001
```

Pinned FCEUX replayed the exported first-fall route through 820. The 20
comparison frames match 19 native fields each, including the Y128 stop on
677 and rise to Y124 on 678. The unchanged R000 re-observation also matches
42,220 archived values. The selected movie verifies the early wall contact
and jump only. No changed input reached an earlier section or calibrated
finish. Recheck the frozen [compact evidence](evidence.json) with
`python3 experiments/E069-bonus-double-walljump/catalog.py`.
