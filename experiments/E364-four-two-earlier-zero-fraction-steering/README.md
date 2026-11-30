# E364 · Match 4-2 steering from the earlier fraction-zero reland

The verified World 8 latch is 7711 and playable 8-1 starts on 7933.
A comparable latch by 7710 can reach playable 8-1 on 7912. Establish
any change with actual warp activation, the destination and playable
split, and a complete pinned original-start displayed axe replay.

E162's pinned staircase jump relands at X787.0625/Y32 on 7558 with
vertical position fraction zero and retained fall force 144. E345
tested that fall profile from cap-preserving roots on 7596. E362
widens early steering from a different retained fraction. Independent
ground steering closer to the fraction-zero reland may change X,
force and facing together before the ordinary roof release.

## Bounded comparison

1. Start with the pinned E162 `zero-fraction-roof.fm2` on frame 7558.
   Check the original-start receipt, ground support, retained fraction,
   raw and cached speed, full motion tuple, and unchanged control warp
   activation. Reuse E345's verified terrain and E162 control falls.
   Require an actual candidate to activate warp control 6 and camera
   X770 before the first roof departure.
2. Reproduce E345's 56 exact fraction-zero release states on 7630.
   Use the 18-million-update backward fall limit and E342's broader
   relaxed release pairs. Apply E362's lossless position-bitset screen
   and necessary backward X/raw-speed positions. Ground inputs may
   vary independently from 7559 with no fresh jump or earlier run-off.
   Keep every exact position and horizontal phase allowed by the
   backward screen. Remove the E345 cap-prepared duplicates at 7596.
3. Run the actual pinned 7558 motion alone with up to 16 million
   represented advances, 250,000 exact states in one layer and 90
   seconds. If it yields no candidate, grant the remaining force
   residues divisible by four while keeping the same X and the other
   motion fields. Report this second arm as a force envelope, with
   up to 30 million advances, 300,000 exact states per layer and 90
   seconds. If an envelope origin qualifies, match it against the
   0–15 airborne B-only coasts documented in E162 and E345 before
   treating its controller continuation as reachable.
4. Try up to eight native return continuations and Down timings for
   exact controller paths. Preserve both controller ports, movie
   commands and simultaneous inputs. Independently verify the actual
   latch by 7710 and the playable split in pinned original-start
   FCEUX, then replay the full run through the calibrated displayed
   axe. Store exhaustive evidence under ignored `local/experiments/E364/`.

## Result

The pinned 7558 reland has X787.0625/Y32, raw and cached speed 40,
force 92, timer zero and camera X675. Its unchanged replay activates
warp control 6 and camera X770 on 7596. The backward fall comparison
reproduces 56 exact targets. They all require raw speed +12 at one
of five positions from X957 to X957.25 on 7630.

| Starting motion | Represented movement checks | Largest layer | Final layer | Matched releases |
| --- | ---: | ---: | --- | ---: |
| Pinned force 92 | 4,312,076 | 22,093 | Empty on 7627 | 0 |
| Other 63 force residues granted at the same X | 5,987,074 | 22,093 | Empty on 7627 | 0 |

Both comparisons exhausted every reachable state that could still
match a return target. No controller path earned warp activation or
timing replay. The grant arm extends the force comparison only at the
pinned position and with the other pinned motion fields.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
mkdir -p local/experiments/E364
python3 -B experiments/E364-four-two-earlier-zero-fraction-steering/zero.py screen \
  > local/experiments/E364/screen.json
python3 -B experiments/E364-four-two-earlier-zero-fraction-steering/zero.py report \
  | diff -u experiments/E364-four-two-earlier-zero-fraction-steering/evidence.json -
```
