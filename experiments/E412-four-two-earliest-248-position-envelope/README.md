# E412 · Check all earliest 248-signature roof positions in 4-2

E311 enters the World 8 pipe on 7711 and starts playable 8-1
on 7933. A correct latch by 7710 can reach playable 8-1 on
7912. This comparison checks full-speed roof starts for that
earlier gate in the original single-player NES game.

E400 and E408 pin east- and west-facing support at X757.0625
on 7546 with raw and cached speed 40, force 140, rightward
movement, clear sides and a zero running timer. Both have
stored vertical fraction 136, fall force 144 and the same
248-signature collision profile. E400 checks one east-facing
force at this X. E408 checks all 64 west-facing controller
preparations. E407 bounds the same range of X for the
zero signature. The 248 signature gives a different set of
release targets.

E025's loaded roof and E371's stock right-foot sample give
X756 as the westernmost normal Y32 support. The verified E400
running pace sets X757.0625 as the upper position bound for
this approach on 7546. Admit every sixteenth across that range
with both pinned facings and all four-aligned force residues,
for a total of 2,304 mathematical starting states. At
X757.0625, keep the measured east-facing force 140 and the 64
E408 west-facing preparations as controller-backed states.
Label all other east-facing phases and every unplayed X as
grants.

## Single bounded envelope pass

1. Authenticate the E400 and E408 movies and original-start
   FCEUX trace receipts. Check the full measured horizontal
   tuples and dry vertical support at 7546. Confirm the
   E025 loaded roof, the stock foot cutoff, the E400 cap line,
   and the E342 collision-signature equivalence for fractions
   136 and 248. Keep the existing E400 and E408 exact results
   alongside their starting states. This pass uses retained
   controls and does not repeat their isolated searches.
2. Reproduce E345's 416 releases on 7630 and 528 on 7631 with
   the existing 18-million-update backward fall limit per
   cohort. Feed the complete 2,304-state union to one E397
   exact ground pass at 7546. Keep exact X, raw and cached
   speed, force, facing, movement, running flag and timer.
   Use the existing necessary backward X/raw-speed masks and
   grant the eventual stock warp lock. Preserve both opposing
   direction pairs. End ground steering at the first ordinary
   run-off. Allow at most 65 million represented forward
   updates, 250,000 exact states per layer and 120 seconds.
   Report which date completed and any interrupted frontier.
3. If the union matches a release, recover at least one exact
   starting X, facing and force together with a steering and
   falling path to that release. Allow up to 8 million
   represented predecessor checks and 45 seconds to enumerate
   additional starting tuples. Mark incomplete predecessor
   coverage separately. A surviving grant is a target for
   real controller recovery. Any subsequent replay must
   establish the matched root, activate warp control 6 at
   camera X770 before release, and verify actual World 8 by
   7710, playable 8-1 and the calibrated displayed axe from
   the original start in pinned FCEUX. This comparison runs
   no changed movies. Keep bulk output in
   `local/experiments/E412/`.

The bound fixes a full-speed 7546 support and a continuous
ground route to the first ordinary fall. Other starting dates,
lower raw speed, altered terrain and fresh roof jumps remain
separate.

## Result

The two original-start traces verify the measured east- and
west-facing states, and their X positions match the full-speed
line from X62.0625 on 7268. The loaded E025 roof verifies the
western support threshold at X756. The fall check reproduces
all 416 releases on 7630 and all 528 on 7631.

All 2,304 starts pass the necessary position and raw-speed
filter, including 65 controller-backed states and 2,239 grants.
The single union pass completes through 7631 in 41,237,121
represented movements with a peak of 146,919 states per layer.
No start matches a release. An independent run of the same
exact bitset solver produces the same counts and outcome.

No predecessor or movie recovery qualifies. The verified
World 8 latch stays 7711, with playable 8-1 on 7933.

[Evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E412-four-two-earliest-248-position-envelope/positions.py \
  | diff -u experiments/E412-four-two-earliest-248-position-envelope/evidence.json -
```
