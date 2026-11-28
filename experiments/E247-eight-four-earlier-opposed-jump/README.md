# E247 · Prepare the 8-4 turnaround early enough for an opposed-facing return

R000 enters the water pipe on 16549, reaches playable water on
16719 and finishes on the displayed axe at 17,868. Verify any
16548 or earlier entry through playable water and the calibrated
original-start finish.

E246 tests independent steering from the loaded late turn and
finds no earlier pipe entry. The faster westward acceleration
needs the player to start the main return jump facing against
his westward movement. E241 reaches grounded X3441.9375 at raw
−24 on 16531. Left+B gives a running cache on 16532 but faces
left, so adding a facing update delays the jump too far.
E245 changes only one preparation update before each hop.

The earlier setup to chase is water loaded and Y128 ground on
16530, with leftward running preparation available. In particular,
X3444.5–3444.9375 at raw/cache −24 and force 32, facing 3 and
moving left, would allow the measured R000 jump one update early.
Run Left+B on 16531 and Right on 16532 before that jump. The
ordinary shifted arc is still east of the pipe on 16541 and
clears above its side on 16542. At long-jump takeoff on 16533
the margin is small enough to care about force and subpixel X.
Treat the stated target as a hypothesis until the full path
survives in the game.

## Independent preparation and takeoff steering

Use the exact E241 stock small Mario approach through 16501
at X3447.9375/Y128, raw/cache +23, force 252 and camera X3335.
Test fresh A on 16509 or 16510, held for one update. Before the
launch independently use all eight Left, Right and B masks.
Test all four horizontal masks in air, including on launch.
Only launch from cached speed below 16, where the low jump
lands 20 updates later, as verified on the parent. If the first
floor is on 16529, test all ground masks on 16530. Check
ground and air arithmetic and scroll against the pinned E241
route. The open floor at X3426 and farther east makes this a
local controller movement comparison. Camera X3345 is sufficient
to select water on this path and is a required model checkpoint.
Confirm actual selection and the ground state in the native game.

Deduplicate exact X and motion at each update, retaining the
greatest camera progress until selection. Use a generous westward
speed bound to discard paths that cannot reach X3452 by 16530.
Allow up to 20 million modeled movements and 400,000 active
states per launch arm. Report any partial group separately.
For each loaded final state, calculate the one-update-shifted
R000 return using E246's checked collision step through 16548.
Prioritize an actual predicted latch, then running-cache and
westward floor diagnostics. Replay up to eight different
leaders per launch in the bounded native game through 16725,
including the same shifted return. Pin the best actual entry
or distinctive earlier floor from power-on in FCEUX.

```sh
python3 -B experiments/E247-eight-four-earlier-opposed-jump/prepare.py check
python3 -B experiments/E247-eight-four-earlier-opposed-jump/prepare.py screen
python3 -B experiments/E247-eight-four-earlier-opposed-jump/prepare.py replay
```

Detailed intermediate data stay under `local/experiments/E247/`.
