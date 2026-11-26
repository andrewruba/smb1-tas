# E044 recovery — Full-speed pipe support and earlier floor contact

**31 entries completed; useful new setup states, no earlier room.** Five changed
histories reach the correct room at16354, tying R000. Their terminal2048-byte
RAM at16420 equals the original R000 pilot control. No full-run saving or new
FCEUX verification is claimed by this recovery stage.

The run used the exact definition at commit
`f3e23408fa403e6a13ad3f98de6af4a80319056e`, with a clean tree. Outputs remain in
`local/experiments/E044/recovery-001` and `recovery-observed-001`. The initial
README, plan, runtime files and all25 definition pins remain unchanged; this
file records the outcome separately.

## Useful measured states

All successful cases jump on16090, avoid the still-flying slot1 Paratroopa, and
preserve R000's X through16167. The first positional difference is−1/16pixel
at16168 in the inherited raised-wall recovery.

| A hold | First pipe groundY128 | X at pipe landing | Raw speed | First post-gap groundY176 |
| --- | ---: | ---: | ---: | ---: |
| 6 | 16103 | 2271.0625 | 40 | 16131 |
| 8 | 16107 | 2281.0625 | 40 | 16132 |
| 10 | 16111 | 2291.0625 | 40 | 16131 |
| 12 | 16114 | 2298.5625 | 40 | 16131 |
| 16 | No pipe landing | — | — | 16131 |

The four16131 landings are atX2341.0625/Y176/raw40, two frames before R000's
16133 landing. The hold8 landing is one frame earlier. These are grounded-state
advances without an X lead; they can permit a fresh jump or earlier facing
preparation. The full-speed Y128 pipe contacts also provide a higher launch
state, distinct from the floor route.

All five inherit Left16134 and jump16135. They subsequently enter the raised
pipe at16184/X2436.125, versus R000's X2436.25 on the same frame, and reach the
same correct room at16354. Their useful early support has not yet been converted
to time saved. The exact full movies are retained in `candidates/`, with hashes
in `evidence/results.json`.

## Other outcomes and scope

The18 cases launching16087–16089 collide with the remaining slot1 Paratroopa
on16089: its collision bit becomes1, Mario's engine becomes11, and ID14 remains.
The six16091 launches reach the next pipe too low and lose speed at16099; none
reaches the target. Jump16090/hold24 misses early support, lands after the gap
at16139 and fails later. The noop reproduces the failing hold5 parent. Thus26
of the31 explicit entries have no correct-room match by16420.

This finite family earns another bounded continuation from the retained pipe
or early-floor states. It does not authorize additional input trials or establish
optimality. No further histories were executed during this stage.

## Reconstructible validation

`catalog.py` reconstructs all31 full movies and the exact harness job, verifies
tool/movie/ROM/source hashes, and rebuilds the compact result and paired-state
artifacts from the completed local evidence. It checks all10,720 full-RAM
snapshots against1,876,000 watched values;336 historical parent RAM pairs
including the branch;58,800 historical watched values;335 noop RAM pairs;
and32 terminal and target pairs. The observer's repeated parent and full-state
restore assertions passed. RAM equality is not proof of whole-machine or
cross-emulator equivalence.

```sh
python3 experiments/E044-upstream-paratroopa/recovery/check_definition.py
python3 experiments/E044-upstream-paratroopa/recovery/catalog.py
```
