# E503 · Carry another half-pixel into the plant-free 4-2 source

R000 is the timing reference. E500's pinned earlier reset
reaches X1108.9375/raw 40/gap 122 on 7055. It is 8/16
pixel ahead of E495. E495 releases A on 6981 to land on
the moving lift, then jumps again on 6999, triggering a
vine that prevents allocation of the X1352 source plant.
A half-pixel shift can change the true platform support,
vine activation and final source probe. Check them together.

## Bounds

1. Authenticate E500's pinned movie and trace through 7055
   and the official E495 pinned plant-free comparison. Start
   after 6972 at the actual measured dry floor. Use the
   normal 6973 A17 jump, releasing A only on 6980, 6981 or
   6982 and resuming the original jump afterward. Observe
   true Y-dependent platform support on 6996–7000. Compare
   the E495 6999 A18/6998 A24 launches and neighboring
   measured supports with A16, A18, A20 or A24. Allow at
   most 18 changed histories and 9,000 moves through 7058.
   Preserve whole gap, X, force, vine and actual plant slots.
2. From the fastest live plant-free capped shore, compare
   E495's near A31 on 7054 and A29–32 one update either
   side. Carry through actual grounded Y112 support. Try
   tall jumps on up to four actual grounded dates with A16–22
   or A29 through 7163. Use A15 in place of A29 on a real
   7095 launch to check the E501 brick support. Read first source stop, safe 47/0,
   shallow and deep foot phase and actual camera. Total at
   most 44 changed histories and 19,000 native moves for
   this stage. Keep up to one verified original-start movie.
3. A new actual 47/0 mouth by 7160 earns Down and full
   descent verification, World 8 by 7710, playable 8-1 by
   7912 and calibrated displayed axe. Preserve controller 2,
   commands and opposing directions. Keep bulk data under
   ignored `local/experiments/E503/`.

## Results

Eight of the 18 lift compositions both preserve the full
8/16-pixel lead and suppress the source Piranha. The selected
release on 6982 lands on the lift on 6997 and 6998. Fresh
A20 on 6999 bumps the vine on 7018. All five ordinary slots
are occupied on 7058. The lift-only control is still grounded
at X1108.9375 on 7055, at running cap with gap 122.

Twelve retimed near jumps provide 49 actual Y112 supports.
The 32 tall-jump continuations all remain plant-free. Nine
produce an initial safe source stop. The best is A17 on 7097,
which reaches X1332.9375/Y137 on 7145 after the west correction.
Even granting the E498 free-correction allowance, that measured
origin projects at most X1347.9375 before the terminal foot,
one sixteenth short. E499's ordered model also shows that
clearing a position-only threshold would still require a
different route to the shallow mouth.

On the [pinned A21 replay](candidates/faster-plant-free.fm2),
Mario reaches **X1338.9375/Y128** at camera X1216 on 7147,
the last safe sixteenth at gap 122. Camera passes the ceiling
on 7148 and the destination changes to 66/8 on 7149. The movie
reaches regular mouth geometry on 7151. No candidate earns a
safe Down replay. Original-start FCEUX matches all 44 native
source samples. The three stages use 27,196 native moves.

[Compact evidence](evidence.json)

```sh
set -o pipefail
python3 -B experiments/E503-four-two-faster-plant-free-composition/compose.py \
  | diff -u experiments/E503-four-two-faster-plant-free-composition/evidence.json -
```
