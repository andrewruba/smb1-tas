# Shell route to change the Goomba slot history

This arm creates rightward shells in slots 2 and 3, but the selected slot 3
shell falls into the cannon gap before reaching either Goomba. **2,941 explicit
entries / 2,936 distinct movie hashes** produced no Goomba defeat by a shell and
no measured level-time improvement. The movies below preserve actual shell
creation, not successful Bullet Bill setups. Shared harness, game RAM, ROM and
emulation were unchanged.

The baseline demotes the first jumping Koopa in slot 2 at frame 12059,
X2689/Y167, and the second in slot 3 at 12073, X2719/Y163. A second stomp creates
a stationary shell; contact then kicks it away from Mario. The hypothesis was
to send one into the later Goombas, freeing their slots without Mario's two
stair-wall stops. Slot 3 was preferable because leaving slot 2's original route
alone might preserve cannon countdown opportunities. This was a staged,
input-only search: retain a useful intermediate shell even if Mario is late,
then rebuild its continuation.

## Defined bounds and executions

Each family was written down before its trials. Branch and end frames use the
shared harness's after-frame convention. RB means Right+B; LB means Left+B.
The replacement jump clears other A presses inside the edited horizon.

| Family | Parent; branch → end | Finite input family | Entries |
| --- | --- | --- | ---: |
| `shell-create-001/002` | R000; 12029 → 12130 | LB starts 12030/12034/12038; release 12050–12102 step 4 into RB or neutral. A starts 12036/12039/12042 and holds 1/4/8/16. | 1,008 tuples + 2 no-ops = 1,010 |
| `shell-second-001/002/003` | R000; 12029 → 12150 | A starts 12035–12043 step 2, holds 1/4/8/12. LB starts 12050/54/58/62/66; release 12080–12112 step 4 into RB or neutral. | 1,800 tuples + 3 no-ops = 1,803 |
| `shell-follow-001` | Selected slot 3 shell; 12120 → 12320 | Continuous RB on 12121–12320; A starts 12135–12155 and holds 4/8/12/16/20/24. | 126 jump tuples + uninterrupted RB + no-op = 128 |

Every batch has at most 601 explicit entries. The separate baseline controls,
read-only observer replays and two full-start terrain probes are not additional
search tuples. Harness no-op movie equality, restored baseline RAM equality,
and the observer's established baseline summary/checkpoint/Bill-event controls
passed. `summarize.py` verifies their artifact hashes.

## Actual intermediate results

- The first family creates a stationary slot 2 shell as early as **12083**.
  One retained-in-local candidate kicks it right at 12115.
- The second family creates an earlier rightward slot 2 kick at **12095**:
  `second-j12039-h1-b12050-r12080-rb`, shell X2696/Y184. Its continuation dies
  at 12135, so it is only evidence of shell creation.
- The second family also creates the preferred rightward slot 3 shell at
  **12105**: `second-j12039-h8-b12066-r12096-rb`, shell X2733/Y184 while Mario
  is X2729.125. Inputs are A at 12039 held 8, LB on 12066–12095, then RB.
  It costs substantial Mario progress but was followed rather than discarded.

The selected full input movies are
[`candidates/slot2-right-shell.fm2`](candidates/slot2-right-shell.fm2) and
[`candidates/slot3-right-shell.fm2`](candidates/slot3-right-shell.fm2).
They are headless screening candidates, not FCEUX-verified improvements.

## Why the selected shell does not reach the Goombas

The follow-up exposes a physical barrier before the final stairs. Terrain
screenshots show a gap with an isolated cannon whose top is above the shell.
The slot 3 shell approaches at Y184, below that cannon's top at Y160:

