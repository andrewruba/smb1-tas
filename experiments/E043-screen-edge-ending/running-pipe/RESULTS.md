# Running-pipe pilot outcome

The four committed histories completed from source commit
`d50c5c67ea29bce5c61440715db700d56e35923f`, with a clean worktree recorded by
the harness. The frame4808 launch achieves the predicted running contact and
lower landing exactly. Its fixed recovery then dies to the descending plant.
This establishes a local setup, with no route or timing improvement claimed.

| Entry | First contact / lower landing | Fixed outcome |
| --- | --- | --- |
| noop | Exact R000 | Playable through4900 |
| jump4807 | Foot reset4823; Y128 at4830/X2106.9375 | Too far left; opposite side pushes back outside the pipe |
| jump4808 | Foot reset4824; Y128 at4831/X2111.375 | Interior corrections work; plant collision kills Mario4858 |
| jump4809 | Earlier side reset4822 | Remains outside the pipe |

The selected4808 state isX2104.5/Y118/raw0/cache40/force176 after the first
correction. Left on4825 givesX2105.375/raw0/cache2/force232/moving2.
At4831 the predicted lower landing isX2111.375/Y128, camera1993 and
separation118.375. The following fixed inputs continue rightward corrections.

| Frame | Selected X / camera / separation / raw speed | R000 X / camera / raw speed |
| --- | --- | --- |
| 4841 | 2121.375 /1993 /128.375 /0 | 2148.0625 /2036 /40 |
| 4860 | 2130.125 /1995 /135.125 /0; dead | 2195.5625 /2083 /40 |
| 4900 | 2130.125 /1995 /135.125 /0; dead | 2295.5625 /2183 /40 |

At4841, the selected path is26.6875px behind R000 while gaining16.3125px
of separation. Its first Right+B recovery input still leaves raw0 and performs
one correction; ordinary acceleration starts4842. Plant slot3 begins descending
at4843, reachesY128 on4857, and sets its collision bit from0 to1 at4858,
when the engine changes8→11. Mario remains atY128 within horizontal overlap.
Coordinates after death are retained as diagnostics, not usable progress.

The [selected complete movie](candidates/jump-4808.fm2) has SHA256
`20261b0390b41be797ab5ca4d82cea42f56d7a703a6cfb15a8f789a53ca24d76`.
It preserves the successful prefix and this failed exit; it is not a repaired
or complete run. Any earlier recovery or alternative exit requires a new finite
definition. No extra input history, conditional repair or widened search ran.

`catalog.py` deterministically rebuilds [compact results](evidence/results.json)
and [paired states](evidence/paired-states.csv), reconstructs all four complete
movie hashes, and checks the exact job and toolchain. All515 full snapshots and
26,265 watched values agree internally; the original branch plus103 R000
snapshots,103 noop pairs and five terminal RAM pairs pass. Full-state restored
repeats passed in both workers. There is no changed-movie FCEUX replay in this
pilot evidence. The donor's native startup mismatch is not an agreement claim.

The original README, config, scripts, pins and empty pre-execution results stub
remain frozen as the definition. This separate outcome file and catalog record
the completed work without replacing those original hashes. Ignored full logs
remain at `local/experiments/E043/running-pipe-001/` and
`local/experiments/E043/running-pipe-observed-001/`.

```sh
python3 experiments/E043-screen-edge-ending/running-pipe/catalog.py
```
