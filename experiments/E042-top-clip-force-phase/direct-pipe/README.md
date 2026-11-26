# E042 tall-pipe contact witness

This four-entry pilot asks whether the fast upper route can enter the lower edge of the tall pipe at X1152, land on its body at playerY144, and accumulate camera separation while staying below the Piranha. It is a mechanism witness, **not a predicted time saving**. The prior upper route retained +47.875px versus E017 until its7056 side collision; an actual new landing is the prerequisite for designing a faster recovery.

No trials ran before definition commit `7ebfbac`. After root and independent review, all four fixed histories and their unchanged observer completed. The [plan](plan.json), exact [inputs](inputs.json), [configuration](config.json), full parent hash, historical controls, observer and dependency pins remain the original definition.

The full parent is [`upper-a6901.fm2`](../direct-gap/candidates/upper-a6901.fm2), SHA `b064c054df99490da00db4b0c70efa9636bce9168c457aaa465e7a1cc3345a1e`. Branch7044 is grounded at X1109.3125/Y176, raw/cache40, force156, facing/moving1, camera997. Its unchanged-input [full-RAM observation](../direct-gap/pipe-geometry/RESULTS.md) establishes this actual route's terrain and plant phase. Root independently [verified the upper approach in FCEUX](../evidence/verification-upper.json) through7056.

Exactly four explicit complete histories are defined:

| ID | Fixed inputs through7110 |
|---|---|
| `noop` | Full inherited movie unchanged. |
| `ordinary` | Preserve7045. ReleaseA7046, hold freshA7047–7072, then clearA7073–7110. All other bits remain inherited. |
| `contact-a` | LB7045–46; RBA7047; LBA7048; RBA7049–51; shared contact tail below. |
| `contact-b` | LB7045–46; LBA7047; RBA7048–51; shared contact tail below. |

The shared tail is **RB7052–59, LB7060–61, B-only7062–7085, freshRBA7086 for one frame, thenRB7087–7110**. Contact edits replace only L/R/A and preserve B/all other bits. The ordinary control edits only A. All movie headers, commands, controller2, prefix through7044 and suffix after7110 remain unchanged. Complete exported movies are reconstructed and hashed before gameplay. Opposite directions are preserved if present; no normalization is introduced. The fixed macro does not adapt if an earlier predicted state fails.

The setup horizon ends7110; every entry then plays the original suffix through8000. The target requires actual correct8-1 control with world7/level0/mode1/task3/engine8/areaType1/pointer48/entrance0. Source-pipe entry and correct warp room are recorded separately. A partial position lead or wrong destination is not a time gain.

## Source basis and measured constraints

Small Mario uses head(X+8,Y+18), feet(+3/+12,Y+32) and sides(+2/+13,Y+24), verified in `prg.asm:11132–11143,12295–12359`. Actual loaded columns1152/1168 contain pipe tops18/19 atY160 and bodies20/21 atY176/192; row144 is empty. Clearing the near side requires playerY≤135, and a descending foot probe atY133–135 takes `ImpedePlayerMove` before ordinary landing (`prg.asm:11180–11238,11547–11587`).

The two source-derived launches predict X1138.875/1138.6875 at7056/Y137, remaining below the premature side thresholdX1139. First foot reset is predicted7059/Y134 at pre-X1146.375/1146.1875. LB7060–61 then neutral directions are predicted to preserve moving2, produce positive corrections and reach the left-side-supported Y144 landing7065 at X1151.25/1151.0625, raw/cache0, facing/moving2, timer16. These are **unmeasured predictions**.

The measured slot0 Piranha is X1160/Y136 through7077, then begins descending7078, one pixel every two frames. Its box offsets are(+3,+14,+13,+20), and enemy collision runs on odd movie frames here (`prg.asm:7836–7850,9717–9774,10467–10518,12025–12040`). Proximity only guards starting ascent from the lower endpoint; it cannot postpone this already-raised plant's first descent. The fixed B-only interval predicts twenty +1px background corrections through7085, reaching X1171.25/1171.0625 while staying below the plant. FreshA7086 is intended to start after horizontal separation from its box. Every support, correction and survival condition must be observed.