| Frame | Slot 3 shell observation |
| ---: | --- |
| 12105 | Rightward kick, X2733/Y184, state 132 (`0x84`) |
| 12121 | X2779/Y184, now state 196 (`0xC4`: moving and falling) |
| 12125 | Reflects left at X2782/Y186 |
| 12128 | Reflects right at X2781/Y190 |
| 12145 | X2806/Y241, below the playable floor |
| 12150 | Y wraps after passing the bottom; this is not survival |
| 12155 | Original shell is gone; slot 3 has been reused by a Goomba |

All 128 follow-up inputs share that shell trajectory through the reflections;
none reports a shell defeat of either Goomba. Changing Mario's jump after
12135 cannot change a projectile already falling at 12121. The best final Mario
X in this family also has an invalid Y page and is not a retained improvement.

Read-only full-start probes of R000 and the selected seed confirm the terrain
and enemy history. The third nearby enemy is another jumping Koopa in slot 4,
not a Buzzy Beetle. Baseline demotes it at 12089; it then falls into the gap.
In the selected seed it retains its wings and travels left. These observations
do not provide a ready shell beyond the barrier. A materially different launch
height or an enemy route across the gap would be needed before another shell
search is justified; this is not a proof that every possible shell route fails.

## Source facts

The pinned disassembly is `external/smb1-disassembly/src/prg.asm`, commit
`1cc3c92cbbe8cda44903657f3da332688e806a89`.

- `KickedShellXSpdData` (10462) uses `$30/$d0`: **3 pixels/frame**, not 4.
- `ChkForDemoteKoopa` (10665) removes the wings, resets vertical physics, and
  makes Mario bounce upward. `HandleStompedShellE` (10683) changes an ordinary
  Koopa to stationary shell state 4.
- `HandlePECollisions` (10504) kicks a stationary shell on contact and makes it
  face away from Mario. Collision checks require separation before recontact.
- `ProcEnemyCollisions` (10813) recognizes moving shell states;
  `ShellOrBlockDefeat` (10342) sets the victim's defeated bit 5.
- `ChkForRedKoopa` / `Chk2MSBSt` (11823 onward) sets bit 6 when a moving shell
  has no support. `MoveNormalEnemy` / `SlowM` (8335 onward) then applies gravity
  and reduces horizontal displacement from 3 to 1.5 pixels/frame. Side checks
  reflect it at solid terrain. The observed falling shell is slower, not a
  projectile that maintains ground speed across the gap.

## Evidence and reproduction

- `run-summary.json`: counts, selected movie hashes, per-run provenance and
  hash-verified local evidence references.
- `screening.csv`: one row per explicit entry, shell observations and ending
  state. Blank death fields alone do not establish survival.
- `selected-shell-events.csv` and `selected-checkpoints.csv`: selected creation
  and continuation states, including their baseline comparisons.
- `terrain-baseline-checkpoints.csv` and `terrain-seed-checkpoints.csv`: compact
  all-six-slot full-start trace evidence. Screenshots and exhaustive logs stay
  under ignored `local/experiments/E015/shell-*`.

`observe.py/.lua` are experiment-local read-only observers derived from E014.
A shell event is a change in an observed state, not a CPU breakpoint. If a shell
already exists at the branch, the first observed frame is labeled `kicked` even
though it is not a new kick. Baseline restore checks cover the established
summary, checkpoints, Bill events and RAM; the new shell-event rows are hashed
but not separately compared by that restore check.

To reproduce a batch, generate a fresh config with `generate.py --part 0/1`,
`second_koopa.py --part 0/1/2`, or `follow.py`, each with `--out <new-config.json>`.
Run `scripts/try_inputs.py --config <config> --out <new-run>`; the follow family
also needs `--movie experiments/E015-bill-route-rebuild/shell/candidates/slot3-right-shell.fm2`.
Then run `shell/observe.py --run <run> --out <new-observed>` from this experiment's
path. `terrain_probe.py` replays from power-on with optional `--movie`,
`--start 12075 --end 12200 --out <new-probe>`. `summarize.py` verifies and compacts
the recorded run directories above. No shared harness modification is needed.
