# E224 · Couple the second 4-2 brick stop to every held-camera input

R000 finishes on displayed axe frame 17,868. E122 latches the
World 8 pipe on 7711, one update after the conditional earlier
loading boundary. To build a qualifying source approach from
the X864 strip, target X911.625 and 132 integer camera pixels
on 6982. The eventual scores are a correct 47/0 entry and
earlier playable 8-1 and calibrated axe.

## Starting state and hypothesis

E195 independently varies the final side inputs or the lower
floor recovery on one E130 path. E214 carries every effective
recovery from after the last contact. E215 spans 64 earlier
acceleration remainders but uses fixed last-contact patterns.
E220 combines those kinds of choices at the first brick strip.
Here the comparison begins with the earlier Y118 contact on
6940, before the invalid-foot checks on the second strip.

The 192 archived E215 histories reach X856.875 or X856.9375
at camera 745 on 6940. Each has raw speed zero, side timer
16 and collision mask 254. The retained vertical path has
foot checks at Y118–127 through 6946, upper side checks at
Y130 and Y134 on 6947 and 6948, and the lower Y176 floor on
6959. When a descending foot is too deep to land, the game
uses the moving direction to pick a one-pixel correction.
The earlier remainder and the direction on each update can
change X, speed and which later check refreshes the timer.

## Bounded comparison

Read the exact E215 original-start prefixes and verify the
archive hashes. Use the measured 4-2 terrain and E214
horizontal physics. Independently choose all effective
directions and B in the air. Resolve feet before sides on
6941–6948. The descending foot on these updates either
misses the brick or contacts it below the snap range.
Require an actual lower-floor reach at 6959 or end the
comparison as incomplete. After landing, independently
compare the effective ground masks and at most one fresh A.
A hop within the hold has at most four rising updates
and stays below any upper-brick head contact. No other
terrain, variable vertical launch or enemy contact is
included.

Check the model against all in-scope native histories and
the pinned E130 and E215 witnesses. Compare distinct complete
horizontal states without merging different X positions.
Until the final possible upper contact, keep every state.
After 6948, prune a state only when even the generous two
raw speed units per update cannot reach camera separation
131 on the last held update. Limit the screen to 160,000
states per layer and 20 million updates. A new last-hold
leader earns pinned FCEUX playback through 6982. A hold
with 132 separation and enough pace earns real gap and
source-pipe timing before any finish claim.

```sh
python3 experiments/E224-four-two-second-strip-combined/strip.py check
python3 experiments/E224-four-two-second-strip-combined/strip.py screen
```

Keep full model output and unselected movies under
ignored `local/experiments/E224/`.

## Results

The recurrence matches 4,260 saved native updates across
192 histories and 46 updates in pinned FCEUX replays.
The 192 histories supply 64 distinct starting poses.
The comparison uses 321,864 updates and records 80,008
terminal holds. Neither ordinary movement nor the fresh-hop
branch exceeds X876.75 at camera 745 on 6963. That ties the
observed E215 best and leaves a quarter pixel to X877.
The modeled ordinary bridge projection has enough forward
position, but no hold supplies 132 integer camera pixels.

No new hold qualified for replay or a source-pipe attempt.
These results begin at the measured Y118 stop. They cover
the exact E215 geometry and its force values, with different
launch geometry outside this comparison.

```sh
python3 experiments/E224-four-two-second-strip-combined/strip.py screen \
  | diff -u experiments/E224-four-two-second-strip-combined/evidence.json -
```
