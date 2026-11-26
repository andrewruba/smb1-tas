# Independent review of donor wait384

The completed run reaches **five occupied ordinary enemy slots at frame 7624**, but Mario dies at **7697**, before the camera reaches the pole or castle. There is no observed slot 5 pole-to-star replacement, castle star, or EndFrenzy effect in the original attempt.

This review reads only the completed `donor-wait384-001` observation and verified source definitions. It performs no emulator work or input edits. `run.json` reports 9,400 completed frames, 9,401 Lua yields, and 2,133 full-RAM samples. The saved trace hash matches the manifest. The sampled prefix has 202 historical full-RAM pairs / 413,696 byte comparisons; these controls do not extend into the changed wait.

## Inventory and contact events

| Frame | Measured event |
| --- | --- |
| 7469 | Parent checkpoint: Mario X3416.5/Y64, camera 3177. Lakitu and two Spinies occupy ordinary slots. |
| 7496 | Slot2 egg born at X3501/Y32. Mario has stopped at X3426.4375/Y64, camera 3188. |
| 7594 | Slot2 lands at X3500.5/Y184, moving left at raw speed −8. |
| 7624 | Slot4 egg born at X3434.5/Y32. All five ordinary slots now hold Lakitu plus four Spinies. |
| 7626 | Floor Spinies in slots 0/3 exchange horizontal directions, consistent with their ordinary collision branch. They do not stack. |
| 7682 | Slot4 lands on the stair at X3434/Y56, moving left at raw speed −8. |
| 7688 | Slot4 enters falling state 1 after walking off its stair support. |
| 7697 | Mario enters death engine 11. Slot4 is X3427/Y64; Mario remains X3426.4375/Y64. |

At the first five-slot frame, the ordinary slots are:

| Slot | Object | X | Y | State | Raw horizontal speed |
| --- | --- | ---: | ---: | ---: | ---: |
| 0 | Spiny | 3248 | 184 | 0 | −8 |
| 1 | Lakitu | 3434.6875 | 40 | 0 | −18 |
| 2 | Spiny | 3485.5 | 184 | 0 | −8 |
| 3 | Spiny | 3237.5 | 184 | 0 | +8 |
| 4 | Spiny egg | 3434.5 | 32 | 5 | 0 |

Five ordinary slots coexist with Mario still in normal engine 8 for 73 frames, 7624–7696 inclusive. The death frame has internal counter 154 and saved bounding boxes Mario `[241,84,251,96]`, slot 4 `[242,78,252,84]`; the boxes touch at Y84. This supports contact with the new stair Spiny as the cause. No CPU collision hooks were added, so this is an after-frame RAM interpretation rather than an instruction trace.

## What did not happen

The camera never exceeds 3188 before death. Lakitu remains in state 0; no observed state 1 retreat marks EndFrenzy. Slot5 is inactive throughout the continuous sampled range 7300–9400, and StarFlagTask stays zero. Consequently there is no observed ID48→49 replacement or ending transition. This run proves the five-slot inventory can form at the stop, not that it can be carried to CastleObject.

The later frames must not be counted as continued survival on this approach. The death sequence reaches engine 6 at 7931, engine 0 at 7932, and clears the enemy slots during reload at 7934. Control resumes at the checkpoint at 8102. A new five-slot formation at 8358 belongs to that restarted section. The terminal frame 9400 is normal play at X1679.3125/camera 1585, not the castle approach. Power-on samples1–32 are likewise excluded from gameplay inventory metrics.

## Evidence

`analysis.json` contains source/file hashes, 13 pre-death event frames, 25 decoded checkpoints with exact position units and full-RAM SHA256 values, and the explicit summary predicates. The original trace contains every full-RAM snapshot from 7300 through9400, plus frames 1–32.

- Trace SHA256: `725c845d952db701777715728ee651922af39b58db9389191978bc79f633a341`
- Movie SHA256: `17d9f131527f414ff86be02694c8824c346b2d5ce33a488903011614fb71ee0f`
- Analysis SHA256: `c539a7bb0ee16ce0e0468a2640245b1596f6bf8860edc4b5e5db052874c286ba`

No new timing improvement or overwrite mechanism is claimed from this run.
