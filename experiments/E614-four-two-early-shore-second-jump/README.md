# E614 · Use the earlier gap-133 shore for a second jump

R000 is the displayed-axe reference. E608's accepted lift A6 stands on the dry floor at X1060.5/raw 40/camera X927 on 7042. E604 starts its near-pipe transfer on 7053; E596 starts on 7054. The eleven earlier ground updates leave room for a different running jump, a dry restart before the first tall combination, or a near-pipe approach with different actor overlap. E608 confirms that this line still allocates the source Piranha on 7068. A different jump must earn source utility through physical contact or passage of the plant, since the original X is already capped.

Stock small-player feet are X+3 and X+12. The near Y128 pipe begins at X1152, so the first possible same-line support is 7074. The tall Y64 pipe begins at X1248 and the first same-line support is 7113. Player background collision and the vertical pipe entry run before the Piranha check, which tests alternating updates and requires the live normal engine. Record any changed flight phase, observed source plant and first genuine pipe-foot together; reach at the safe camera by 7160 is the objective.

## Bounds

1. Authenticate E608's native `lift-7001-a6` movie and receipt through 7070, E596's original-start control and E602's left-facing source. Read `InitJS`, ordered head/foot/side probes and `MovePiranhaPlant`/`PlayerEnemyCollision`, verify the local ROM hashes, and check actual map columns. Keep the E608 prefix through 7042. Compare fresh long A17/A21/A24/A28/A31 on 7043, 7045, 7047, 7049 or 7052. In a separate comparison use fresh A1 or A3 on 7043, 7045 or 7047, then follow genuine renewed Y176 support with A9 on the first available update through 7064. Measure the short returns first, with up to six additional movies for the supported relaunch. Use Right+B outside the stated jumps. Include the unmodified E608 shore after the lift as control. Allow 38 changed movies and 18,500 native advances through 7088 across the two bounded stages. Verify the actual first near support, plant slots and pace.
2. From at most two distinct new near-foot histories at raw 40 and gap 133, compare only actual supported launches on 7075–7078. Hold A26/A28/A30 and use Right+B otherwise. Include one E596 7076 A28 timing whenever grounded. Allow up to 24 movies and 10,000 native updates through 7115. Use actual tall-pipe supports at raw 40 and gap 133 by 7114. For at most two such states, graft E602's 7114 left turn and 7115 A8 or compare fresh A7/A9 from 7115 when actually supported. Run up to six native tapes through 7160 in 10,000 advances. Measure X and loaded collision tiles, source plant pose/injury, camera and actual safe 7160 footing. Compare E602's 18/16 deficit to a new qualifying motion state using at most 350,000 existing dry brake checks, provided the plant cannot affect its collision window. Separately report the fastest cap-only reach before source if the real plant prevents a valid contact.
3. Pin one real useful gain from original-start FCEUX. If there is a qualifying brake or an actual new Down opportunity, inspect the real entry and its 47/0 destination through the intended room. Require World 8 by 7710, playable 8-1 by 7912 and calibrated displayed axe to score a frame-rule advance.

Preserve movie commands, port two and simultaneous direction masks. Keep bulk output under ignored `local/experiments/E614/`.

## Results

The 51 controller tapes use 31,836 native updates. The unmodified shore matches E608 through 7070. Of the six short hops, only A1 on 7043 renews its dry foot in time for the bounded second launch. Its A9 on 7064 starts from real support and misses the near-pipe top. Four long-jump tapes reach the near-pipe top. A17 on 7045 reaches the earliest one at X1143 on 7075, one update after E596's near support.

From the 7075 near foot, both A28 on 7076 and A26 on 7077 reach the genuine Y64 tall foot on 7113 with raw 40 and gap 133. A left-facing A8 continuation reaches the same X1333 running cap as E602 on the source floor, with force 0 in place of 168. The X1352 source Piranha still occupies slot 4.

| Checkpoint | Frame | X / Y | Raw | Camera |
| --- | ---: | ---: | ---: | ---: |
| E608 shore | 7042 | 1060.5 / 176 | 40 | 927 |
| A17 near foot | 7075 | 1143 / 128 | 40 | 1010 |
| A28 tall foot | 7113 | 1238 / 64 | 40 | 1105 |
| Left-facing source foot | 7151 | 1333 / 128 | 40 | 1200 |
| Piranha collision | 7155 | 1343 / 128 | 0 | 1210 |
| Source deadline | 7160 | 1343 / 128 | 0 | 1210 |

On 7155 all six source continuations touch the X1352 plant while it is at Y136 with its 25-update timer. The tested left-facing movie's player right edge is 146 and the plant's left edge is 145 in camera-relative coordinates. The collision changes the engine from normal play to death. Every tape remains at X1343 on 7160, five pixels short of the mouth. Their constant-cap X would otherwise be X1353 on 7159 and X1355.5 on 7160. The measured source approach carries a different force into the same footing. The plant stops it before an eligible dry brake, and the E602 18/16-pixel benchmark still governs the comparable plant-free root. No candidate qualified for original-start FCEUX or frame-rule timing.

```sh
set -o pipefail
experiment=experiments/E614-four-two-early-shore-second-jump
python3 -B "$experiment/second_shore.py" | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/second_shore.py" --csv | diff -u "$experiment/results.csv" -
```

[Trace receipts and decisive poses](evidence.json) · [Trial results](results.csv)
