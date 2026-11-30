# E523 · Retune the last brick release on the wide 4-2 route

R000 is the timing reference. E481 and E460 hold a 131-pixel
gap through the source corridor. Their ordered searches reach
X1347.9375 at camera X1216, a sixteenth before the mouth.
E450's actual boundary witness cannot cross the next integer
column without scrolling. E454 grants new X fractions and
E478 compares other direct tall jumps or fresh jumps from
Y64. This experiment begins with an actual final-brick support
at the older gap and changes the preceding controller input.

## Starting state and bounds

The E485 `direct` archive has a raw-40 last-brick support on
7138 at X1307.5625/Y112, camera 1176, gap 131. Its recipe is
fresh A17 on 7056 and A30 on 7087, from the E481 pinned far shore.
The next cap step runs off the strip. E485's direct jump grid
ends at A30. A further A update can delay the descent until
after the last left foot column. Conversely, a small brake
followed by a grounded walk-cap step may add an actual supported
row just before the strip ends. Measure the contact and new
vertical phase before the final pipe. Neither is an X or camera
grant.

1. Authenticate E481's pinned movie, the E485 archive and the
   verified PRG0 code for jumping, scroll and ordered probes.
   Match the actual 7138 support. From the original E481 input
   prefix through 7055 keep near A17 on 7056. Test direct fresh
   A on 7087 or 7088, held for 29–40 updates, with Right+B or a
   single Left+B on the preceding update. Replay the unmodified
   A30 recipe as a control. Compare up to 48 changed histories
   through 7163. Observe the last brick, 7146 vertical phase,
   first source hold, and actual safe 47/0 footprint.
2. Starting from the unmodified A30 recipe, test no early
   brake or one to three Left+B updates ending on 7138. Compare
   Right+B, Left+B, Left+Right+B and B only on 7139. Return to
   Right+B. Use at most 16 such releases. If a real later Y112
   support remains at X1308.9375 or earlier, allow a fresh A1,
   A2, A3 or A6 immediately from the best two distinct supports,
   with Right+B or B-only on the launch update. Allow up to 16
   such extra continuations. Use at most 32,000 native advances
   across the initial comparisons.
3. Keep up to three distinct new live, downward, nonheld 7146
   origins with camera gap 131 and less than one pixel lost
   against E481's cap line. Reuse E450's ordered terminal
   foot and pace check with the actual origin, native-checked
   outgoing steps and fixed X1216 camera ceiling. Allow at most
   nine million ordered moves across their union. A genuine
   mouth earns stock Down, 47/0 through descent, the World 8
   pipe by 7710, playable 8-1 by 7912 and calibrated displayed
   axe. Pin one distinct useful controller witness from power-on
   in FCEUX. Preserve commands, opposing directions and both
   ports. Keep bulk evidence under ignored `local/experiments/E523/`.

## Results

The 48 long-jump schedules give six supported last-brick
observations. A31 on 7087 changes the stored vertical fraction
while still landing on the last brick. A32 or longer misses
that support and enters the lower source approach. The long
grid's 42 first stops all come on 7148. Its best native safe
position remains X1347.5625 at camera X1216 on 7154.

The 16 release variants produce one additional supported row.
Left+B on 7136–7138 then Left+Right+B on 7139 leaves Mario on
the brick at **X1308.6875/Y112**, raw 24, camera X1177. The eight
fresh hops from this measured footing stay too far west or too
high to enter on 7160. Their farthest safe pose is X1340.1875/Y79.

With Left+B on 7139 instead, the [pinned release](candidates/braked-last-brick.fm2)
recovers running speed after leaving the brick and places the foot
too far west for the 7148 shallow check. It produces a real first
west correction on **7149 at X1333.3125/Y136**, camera X1203 and
destination 47/0. The original-start FCEUX trace shows depth
eight in `DoFootCheck`, then `ImpedePlayerMove`, and matches all
36 sampled native states. Three later initial stops on 7154 in
the release grid are near X1330.5 with raw speed zero.

The three measured 7146 origins match 42 subsequent ordered
native steps. The union completes **4,786,381** checked moves
and permits a first west correction no later than 7150. It again
reaches **X1347.9375** at camera X1216, with zero eligible terminal
mouths. All starting positions and camera values are measured.
The native work uses 29,589 advances and verifies no earlier
source entry or 8-1 split.

```sh
experiment=experiments/E523-four-two-last-brick-release
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie "$experiment/candidates/braked-last-brick.fm2" \
  --out local/experiments/E523/fceux-braked-last-brick --start 7055 --end 7163
set -o pipefail
python3 -B "$experiment/release.py" | diff -u "$experiment/evidence.json" -
```

[Compact evidence](evidence.json) · [Result rows](results.csv)
