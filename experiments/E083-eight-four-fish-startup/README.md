# E083 — Change the departure from the 8-4 fish-room entrance

## Hypothesis and objective

R000 gains control in the fish room at frame 16354, X3128/Y144 with zero horizontal speed. It uses a one-update hop on 16356, leaves Right released on 16371, lands at X3145.6875/Y144 on 16376, then jumps from that support on 16379. It reaches the normal raw speed cap of 40 at X3165.75 on 16386. Camera X3345 loads water destination 2/0 on 16515. The return reaches the pipe on 16549 and playable water on 16719.

The decorative pipe begins at X3120. Its Y176 top supports Mario at Y144 until X3148.9375. X3152–3167 has floor at Y208, and the raised floor from X3168 has top Y160. A grounded running schedule may change horizontal acceleration and depart on a single running jump that clears the step. Alternatively, adjusting the first hop and ground preparation could give the upper pipe approach enough position, fractional force, or clearance to turn back earlier. `GetPlayerAnimSpeed` can reset low horizontal speed on a skid. `X_Physics` selects caps and friction from the grounded/airborne state, facing, moving direction, and running timer. `LandPlyr` clears vertical speed and movement force after support. `ScrollHandler` uses integer motion plus the prior relative X to decide how far to scroll. These are source facts. Achievable support, motion and transition timing require playback.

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

Both initial batches finished. Twelve changed hop histories tied R000's X3165.75 at 16386. The best ground-departure state at the same update was 4.875 pixels behind. The best ground history later reached X3253.75/Y96 with speed40 on 16424, seven pixels behind R000. The two inherited controls reproduced water selection on 16515, pipe latch on 16549 and water control on 16719. No changed history loaded water within the observation window.

The initial generator replaced R000's Right+B on 16423 with neutral in the jump histories. At 16424 the best changed hop had already fallen to speed24 and was one pixel behind. That missing input biases the later comparison. Preserve 16423 in the next batch so the startup routes can be scored with the intended handoff.

## Restore the ledge control and change the first jump phase

Retest the hop family with R000's 16423 mask. The furthest first-hop parents tied the cap checkpoint with the same 16356 launch. An earlier or later launch could move the landing relative to the decorative pipe's right edge and permit a different running jump. In the new phase family, select 16355, 16357, 16358 or 16359 for the first jump with LR+A, R+A or R+B+A, held for one to three updates. Use Right on subsequent airborne updates, compare neutral or Right at 16371, and retain the same second-jump pattern with a Right+B then Left preparation, a fresh input on 16377–16381, and 30 held updates. Leave 16423 and the full later input history unchanged. The two batches cover 1,007 changed histories after filtering duplicates and the inherited control. The V2 preflight rejected the combined config because it exceeds 1,000 trials. Splitting keeps the same input set with separate restorations. The furthest defensible handoff needs either more than X3165.75 at cap or a distinct clearance that survives to the outbound pipe. At 16514 the stock run is X3456.875/camera3344, so 1/8 pixel can suffice for the next scroll under the same conditions. An earlier load still needs an actual pipe latch by 16548.

```sh
python3 experiments/E083-eight-four-fish-startup/phase.py
python3 scripts/try_inputs_v2.py --config local/experiments/E083/generated/phase-preserved.json \
  --out local/experiments/E083/phase-preserved-001 --timeout 240
python3 scripts/try_inputs_v2.py --config local/experiments/E083/generated/phase-new.json \
  --out local/experiments/E083/phase-new-001 --timeout 240
```

## Follow-up and independent replays

The 647 restored-ledge histories and 360 new first-jump histories completed. Three restored-ledge histories tied the stock water load, pipe entry, and water control. The new first-jump phase family reached no water load. Its furthest state at 16386 was X3149.625/Y115, 16.125 pixels behind R000. No changed history led R000 after the acceleration checkpoint or earned a return repair.

Replay two unchanged selected exports in pinned FCEUX from the original start. The ground route omits the initial jump and later reaches the first high pipe, seven pixels behind by 16424. Verify its local checkpoint through 16445. The hop route's only changed row adds B during the stock coast on 16371. Verify its equal transitions and calibrated finish through 19000, including the ending. The hashes for the exact exports are recorded with the compact evidence.

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 scripts/measure_timing.py \
  --movie experiments/E083-eight-four-fish-startup/candidates/ground-departure.fm2 \
  --limit 16445 --out local/experiments/E083/fceux-ground
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 scripts/measure_timing.py \
  --movie experiments/E083-eight-four-fish-startup/candidates/hop-tie.fm2 \
  --limit 19000 --out local/experiments/E083/fceux-tie
```

Both replays completed their intended windows. All 270 shared state comparisons match the native checkpoint values. The ground departure reaches X3253.75/Y96 at speed40 on 16424. The hop route reaches playable water at 16719, the internal axe at 17867, the displayed finish at 17868, and the late ending at 18757. Its three axe-neighborhood images match the original calibration byte for byte. There is no earlier transition or full-run finish among the 2,186 changed trials.

Run `python3 experiments/E083-eight-four-fish-startup/catalog.py` to rebuild the [compact evidence](evidence.json) from the local-only run directories.
