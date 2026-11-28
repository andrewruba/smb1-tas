# E203 · Land earlier at the 1-1 bonus-room exit

## Starting state and hypothesis

R000 enters the bonus-room side pipe on 766, returns to the surface on
1048, and starts playable 1-2 on 2486. On the measured ending path, an
earlier 1-2 needs the six-interval timer by 1816 and playable 1-2 on 2465.
This test looks for an actual side-pipe entry by 765.

[E158's shorter middle hop](../E158-one-one-running-shelf/candidates/short-middle-hop.fm2)
lands on the shelf on 730, two updates ahead of R000. The exact original
start reaches X113.375/Y128 at raw speed40 on that landing. It uses its
next jump on 732, clears the lip at X173/Y130 on 754, and has fallen only
to Y174 on 765. The inherited brake also leaves X194.9375 on 765. It enters
the side pipe on 766 and ties the complete run.

The verified `ImposeGravity` first advances position with the current
vertical integer speed and fractional carry. It then applies gravity and
the speed clamp. A different final takeoff and A release can change the
integer descent and fractional carry at the lip. X must clear integer
173 before the left foot no longer samples the shelf. If the falling
history is lower at that crossing and still in the pipe alignment band,
it may land on the floor sooner. `DoFootCheck` can snap Mario to Y176,
then `ChkPBtm` can start the side pipe on that same update if he faces
right and contacts the bottom pipe tile. The 731 takeoff starts from
left-facing ground and also tests that limiting case. Later takeoffs
have a preceding Right+B update to face right.

E103 tested short final jumps on 732–735 from its own first-shelf
profiles. E158 tested the earlier middle landing with one exact final
hop. This screen fixes that earlier verified landing and jointly varies
the new final vertical phase and the approach to the pipe.

## Bounded controller trials

Replay that unmodified NES controller prefix through 730. Try a fresh
final A on 731–739, held 1–12 updates. Hold Right+B on the ground before
launch. For each jump compare continuous Right+B, A-only with neutral
coasting, the E158 movie's steering with only the new A timing, and
neutral airborne steering with Left starting on 749, 751, 753, 755 or
757. In those five brake histories, keep Left after the chosen brake
and preserve any scheduled A. Include uninterrupted Right+B without a
final jump. Omit the unchanged E158 combination from the explicit list.

The 864 changed movies, automatic parent and restoration check run
through 780, at most 44,030 native updates. Record the actual point
where Mario leaves the shelf, vertical speed and fraction, floor
contact, facing and the engine-2 side-pipe event. Treat a different
descent as diagnostic until the actual correct pipe starts by 765.
Then define the surface carry separately and measure the correct playable
1-2 and calibrated displayed finish from the original start in pinned
FCEUX. Pin a decisive near miss if the pipe gate stays closed.

```sh
python3 experiments/E203-one-one-bonus-exit-descent/exit_descent.py
python3 scripts/try_inputs_v2.py \
  --movie experiments/E158-one-one-running-shelf/candidates/short-middle-hop.fm2 \
  --config local/experiments/E203/exit.json \
  --out local/experiments/E203/exit-001
```

Generated files and bulk observations are kept in ignored
`local/experiments/E203/`.

## Results

Gameplay pending.
