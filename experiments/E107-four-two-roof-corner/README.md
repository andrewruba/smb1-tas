# E107 — Change the descent through the right corner of the 4-2 warp roof

R000 is the parent record at 17,868 displayed frames. Use E017's
[retimed warp movie](../E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2).
Its World 8 pipe entry is 7714 and playable 8-1 is 7933. Entry by
7710 is the conditional gate for 8-1 on 7912. Compare actual
playable 8-1 and use the calibrated displayed finish and ending
from power-on in pinned FCEUX for any record promotion.

The roof ends at X959. Small Mario's feet sample X+3/X+12 at Y+32.
A left foot at X≤956 during descent overlaps the roof in Y32–47.
The ground snap applies when Y's low nibble is below 5. Other
descending samples can clear horizontal speed and correct X based
on the current movement direction. The west side probe uses
X+2/Y+24 and still intersects the roof down to Y55. The right wall
of the shaft begins at X992. These facts follow the
[E025 map](../E025-next-route-tests/roof/README.md), `DoFootCheck`,
`ImpedePlayerMove`, `JumpSwimSub` and the collision adders in the
verified PRG0 source.

E078 and E094 fix the main leftward brake and jump pattern after
varying the launch, run-off and acceleration remainder. E094's
best landing is X937.75/Y128 on 7661, 2.3125 pixels short at
the 7710 deadline even with instant full left speed. Try
interleaving direction changes and falling or rising states
around Y37–55. A temporary foot contact, a shorter outward
excursion, or different movement direction on a correction could
bring the first useful support farther left. These remain input
hypotheses until observed.

## Bounded controller search

Replay the exact E017 retimed movie through 7612, earlier than
the usual roof brake. Mario is X917.0625/Y32 at raw speed 40,
force 192, camera 770 and warp control 6. Test all 32 masks
formed from Right, Left, A, B and Down on each next update
through 7666. Preserve original reset and controller 2.
Use the unmodified original NTSC PRG0 game in native nesl.

Keep at most 288 states per update. Reserve up to 24 states
per phase for fast, slow and leftward roof movement, rising
and descending arcs above the lip, shallow foot contacts,
side contacts, east-wall sequences, clear drops, and lower
ground. The worker uses phase-specific position and velocity
scores, then fills the remaining width by score. It keeps
only one state per selected movement bucket and protects
the exact inherited path every update. Full RAM equality is
a pruning heuristic rather than a claim of complete emulator
state equivalence. Every child restores a full savestate.
The ordinary bounded harness runs fixed histories, so a local
worker is used for adaptive selection. The maximum is 497,664
one-update branches, plus a direct and a restored parent control.

Record the best leftward clearance, any observed leftward
correction on the corner, and the best lower ground each
frame. The ordinary optimistic landing requirement is
`X - 2.5 * (7710 - frame) <= 812.9375`. Retain selected native
exports and verify decisive observations in FCEUX. A support
that passes the necessary position bound earns a separate
continuation through the actual World 8 pipe. A distinct new
displacement can also justify a finite follow-up.

```sh
python3 experiments/E107-four-two-roof-corner/search.py --check
python3 experiments/E107-four-two-roof-corner/search.py
```

Large observations stay under `local/experiments/E107/`.

## Result

The search completed 473,760 controller branches and matched all 54
restored parent observations. It counted 3,584 leftward clearance states,
648 first lower supports and zero states meeting the westward correction
marker. The earliest leftward clearance matched E017 on 7644 at
X957.5625/Y56 with raw speed −7. It was one frame later than E094.
The E094 path changes four inputs before the fixed E107 branch,
so this search does not cover its starting force phase.

The [closest landing](candidates/right-pipe-landing.fm2) reached
X935.5625/Y128 on 7662 at raw speed −24. It matched E017's position,
speed and landing frame with a different fractional acceleration byte
(128 instead of 0). At immediate full leftward speed, its projected
position on 7710 is X815.5625, 2.625 pixels east of the threshold.
No first support met the position test, so this run did not advance
any path to a World 8 pipe or playable 8-1 timing trial.

A different [corner descent](candidates/corner-descent.fm2) reached
X957/Y37 at raw speed −1 on 7655. For the next four updates it stayed
against the roof side with raw speed +1 and the side collision bit
clear. It resumed leftward motion on 7660 at X957.1875/Y58 with raw
speed −1. This was 16 updates later than the inherited clearance.

Pinned FCEUX 2.8.0 replayed both movies from power-on through 7666
and matched 429 values from 39 native observations, including
both reported branches. [Compact evidence](evidence.json)

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E017-acceleration-physics/physics/trace.py \
  --movie experiments/E107-four-two-roof-corner/candidates/corner-descent.fm2 \
  --out local/experiments/E107/fceux-corner-001 --start 7612 --end 7666
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E017-acceleration-physics/physics/trace.py \
  --movie experiments/E107-four-two-roof-corner/candidates/right-pipe-landing.fm2 \
  --out local/experiments/E107/fceux-support-001 --start 7612 --end 7666
python3 experiments/E107-four-two-roof-corner/catalog.py
```