The primary gates are actual contact/landing, repeated positive X corrections with camera timer, accepted7086 jump, plant survival, and full state7110. E017's exact7110 comparator is X1226.375/camera1094/separation132.375/Y84/raw40. Retain distinct useful landing or offset states even if the fixed recovery is slower or the later inherited suffix fails. No optimized LR recovery is included in these four entries.

## Controls and execution

There are four unique explicit histories, including one noop, plus two automatic harness controls. The exact observer replays these same four, with automatic baseline/repeat restoration. It changes only the existing worker's full-RAM window to7045–7110; no inputs are added. Expected checks are48,756 prior watched values,48,756 noop values, the full7044 branch,66 prior and66 noop full-RAM pairs,330 full snapshots, and five terminalRAM/target pairs. Full savestates restore controller-derived states only; there are no RAM/ROM writes. Exhaustive snapshots remain ignored; compact controls/results and useful full movies stay here.

```sh
python3 experiments/E042-top-clip-force-phase/direct-pipe/check_definition.py
python3 scripts/try_inputs.py --movie experiments/E042-top-clip-force-phase/direct-gap/candidates/upper-a6901.fm2 --config experiments/E042-top-clip-force-phase/direct-pipe/config.json --out local/experiments/E042/direct-pipe-001 --timeout 180
python3 experiments/E042-top-clip-force-phase/direct-pipe/observe.py --run local/experiments/E042/direct-pipe-001 --out local/experiments/E042/direct-pipe-observed-001
```

Stop at the exact defined family. A useful actual landing can justify a separately defined faster recovery, but does not authorize more trials here. Root owns Git, global metadata and FCEUX; this arm owns only `direct-pipe/`.


## Observed outcome

**Both contacts achieved the predicted body foothold and safe plant exit.** Each avoided the premature7056 side hit, took the first foot correction7059/Y134, and landed7065/Y144 at X1151.25 (`contact-a`) or1151.0625 (`contact-b`). Both had raw/cache0, force252, facing/moving2, collision253, camera1034 and sideTimer16.

B-only7066–7085 supplied exactly twenty successive+1px corrections. Mario remained groundedY144, the camera remained1034 and the timer refreshed to16. At7085, separation reached137.25/137.0625, exceeding the ordinary source-pipe requirement of132 integer pixels. FreshA7086 was accepted after moving beyond the plant, and both stayed alive through7110. This demonstrates offset recovery; it does not establish an earlier destination.

| History | X7110 | Camera | Separation | Y | Raw speed | Later inherited outcome |
|---|---:|---:|---:|---:|---:|---|
| `noop` |1159.1875|1044|115.1875|105|21|Dies7699; no correct warp.|
| `ordinary` |1234.625|1124|110.625|112|0|Next pipe hit7095; dies7343.|
| `contact-a` |1197.5|1047|150.5|162|24|Dies7193; no correct warp.|
| `contact-b` |1197.3125|1048|149.3125|162|24|Dies7195; no correct warp.|

The fixed contact-a witness is28.875px behind E017 at7110, with a different height and slower speed. The B-only interval deliberately proves the lower path; it is not optimized recovery. The ordinary passage retains raw40 until the next pipe7095 and lands7082 atX1204.3125/Y112, so its full movie is also retained as a useful distinct route.

All controls pass:48,756 historical values,48,756 noop values, full7044 branch,66 prior and66 noop full-RAM pairs,330 snapshots, five terminal/target pairs and exact reconstruction of all four movies. [Compact results](evidence/summary.json), [landing states](evidence/landings.csv), [twenty corrections per contact](evidence/body-corrections.csv) and [selected full movies](candidates/manifest.json) are checked by `catalog.py`.

The retained7065 files are diagnostic2048-byte CPU RAM, explicitly **not serialized full NES states**. Complete original-start movies are pinned so a future search can replay to7065 and save an in-memory full native savestate. The runner's `savestate.persist` is a no-op. Full RAM remains ignored under `local/experiments/E042/direct-pipe-retained-states/`.

These four new histories have native evidence only. Parent FCEUX verification does not verify the changed continuation. No added recovery variants, adaptive repairs or new input trials were run. A faster exit can now be defined from the actual measured landing.
