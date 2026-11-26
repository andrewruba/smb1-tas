# E042 ordinary second-pipe continuation

The ordinary first-pipe passage keeps raw40 until it reaches the taller pipe atX1248 on7095. This exact two-entry definition tests one source-derived jump over that pipe and its plant. It preserves a faster alternative route for later ideas; it does **not** predict recovery of the missing camera separation or a run-time gain.

No trials ran before definition commit `427aaf3`. The exact two histories and unchanged observer have now completed with all controls passing. The original scope was branch7082, mutation end7141 and inherited horizon8000. The full parent is [`ordinary.fm2`](../direct-pipe/candidates/ordinary.fm2), SHA `fd06a942ee42395cb609cf66f48dda032b913c6b01c006c2196ae5d5d1a112b7`. This is the actual complete ordinary history, not a state transplanted from contact-a. Its measured7082 state is groundedX1204.3125/Y112, raw/cache40, force116, facing/moving1, camera1092, separation112.3125, previousAB64 and vertical dummy184. The ordinary history has native evidence; the separate contact-a FCEUX verification does not verify it.

The two unique complete histories are:

| ID | Inputs |
|---|---|
| `noop` | Full inherited movie unchanged. |
| `prep-j7084-h14` | **LB7083, freshRBA7084–7097, RB7098–7141.** |

Only L/R/A can change. B and all other bits, header, commands, controller2, complete prefix through7082 and suffix after7141 remain inherited. Exact full movie reconstruction and masks are checked by `generate.py`; simultaneous opposite directions are not normalized. There are two explicit histories, including one noop, plus two automatic harness controls. No alternate launch, contact or adaptive repair is included.

The actual ordinary7082/7095 buffers show pipe tops18/19 atX1248/1264,Y96 and solid bodies20/21 throughY192. Adjacent blocks atX1216/1232 and1280/1296 have topsY144. With small-Mario sidesY+24, top clearance requiresY≤71; feetX+3/+12,Y+32 support a top landingY64 through pre-collision integerX1276. The measured slot1 plant is X1256/Y72, upper/lower72/96, speed−1/move0, timer34 at7082 and6 at7110. Its box is worldX1259..1269/Y86..92 while raised. Collision runs on odd movie frames here. These actual inputs and bytes are pinned in [source evidence](source-evidence.json), [branch state](evidence/branch.json) and [loaded geometry](evidence/geometry.csv).

The verified source's ground facing/friction and fresh-jump branches (`prg.asm:4735–4802,4890–5050`) predict that LB7083 costs only1/16px, retains left facing in the jump and permits the fourteen-frame A hold. The predicted playerY on eligible overlap frames7099/7101/7103/7105/7107 is51/48/47/49/53; the player box's bottom remains≤85, above plant top86. First descending ground is predicted7111 atX1276.75/Y64/raw40, with left foot1279 still on the pipe. These are **unmeasured source predictions**, not emulator outcomes. Plant collision/movement and background support source anchors are10467–10518/9717–9774 and11180–11332/12295–12359. The rejected short near-apex contact is not part of this definition.

Primary observations are actual jump acceptance, side/plant clearance, top landing, retained speed and state7141. Comparable E017 at7141 isX1303.875/camera1171/separation132.875/Y84/raw40, pinned from the unchangedk0 trace. Retain a useful actual landing or faster passage even if separation remains near112 or the later tail fails. Play the inherited suffix through8000 and score actual correct8-1 control: world7/level0/mode1/task3/engine8/areaType1/pointer48/entrance0. Record source entry and correct warp room separately; earlier contact alone is not a time gain.

The observer replays the exact completed job and same two histories with full-state restoration and repeated baseline. It changes only the existing read-only snapshot window to7083–7141. Expected checks are46,818 prior watched values,46,818 noop values, full7082 RAM,28 prior and59 noop full-RAM pairs,177 snapshots, and three terminalRAM/target pairs. No RAM/ROM writes or new controller inputs are introduced. Full snapshots and logs remain ignored; useful complete movies and compact outcome evidence will stay here.

```sh
python3 experiments/E042-top-clip-force-phase/ordinary-second-pipe/check_definition.py
# Only after root review, commit and GO:
python3 scripts/try_inputs.py --movie experiments/E042-top-clip-force-phase/direct-pipe/candidates/ordinary.fm2 --config experiments/E042-top-clip-force-phase/ordinary-second-pipe/config.json --out local/experiments/E042/ordinary-second-pipe-001 --timeout 180
python3 experiments/E042-top-clip-force-phase/ordinary-second-pipe/observe.py --run local/experiments/E042/ordinary-second-pipe-001 --out local/experiments/E042/ordinary-second-pipe-observed-001
```

Stop after these exact two. Root owns Git, global metadata and FCEUX. This arm owns only `ordinary-second-pipe/`; the independent recovery search belongs to `interior-search/`.


## Observed outcome

The new jump passes the second pipe at full speed. LB7083 yields raw39/force164; freshA7084 is accepted and returns raw40/force108. Measured playerY on plant-overlap frames7099/7101/7103/7105/7107 is51/48/47/49/53, exactly matching the source prediction, with no plant collision. First top landing is **7111 atX1276.75/Y64/raw40**, camera1164 and separation112.75. Its exact state and complete movie are retained.

Raw40 continues through7133, but the subsequent drop does not preserve the destination setup. Camera first reaches1217 on7132, changing pointer47→66 before the7134 pipe collision atY136. At7141, the candidate isX1330.5625/Y147/raw2, camera1222, separation108.5625 and pointer66. The inherited suffix dies7233 and never reaches the correct source entry, warp room or8-1 by8000. Position ahead of E017 at7141 does not qualify because destination, speed and geometry are wrong.

| History | First ground from7095 | X7141 | Y7141 | Raw speed | Camera | Pointer | Later outcome |
|---|---|---:|---:|---:|---:|---:|---|
| `noop` |7095,X1235.8125,Y112|1244.375|64|16|1131|47|Dies7343.|
| `prep-j7084-h14` |7111,X1276.75,Y64|1330.5625|147|2|1222|66|Dies7233.|

Checks cover all24 historical definition pins, both exact complete movies,46,818 historical and46,818 noop watched values, full7082 branch,28 prior and59 noop full-RAM pairs,177 snapshots, and three terminal/target pairs. [Compact summary](evidence/summary.json), [screening](evidence/screening.csv), [top landing](evidence/landing.csv) and [retained movie](candidates/manifest.json) are regenerated by `catalog.py`. The7111 RAM file is diagnostic2048-byte CPU RAM, not a serialized full machine state; replay the complete movie from original start to reconstruct a full native savestate.

The result is a useful faster upper passage with insufficient camera separation. It has native evidence only and is not a completed run improvement. No additional timing, contact or recovery variant was executed.
