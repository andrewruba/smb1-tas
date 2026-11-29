# E308 · Search the first 4-2 clip and shelf recovery together

E122 and E289 enter the correct source pipe on 7161 and the World 8 pipe
on 7711. Playable 8-1 starts on 7933. A correct source entry by 7160 can
test the earlier World 8 entry and the previous 8-1 interval. The ordinary
source line needs X564.125 with 132 integer camera pixels at frame 6843.
The best measured top clip has X563.5 with that camera separation.

The earlier searches split the approach and recovery at a fixed date,
height or contact. E137 covers independent approach steering at the
known jump height and leftward facing. E254 fixes the known approach
corridor. E300 starts at the measured falling clip state on 6790. Search
fresh A timing, steering through the first brick contacts and the shelf
restart in one controller search. A shallower or higher first contact
can trade position, vertical motion and remaining camera hold, so a
short-term position maximum alone is a poor search ranking.

## Pinned roots and bounds

Use the two exact original-start E122 movies and their saved full RAM
from pinned FCEUX. Start after 6770 of `phase3-approach.fm2` and after
6772 of `wider-approach.fm2`, using the original command and both ports
through each branch. Verify the native branch and the original input
sequence at every overlapping frame through 6843 against the pinned
replays. Stop a branch if the original or restored control diverges.

In each branch vary all 16 masks of A, B, Left and Right independently
through 6843, retaining simultaneous inputs. Explore with width 384
and the existing full-state save and restore approach. Keep the inherited
movie path in every layer. Split each width among three rankings that
favor the parent height, camera hold, and forward pace. Retain up to
three distinct game RAM states per movement bucket within a ranking.
The beam deliberately limits coverage. The ceiling is 884,736 controller
advances across both roots. Use the actual emulator for all terrain,
enemy, jump and camera effects. An arithmetic bound can help rank
states but does not count as a successful contact or playable split.

Record the best deep-floor and upper-shelf states as well as actual
X, speed, height, camera and separation on 6843. At that endpoint
report the leaders with and without sufficient separation. A state at
X564.125 or farther, separation at least 132 and running pace warrants
an actual source-pipe continuation. Independently replay up to two
qualifiers or useful distinct near misses from power-on in pinned
FCEUX. Preserve selected FM2 input rows and keep bulk observations and
unselected movies in ignored `local/experiments/E308/`. Any earlier
correct source still needs the real World 8 pipe, playable 8-1 and
calibrated displayed-axe checks.

## Result

Both native emulator searches completed and matched all 146 corresponding
full-RAM samples from pinned FCEUX on the inherited paths. The two
restored comparisons also reproduced all 144 post-branch updates.

| Starting movie | Controller advances | Full-speed finalists with at least 132 pixels | Best qualifying-camera X on 6843 |
| --- | ---: | ---: | ---: |
| Phase-three approach | 428,528 | 28 | 562.8125 |
| Wider approach | 417,984 | 179 | 563.0000 |

No finalist combined the needed pace and camera position. Each branch
tied its inherited movement at the qualifying-camera maximum. The
widest-progress changed route reaches X607.6875/Y112 with raw speed 40
but holds 112 integer camera pixels. E128 already measured a farther
ordinary route at that separation. Neither changed approach improves
the joint camera and pace result enough to qualify for an independent
candidate replay or source timing trial.

Both runs replay the original Up input on 6835 for the protected path.
The changed input alphabet remains the 16 A/B/Left/Right combinations.
The result applies to the retained beam states. [Compact evidence](evidence.json)

```sh
python3 -B experiments/E308-four-two-joint-first-clip/search.py check
for seed in phase3 wider; do
  python3 -B experiments/E308-four-two-joint-first-clip/search.py run "$seed"
done
python3 -B experiments/E308-four-two-joint-first-clip/search.py report \
  | diff -u experiments/E308-four-two-joint-first-clip/evidence.json -
```
