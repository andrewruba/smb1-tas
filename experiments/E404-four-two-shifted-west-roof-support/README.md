# E404 · Shift the earliest 4-2 roof support by one sixteenth

E311 takes the World 8 pipe on 7711 and starts playable 8-1 on
7933. Aim for a correct pipe latch by 7710 and playable 8-1 by
7912. Verify any earlier split through the calibrated displayed axe
from the original start.

## Starting point and hypothesis

E401 and E402 compare all four-aligned horizontal force residues
at X757.0625/Y32 on 7546, facing right or left, with raw speed +40
and stored Y fraction 56. Neither reaches any of the 56 exact
E364 zero-signature release states. A one-update loss of one raw
speed unit can put the same landing at X757.0. The cap line's
position fractions alternate 1/16 and 9/16, so the new fractions
would keep the same integer X samples. That preserves the integer
probes and camera steps while changing later roof steering states.

Use E400's pinned [west-lip roof movie](../E400-four-two-west-pipe-lip-jump/candidates/west-lip-zero-roof.fm2),
SHA-256 `74f310f4336cde861f95d5bb63f4d22ce91131b5a8644aff700fab7f86025a28`,
and the matching E311 original-start prefix through 7473. The
E311 trace on 7356 has X282.0625, raw and cached speed 40,
force 84 and rightward facing and movement in air. Replace only
7357 Right+B with Left+B. Stock friction predicts raw 39 and
force 112 at X284.5, followed by raw 40 and force 84 at X287.0
on inherited Right+B at 7358. The 7546 prediction is X757.0/Y32,
force 196, vertical fraction 56 and camera X645.

For the other facing use E402's pinned [left-facing roof movie](../E402-four-two-left-facing-zero-roof/candidates/left-facing-zero-roof.fm2),
SHA-256 `d4b6d83f3776cce41d3b4761824cba55bc84e4a0b4ae4a6c7c296bbee4479766`.
Keep its validated 7535 Left+B from the E400 prefix. On 7536 the
fresh jump leaves raw 40, force 212 and left facing while moving
right. Replace only 7537 Right+B+A with Left+B+A in that movie.
Doubled friction predicts raw 39 and force 12 at X734.5.
Inherited Right+B on 7538 restores raw 40 and force 212 at
X737.0. The predicted roof root is X757.0/Y32 with force 20,
left facing, vertical fraction 56 and camera X645. This is a
separate two-row change from E400.

## Controller observations before the phase comparison

1. Authenticate the pinned E400, E402 and E311 receipts and movie
   bytes. Verify the two cap steps and integer position sequence
   around each brake against stock `LRAir` and `ImposeFriction`.
   Check E025's loaded west pipe, stair and first Y32 support. The
   ordinary support starts at X756.
2. Run exactly the two stated changed controller-1 schedules.
   Retain the unchanged native control and restoration comparison.
   Preserve all other inputs, both direction pairs and all FM2
   commands. Allow up to 12,000 native advances through 7546.
   Independently replay each changed movie from the original start
   in pinned FCEUX, up to 16,000 original-start advances combined.
   Check complete RAM against native where they overlap, including
   transient raw speed, horizontal force, X fraction, every integer
   position, camera, side bits and floor contacts. Verify the new
   7546 X, Y fraction, fall signature and facing. A mismatch
   excludes that arm before any phase matching.

## Conditional phase and release comparison

1. Reuse E401 and E402's checked cap-preserving Right/coast windows
   with the physical brake and its recovery row fixed. Keep the
   actual brake preconditions. For right facing the first tap must
   borrow once at 7357. For left facing the preparation must keep
   raw 40 on 7535 and borrow once at 7537 with doubled friction.
   Check each propagated phase against the verified integer path,
   exact subpixel loss, camera, vertical motion and floor contact.
   Keep one minimum-edit button sequence per supported residue.
   Allow at most 64 retained preparations per facing and 40,000
   prefix movement checks. Mark any remaining residues as grants.
2. Reproduce E364's 56 exact 7630 releases with the 18-million-update
   backward fall limit. Reuse E397's exact position-bitset steering
   model from the verified X757.0 root or roots, fixing each
   validated facing, vertical phase and other motion fields while
   comparing the four-aligned force residues. Preserve all valid
   ground masks through the first ordinary fall, with no fresh
   roof jump. Allow at most 45 million represented ground advances
   across both facings, 225,000 exact states per layer and 120
   seconds total. Report which arm completed if a cap is reached.
3. An exact target with a controller-supported prefix earns the
   smallest useful continuation. Recover the phase prep, steering,
   fall and independent Down input. Check actual warp control 6
   and camera X770 before release. Allow up to two changed native
   continuations through 7935 and 10,000 native advances per
   distinct prefix. Verify an actual World 8 latch by 7710 and
   playable 8-1, then repeat the smallest qualifying set from the
   original start in pinned FCEUX through the calibrated axe.
   Store bulk evidence under ignored `local/experiments/E404/`.

The comparison fixes the dated X757.0 support and E400's zero
fall signature. Other X shifts, renewed roof jumps and unrelated
entrance paths remain outside the comparison.

## Verified one-sixteenth shifts

Both controller edits produce the predicted one-update speed loss.
The east-facing brake gives raw 39 and force 112 at X284.5 on
7357, then returns to raw 40 on 7358. The west-facing brake gives
raw 39 and force 12 at X734.5 on 7537, then returns to raw 40 on
7538. Each edited movie lands at X757.0/Y32 on 7546, with raw and
cached speed 40, Y fraction 56, fall force 144 and camera X645.
The east-facing root has horizontal force 196. The west-facing
root has force 20.

The original-start FCEUX runs agree with the native captures on
all 191 RAM samples per movie. Every integer X, camera, vertical
pose and side-collision sample matches the corresponding unshifted
E400 or E402 path. The native run used 8,116 emulator advances,
including its restored control. The original-start FCEUX runs end
on 7546 for each movie. The [receipts](evidence.json) record both
movie and trace hashes.

## Exact release comparison

The cap-preserving Right/coast model fills all 64 force residues
for each shifted facing. The east-facing preparations use the
148 retained E401 coast options after the brake and recovery. The
west-facing preparations use 140 earlier coast options, preserve
the force needed at the 7535 turn and 7537 brake, then get eight
more coast options on 7539–7546. The west-facing turn admits the
twelve grounded pre-turn forces from 208 through 252 in steps of
four. All 128 minimum-edit preparations reproduce the pinned
position and motion fields apart from horizontal force. Those
prefix checks take 35,592 movement updates. Both arms use entirely
controller-supported model roots.

| Facing on 7546 | Admitted phases | Represented moves | Peak states | Matches on 7630 |
| --- | ---: | ---: | ---: | ---: |
| East | 64 | 5,907,142 | 17,972 | 0 |
| West | 64 | 5,898,180 | 17,972 | 0 |

Both forward comparisons complete through 7630 without a cap.
Neither shifted support reaches any of the 56 exact zero-signature
releases. There is no qualifying continuation for the 7710 World 8
pipe. The verified playable 8-1 start remains 7933.

Reproduce with the pinned parent traces available under
`local/experiments`. The command saves the full preparation masks
and replay receipts in `local/experiments/E404/compare.json`.

```sh
python3 -B experiments/E404-four-two-shifted-west-roof-support/shifted.py compare \
  | diff -u experiments/E404-four-two-shifted-west-roof-support/evidence.json -
```

[Pinned east-facing movie](candidates/east.fm2) · [Pinned west-facing movie](candidates/west.fm2) · [Evidence](evidence.json) · [Result rows](results.csv)
