# E402 · Start the earliest 4-2 roof turn facing left

E311 enters the World 8 pipe on 7711 and starts playable 8-1
on 7933. A correct latch by 7710 can reach playable 8-1 on
7912. Verify the actual pipe, playable split and calibrated
displayed axe from the original start.

E400's pinned `west-lip-zero-roof.fm2` reaches the Y32 roof
at X757.0625 on 7546 with raw speed +40, facing right and
vertical fraction 56. E401 compares the four-aligned force
residues for that east-facing pose. The same E400 trace is
grounded on Y64 after 7534 with raw and cached speed 40 and
horizontal force 220. A Left+B input on 7535 can debit the
running friction remainder while keeping raw speed 40. The
ground update can change facing to the left while movement
still points right. The 7536 fresh jump may then carry that
facing through the same Y32 landing.

## Single-input controller check

1. Authenticate the E400 movie and original-start FCEUX
   trace, the pinned PRG0 ROM, and the E025 loaded stair
   and roof geometry. Check the exact 7534 movement state,
   the inherited rightward 7535 row and the actual fresh A
   update on 7536. Reproduce the stock motion and contact
   order through the 7546 support.
2. Change only controller 1 on 7535 to Left+B. Keep every
   other input and movie command. Use the direct and
   restored native controls and at most 10,000 native
   advances through 7546. Independently replay the changed
   movie from the original start in pinned FCEUX. Collect
   X, both fractions, raw and cached speed, facing, movement,
   running flag, timer, camera and side bits. A grounded
   Y32 state at the same X and date with raw 40, facing
   left, moving right and the zero signature earns the
   comparison below. Retain the actual stored Y fraction
   to check the predicted value of 56.

## Conditional force and release comparison

1. Reuse the authenticated E401 cap-preserving Right/coast
   input windows before 7535. Keep only preparations whose
   7534 force allows the actual Left+B motion state at full
   pace. From the changed launch through the roof landing,
   also compare Right versus no horizontal input with
   unchanged A and B on checked cap-preserving updates.
   Verify complete dry motion across each retained prefix
   and store one actual controller path per represented
   force. Allow at most 64 paths and 30,000 modeled prefix
   updates. Keep any still-granted residues distinguishable
   from button-supported states.
2. Reproduce the 56 exact E364 zero-signature releases on
   7630 with the original 18-million backward-fall limit.
   Use E397's exact state bitsets from the measured left-facing
   X757.0625 support. Grant every four-aligned force from 0 to
   252 with the remaining motion fields fixed. Keep the
   original ground input options, including simultaneous
   directions, through the first ordinary fall. Limit the
   check to 65 million represented advances, 500,000 states
   per layer and 120 seconds. Report a capped arm as partial.
3. Only an exact release with a realizable preparation earns
   a changed controller replay. Recover its actual prefix,
   ground and fall inputs. Require warp control 6 and camera
   X770 before release. Check the World 8 latch by 7710 and
   playable 8-1, preserving controller 2 and all movie commands.
   Allow up to four changed native histories and 10,000 native
   advances per distinct replay prefix, through 7935. For up
   to two actual qualifiers verify timing from the original
   start in pinned FCEUX through the calibrated displayed
   axe. Keep bulk observations under `local/experiments/E402/`.

## Pinned controller result

Changing only controller 1 on 7535 to Left+B sets facing left
while Mario remains at full eastward speed. The stock input
debits 208 from force 220, leaving force 12 and raw +40 at
X729.5625/Y64. The fresh jump carries the leftward facing to
X757.0625/Y32 on 7546. Horizontal force is 164, raw and cached
speed are 40, vertical fraction is 56, and camera X is 645.
All 13 original-start FCEUX RAM samples agree with native.

## Force and release result

The 140 cap-preserving inputs before the turn can prepare all
64 four-aligned residues at 7534. The 12 residues from 208
through 252 keep raw +40 on the Left+B update. On the 11
left-facing air updates, holding Right applies doubled
friction while coasting leaves the byte unchanged. Those
choices yield a stock controller path for every one of the
64 roof residues. The model verifies all 17,856 preparation
updates against the measured X and motion fields.

The exact comparison completes 7,201,936 represented updates
through 7630, with at most 22,093 states per layer. None of the
64 left-facing roots reaches any of the 56 earlier-mouth
releases. No pipe candidate qualifies for replay. The verified
World 8 latch remains 7711.

[Pinned movie](candidates/left-facing-zero-roof.fm2) · [Evidence](evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E402-four-two-left-facing-zero-roof/left_roof.py compare \
  | diff -u experiments/E402-four-two-left-facing-zero-roof/evidence.json -
```
