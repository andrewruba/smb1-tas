# E454 — Fractional origins at the 4-2 source pipe

Parent route is the E447 plant-free approach, using the independently verified E450 descending sample at frame 7140. Small Mario is at X1312.75, Y100 with downward velocity 4, horizontal speed 40, camera X1181, and no side-collision timer. Scoring is relative to R000.

Check whether an upstream gain of one sixteenth can change first contact at the source pipe. Compare model grants of one and three sixteenths of horizontal position at frame 7140. Three sixteenths is the largest grant inside the original integer column. Both carry the original speed, descending phase, camera X1181, and 131-pixel separation. The grants are conditional starting positions and require an earlier controller sequence to earn them.

Use E351's ordered pipe model and E450's terminal reach bound for frames 7141–7160. Allow up to 8,000,000 ordered movement checks for each grant, score first side corrections and first arrival at both source-pipe feet at camera X1216 or earlier, and compare to E450's completed zero-grant control. A modeled arrival is a necessary condition for holding the 47/0 area transition, which is subject to additional playback checks. The bounded input harness cannot enumerate from conditional origins with changed fractional position, so this experiment reuses the collision model.

## Results

| Starting X gain | Ordered checks through 7160 | Farthest safe top support | Safe pipe-mouth arrivals |
| --- | ---: | --- | ---: |
| 0, E450 control | 5,327,936 | X1347.9375 on 7155 | 0 |
| +1/16 | 5,374,060 | X1347.9375 on 7155 | 0 |
| +3/16 | 5,463,562 | X1347.9375 on 7154 | 0 |

First west corrections still occur only on 7149–7153, and no first east correction appears. The +3/16 start gains a frame to reach the same safe sixteenth in the relaxed model. The pipe feet still need X1348 with camera X1216 or earlier, so this gains no source entry or frame rule.

E450's cap-line allowance puts both the latest 7151 west reset and the best first east reset at X1347.375 by the terminal foot probe. Even adding the full +3/16 leaves each at X1347.5625, seven sixteenths short. A useful first west correction would still have to be on 7152 or later. The ordered checks found no successful continuation from the later west corrections for either conditional origin. These results apply to the two tested fractions at the measured speed, camera, and vertical phase. An upstream change that also changes those quantities falls outside this comparison.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E454-four-two-fractional-source-origins
python3 -B "$experiment/source_origins.py" | diff -u "$experiment/evidence.json" -
```
