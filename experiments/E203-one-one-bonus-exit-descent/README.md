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

The native comparison completed all 864 changed movies and restored the
parent on 50 sampled frames. Of the changed movies, 51 started the side
pipe by 780 and four tied the earliest entry on 766. The deepest live,
right-facing state on 765 was Y174, matching E158. The gate was an
actual side-pipe start by 765.

| Route | Lip on 754 | Last frame before entry on 765 | Side pipe | Surface control |
| --- | --- | --- | ---: | ---: |
| E158 shorter middle hop | X173 / Y130, raw speed 37 | X194.9375 / Y174 | 766 | 1048 |
| [Running lip](candidates/running-lip.fm2) | X173.375 / Y130, raw speed 40 | X194.9375 / Y174 | 766 | 1048 |
| [Aligned descent](candidates/aligned-descent.fm2) | X173.375 / Y129, raw speed 40 | X195.5 / Y173 | 766 | 1048 |

The running lip carried an extra 0.375 pixels past the shelf on 754 but
lost horizontal speed before the side-pipe floor. The aligned descent
put Mario 0.5625 pixels farther right on 765 and one pixel higher.
Both triggered the correct pipe when they snapped to Y176 on 766.
Their pinned FCEUX replays from power-on matched 32 full-RAM samples
each against the native run.

The area-change timer started at 160 on 766 and decremented each update
through 926 in both replays and R000. Mario had different horizontal
positions during that countdown. Both selected routes resumed surface
control on 1048 at the same X2616/Y144 as R000. The screen found no
time gain through surface control. The selected replays ended on
1050, so only the E158 parent has verified playable 1-2 and finish ties.
[Compact evidence](evidence.json)

Reproduce the two power-on observations with the pinned read-only FCEUX
driver. The first launch with Qt offscreen timed out before observations.
The two serial replays with Qt minimal completed.

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E203-one-one-bonus-exit-descent/candidates/running-lip.fm2 \
  --out local/experiments/E203/replay-running-lip --start 730 --end 1050
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E203-one-one-bonus-exit-descent/candidates/aligned-descent.fm2 \
  --out local/experiments/E203/replay-aligned-descent --start 730 --end 1050
```
