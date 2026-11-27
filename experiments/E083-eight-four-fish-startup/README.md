# E083 — Change the departure from the 8-4 fish-room entrance

## Hypothesis and objective

R000 gains control in the fish room at frame 16354, X3128/Y144 with zero horizontal speed. It uses a one-update hop on 16356, leaves Right released on 16371, lands at X3145.6875/Y144 on 16376, then jumps from that support on 16379. It reaches the normal raw speed cap of 40 at X3165.75 on 16386. Camera X3345 loads water destination 2/0 on 16515. The return reaches the pipe on 16549 and playable water on 16719.

The initial decorative pipe and adjacent floor support Mario at the same height. A grounded running schedule may change horizontal acceleration and depart on a single running jump. Alternatively, adjusting the first hop and ground preparation could give the upper pipe approach enough position, fractional force, or clearance to turn back earlier. `GetPlayerAnimSpeed` can reset low horizontal speed on a skid. `X_Physics` selects caps and friction from the grounded/airborne state, facing, moving direction, and running timer. `LandPlyr` clears vertical speed and movement force after support. `ScrollHandler` uses integer motion plus the prior relative X to decide how far to scroll. These are source facts. Achievable support, motion and transition timing require playback.

E039 and E063 change the turn approach after the startup, E067 changes the outbound launch from the earlier high pipe, and E073 changes fish births and contacts. This experiment changes the initial departure before any of those branch points. A leading position or changed camera load earns a bounded return test if the inherited suffix fails. Success is correct playable water by 16718 and a calibrated displayed finish below 17868 after original-start pinned FCEUX verification.

## Fixed initial scope

- Use the original R000 stock-game input prefix through 16354 in the pinned native search core. Only controller 1 masks from 16355 through 16423 may change. Keep the entire later R000 input sequence and original commands.
- **Hop family.** Start with LR, RB or LRB. Start the first R+A jump on 16356 for 1, 2 or 3 updates, with Right between pulses. At 16371 use neutral, Right, Right+B or B alone. Try a second fresh A on 16377, 16379 or 16381, with 27, 30 or 33 held updates. Use Right on the first 17 updates of the second jump as in R000. On the two preceding updates, use Right+B and then Left or Right. Retain the exact controls separately.
- **Ground departure family.** Start with Right+B, LR, or LRB. Also test a single initial LR followed by alternation between LRB and RB starting on 16365, 16368, or 16371. Try a fresh jump on every row 16370–16384, held for 25, 29 or 33 updates, with or without Left immediately before launch. Continue R+B for the first 17 jump updates, then release the horizontal buttons to compare with the inherited outward jump. Retain one nonjump history per ground preparation.
- Run 648 hop and 531 ground histories through 16738, with one automatic reference and one restoration control per batch. The respective update ceilings are 265,954 and 221,026. Record the startup checkpoints, prospective water load, actual pipe latch and correct playable water. Run output stays ignored under `local/experiments/E083/`.

```sh
python3 experiments/E083-eight-four-fish-startup/generate.py
python3 scripts/try_inputs_v2.py --config local/experiments/E083/generated/hop.json \
  --out local/experiments/E083/hop-001 --timeout 240
python3 scripts/try_inputs_v2.py --config local/experiments/E083/generated/ground.json \
  --out local/experiments/E083/ground-001 --timeout 240
```

## Results

Pending the fixed initial comparison.
