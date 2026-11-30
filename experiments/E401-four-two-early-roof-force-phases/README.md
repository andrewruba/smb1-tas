# E401 · Compare acceleration phases at the earliest 4-2 roof support

E311 takes the World 8 pipe on 7711 and starts playable 8-1 on
7933. Test for an actual World 8 pipe latch by 7710 and playable
8-1 by 7912. An earlier split earns an original-start replay through
the calibrated displayed axe.

## Starting state and hypothesis

Use E400's pinned [west-lip roof movie](../E400-four-two-west-pipe-lip-jump/candidates/west-lip-zero-roof.fm2)
from the original start. Its SHA-256 is
`74f310f4336cde861f95d5bb63f4d22ce91131b5a8644aff700fab7f86025a28`.
The complete original-start receipt is under
`local/experiments/E400/fceux-roof-2-001/`, with trace SHA-256
`ea8f60773008b3de4ba206931b5752214d87c8e693b1b58182c9bcd1898008d2`.
The receipt records the original export path for the same movie bytes.

After 7546, Small Mario is grounded at X757.0625/Y32 with camera X645,
raw and cached speed 40, eastward facing and movement, running state
set, running timer zero, force 140, clear side bits and side timer
zero. Its stored vertical fraction 56 and fall force 144 have the
E342 fraction-zero collision signature. This is eleven updates before
the earliest comparable E397 support. E400's exact comparison of
force 140 reaches none of E364's 56 release targets on 7630.

A different horizontal force can change the earliest response to a
brake or direction change on the roof. In inherited cap-speed air,
Right can add 228 to the force byte modulo 256 while keeping raw 40.
Coasting with the same A/B bits can omit that addition. E218 and E345
verify the mechanism on their own paths. Check which button edits
preserve the E400 arrival, then compare all four-aligned force phases
at this newly measured X and date.

## Bounded comparison

1. Verify the E400 original-start movie, ROM, FCEUX and trace pins and
   reproduce the full 7546 support fields and E342 fall signature.
   Inspect `LRAir`, `ImposeFriction` and `MovePlayerHorizontally`
   in verified PRG0. Read the inherited 4-2 warp-room frames through
   7546 for cap-preserving Right toggles. Where the E400 trace starts
   later than the room entry, use E311 or the E400 floor witness only
   over matching movie prefixes, and check common observations at
   the joins. A usable toggle admits Right versus no horizontal
   button in the same airborne pose with raw and cached speed 40,
   rightward facing and movement, and no speed-changing collision.
   Establish that the rest of the inherited prefix preserves X,
   vertical motion, camera, and the other motion fields for each
   awarded remainder. Track which of the 64 residues are supported
   by actual buttons and distinguish any still only granted.
2. Reproduce the 56 exact E364 release targets on 7630 with the
   verified E025 terrain and the original 18-million-update backward
   fall limit. Use E397's exact position-bitset and horizontal model
   from the 7546 support with 64 seeds at the same X. Change only the
   horizontal force byte to 0, 4, …, 252. Keep the complete remaining
   horizontal motion tuple, real roof support and exact release
   requirements. Retain all valid ground masks through the first
   unblocked fall with no intervening fresh jump. Compare motion,
   position and release date, and retain the originating residue and
   controller rows for any match. Cap the forward check at 65 million
   represented advances, 500,000 exact states per layer and 120
   seconds. Report a limited arm as incomplete.
3. Only a model match earns a changed replay. Prefer a residue
   reachable through the verified cap window and the fewest changed
   prefix rows. Recover its ground and fall inputs from the exact
   comparison, preserving all unedited controller bits, controller 2
   and the FM2 commands. If a match lacks archive coverage in a
   critical prefix window, allow one unchanged original-start
   observation through 7546 to check the gap. Check the new arrival
   in full RAM, including the actual force, floor support, vertical
   fraction, and fixed timer and camera. Require actual warp control
   6 and camera X770 before release. Attempt the first supported match
   with its reconstructed fall and Down request. Admit at most a
   second match or independently retimed Down request if the first
   misses on real controller or loading state. Use at most four
   changed native histories and 10,000 local advances through 7935.
   Pin the smallest set of actual qualifying movies from the original
   start in FCEUX, at most two. Verify World 8 and playable 8-1 before
   counting a split and measure the calibrated full-run endpoint for
   any candidate. Store bulk output under ignored `local/experiments/E401/`.

A changed root or a release projection alone earns no timing claim.
The comparison fixes the dated E400 support and its zero fall
signature, with preceding controller edits limited to the verified
cap-preserving phase choices.

## Result

The pinned E311, E400 floor and E400 roof traces agree byte for byte
at their joins on 7473 and 7520. The checked controller prefix runs
at raw and cached speed 40 from 7268 through the 7546 roof arrival.
There are 150 eligible Right removals on air updates from 7357 to
7546. Each omits 228 units from the horizontal force byte modulo
256 while preserving the cap step. The exact prefix comparison
checks 17,792 updates across the 64 minimum-edit preparations.
Every preparation preserves X and the other modeled motion fields.

The backward comparison reproduces all 56 fraction-zero release
states on 7630. The [forward comparison](evidence.json) admits
all 64 prepared force phases at the pinned X757.0625 support. It
completes **7,213,949** represented advances with a largest layer
of **22,093** states. None matches a qualifying release. No changed
controller movie qualifies for warp or timing playback. The
comparison fixes the east-facing E400 arrival and continuous
ground steering through the first ordinary fall. [Result row](results.csv)

```sh
python3 -B experiments/E401-four-two-early-roof-force-phases/phases.py \
  | diff -u experiments/E401-four-two-early-roof-force-phases/evidence.json -
```

Use `--full` to include the selected prefix edits for every residue
and the individual ground origin descriptions.
