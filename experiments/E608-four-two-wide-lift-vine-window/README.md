# E608 · Compare uncovered wide lift heights at the vine

R000 is the displayed-axe reference. E596 first reaches the vine on 7025 and dry shore on 7053. E604's earlier gap-133 line reaches dry shore on 7048–7051. Its A9 is already descending at the first open head column on 7025. Its A10 puts Mario in the west side band on 7023. The measured side correction costs a restart and avoiding it by shifting X alone costs at least 33/16 pixel.

At this running speed `InitJS` selects the same vertical table for either facing and clears both vertical fractions. `RunLargePlatform` checks top collision and then runs `MoveLargeLiftPlat`. On the same update `PositionPlayerOnVPlat` snaps Y to lift Y minus 32. An alternate boarding history that merely reaches the same lift does not change its later launch height. The E286 original-start trace shows physical lift support from 6992 and its platform descends one pixel per update across the older unexplored launch dates. E596's vine also occupies actor slot 1 at camera X992 while the earlier E604 non-vine approaches can have the source plant active at that point. E552 shows the plant-free actor timing on a slower cap line. A different height may reach the vine with enough horizontal pace and a shore on 7052 or earlier, or retain a usable plant-free footing to test alongside E602's brake.

## Bounds

1. Authenticate the original-start E286/E288 lift tape, E596's original-start source line and the E604 paired side/apex controls. Compare actual supported Y, full running X, camera gap, head and side columns, actor slots, and E602's 7151 minimum. Use stock SMB game collision and jump branches. Audit the lift snap before testing new early heights.
2. From the same E596 physical prefix check fresh A on 7001–7004 with A6–13, and on 7007–7011 with A14/A16/A20/A24. Exercise the earlier lift heights and the longer arcs from supported dates adjoining the successful short jump. Include E596 7010 A10 and E604 7006 A9/A10. Keep Right+B outside A through 7070. Allow 55 tapes and 15,000 native updates. Track the first true vine, first dry Y176 shore, west stop, and source plant/slot occupancy through allocation. Compare X and camera at the original timestamps. A held cap, gap 133 and a vine-bearing shore by 7052 qualifies for transfer. One other root can qualify with an earlier or different plant-free cap support by 7054 and actual distinct X/force or plant timing.
3. From at most two qualifying roots inherit E596's near/tall edges and E602's left-facing tall-foot turn. If an earlier genuine near foot allows it, include the single neighboring near/tall release dates from E604. Use at most six tapes and 11,000 native updates through 7153. Compare actual 7151 support, 7160 reach and the camera against E596/E602. For a strictly improved plant-free source state allow one existing exact 7160 brake comparison with at most 500,000 movement evaluations. Use one original-start pinned FCEUX replay for a useful new phase, through the intended 47/0 room if the earlier Down qualifies. Require World 8 by 7710, playable 8-1 by 7912 and the calibrated axe to score a frame rule.

Preserve movie commands, port two and simultaneous directions. Keep bulk observations under ignored `local/experiments/E608/`.

## Results

The 55 controller tapes use 10,990 native updates. The neighboring E604 A9 and A10 controls match all their archived samples. The 7010 A10 control matches E596 through its dry shore. The earlier lift starts use physical support at the same capped X and gap 133 as the archived approach.

| Fresh lift input | Vine | Dry shore | Camera gap at shore | Source plant |
| --- | ---: | ---: | ---: | ---: |
| 7001 A6 | | 7042 | 133 | 7068 |
| 7001 A11 | | 7049 | 133 | 7068 |
| 7001 A12 | | 7068 | 136 | |
| 7010 A10, E596 | 7025 | 7053 | 133 | |
| 7011 A14 | 7025 | 7054 | 133 | |
| 7011 A16/A20/A24 | 7025 | 7055 | 133 | |

Fresh 7001 A6 reaches dry shore at **X1060.5, camera X927, raw 40 on 7042**, six updates ahead of the earliest E604 shore. Its X, running speed, gap, and horizontal force tie E596 on 7053. The X1352 Piranha allocates on 7068, when the camera reaches X992. All 21 capped shores without a vine have the plant by that update.

The 7001 A11 still clears the side at X1013/Y73 on 7023. By the first head column on 7025 it is at Y80 with signed vertical speed +4. A12 hits the west side at X1012/Y68 on 7023 and starts a speed-zero hold. A14 on 7010 clears the first side update and is stopped one update later at X1014.5/Y71. The four new capped vine starts all come from 7011 and trigger on 7025. They retain the same vine actor slot and plant-free allocation as the E596 control and reach dry shore one or two updates later.

The source continuation gate accepted zero new roots. The reference E602 replay reaches **X1349.0, camera X1216, raw 17 on 7160** on its way to a zero-scroll 47/0 latch on 7161. E602's separate full-cap footing needs another **18/16 pixel** in the model for a zero-scroll latch on 7160. E608 leaves that deficit and the frame-rule result unchanged. The earlier shore is a native diagnostic.

```sh
set -o pipefail
experiment=experiments/E608-four-two-wide-lift-vine-window
python3 -B "$experiment/window.py" | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/window.py" --csv | diff -u "$experiment/results.csv" -
```

[Trace receipt and observed poses](evidence.json) · [Lift trial results](results.csv)
