# Repair the fast cannon approach continuation

**One added Right input on frame 12274 repairs the fast prefix.** The retained
[`candidates/fast-prefix-repaired.fm2`](candidates/fast-prefix-repaired.fm2)
reaches the calibrated 8-3 ready state at **13122**, matching R000, in both the
unchanged harness, a separate native replay from power-on, and root's independent
FCEUX replay. Root also verified full completion at calibrated frame **17868**,
tying R000 (axe handler17867, underwater entry16719). This is a verified complete
alternate setup, with no level-time or record improvement.

The search used **257 explicit entries / 217 distinct movie hashes** in three
finite batches. All ten single-Right/Right+B correction candidates finish 8-2
on the original frame rule. All harness no-op and observer restoration checks
pass. Shared harness, emulator, ROM and game RAM were unchanged.

## Failure and the source-guided repair

The parent is `speed/candidates/fast-cannon-approach.fm2`, SHA256
`d6a4fc5e22d8dca8dce9c9eb9447b2316a3a0f499031b0a6b0945af1292bba37`.
It retains the two-frame-earlier landing at12099 and the baseline lower Bill
flight at12225, but its original continuation does not finish 8-2.

Root's FCEUX trace and this arm's independent native trace agree on the failure:
Mario matches baseline X/Y through12274. The later Left pulse leaves speed40
instead of39, producing a0.8125-pixel lead by12288. At12317 baseline grounds at
X3261.9375/Y192; the fast seed reachesX3262.75 and remains falling. Its original
A12318 cannot jump, so it falls into the pit. The earlier short-horizon
+0.375-pixel endpoint was therefore not a complete improvement.

The differing state is `$0705`, the horizontal acceleration fraction
(`Player_X_MoveForce`), rather than only visible position or integer speed.
At12274 it is212 in R000 and240 in the fast seed. `ImposeFriction`
(`external/smb1-disassembly/src/prg.asm:5091`, pinned source commit
`1cc3c92cbbe8cda44903657f3da332688e806a89`) adds/subtracts fractional friction
before applying carry/borrow to speed. The air friction here is228. The same
Left pulse therefore decrements only baseline's integer speed.

A Right pulse at already capped running speed adds228 to240: the fractional
result becomes212, and the integer result clamps back to40. This changes the
hidden fraction while leaving that frame's X/Y unchanged. All following
movement then matches baseline. The chosen movie adds only Right12274 to the
fast seed; it preserves the entire earlier cannon/Bill setup.

| After frame | R000 | Fast seed | Repaired prefix |
| ---: | --- | --- | --- |
|12274|X3226.4375, speed40, fraction212|Same X, speed40, fraction240|Matches R000 |
|12275|X3228.875, speed39|X3228.9375, speed40|Matches R000 |
|12280|X3241.0625|X3241.4375|Matches R000 |
|12317|X3261.9375/Y192, grounded|X3262.75/Y192, falling|Matches R000 |
|12318|Y188, jump active|Y196, still falling|Matches R000 |
|13122|8-3 ready|Restarted8-2 after death|8-3 ready |

Every sampled movement field matches R000 on every frame12274–13250. Every
watched field, including all six enemy slots and cannon records, matches on
13122–13250. These are explicit native trace comparisons, not a claim that the
whole emulator state is identical.

## Bounds defined before each batch

All entries use the fast seed, preserve the prior Bill setup, and run through
13250. The target requires zero-based world7/level2, mode1, task3, engine8,
area type1, area pointer33, entrance page8: the calibrated 8-3 ready state.
The automatic baseline row is excluded from counts; explicit no-ops are included.

| Batch | Branch | Finite controller family | Entries | Result |
| --- | ---: | --- | ---: | --- |
|`fast-continuation-brake-001`|12271|Clear old Left12275 and LR12288. Left starts12272–12278, holds1–4; LR at12287/12288/12289 or omitted. Other masks unchanged.|112 + no-op =113|No 8-3 target |
|`fast-continuation-late-001`|12289|Replace1–3 masks starting12300–12310 with Left, LR, Right or neutral; other masks unchanged.|132 + no-op =133|No 8-3 target |
|`fast-continuation-fraction-001`|12269|One Right or Right+B mask on each of12270–12274; all other masks unchanged.|10 + no-op =11|All10 corrected inputs reach13122 |

The first family can change the preceding ledge departure by a frame. Its
closest two-frame brake reachesX3262.125/Y192 at12317 but remains airborne.
The second family's added Left12304 hits the wall one frame earlier yet stops
at the same wrongX3262.75. The third family directly corrects the fractional
cause. These are distinct successive repairs, not a single blind grid.

## Evidence and reproduction

- `run-summary.json` pins counts, configs, tools, source provenance, all ten
  successful movie hashes, native probes, and the selected movie hash.
- `screening.csv` has one row per explicit entry and its full-horizon target.
- `selected-checkpoints.csv` retains failed and repaired states from the
  baseline-restore-checked experiment-local observer.
- `comparison.csv` compares selected full-start trace points for R000, the
  failed fast seed, added Left12304, and the repaired movie.
- Exhaustive traces and every successful full movie remain under ignored
  `local/experiments/E015/fast-continuation-*`.

The retained movie SHA256 is
`242b05f969eda0eacd350bfe9eb2bcb4aef54fa87166ccbfdbb8c835d6e83ad9`.
It changes exactly one controller row relative to the parent fast seed:
frame12274, neutral → Right. No movie rows are inserted or removed.

Example reproduction from repository root, using fresh output names:

```sh
python3 experiments/E015-bill-route-rebuild/fast-continuation/fraction.py --out local/experiments/E015/fast-continuation-repro.json
python3 scripts/try_inputs.py --config local/experiments/E015/fast-continuation-repro.json --movie experiments/E015-bill-route-rebuild/speed/candidates/fast-cannon-approach.fm2 --out local/experiments/E015/fast-continuation-repro --timeout 180
python3 experiments/E015-bill-route-rebuild/fast-continuation/observe.py --run local/experiments/E015/fast-continuation-repro --out local/experiments/E015/fast-continuation-repro-observed
```

`generate.py` generates the first family; `late_brake.py` generates the second.
`probe.py --movie <movie> --start 12220 --end 13250 --out <new-directory>` runs a
read-only full-start native trace. `summarize.py` audits the original named runs,
checks hashes and baseline equality, and rebuilds this compact evidence.

Four final full-start probes and three observer replays are verification, not
additional search entries. The first seed probe had a mislabeled extra watch
at `$0405` (enemy4 X fraction); the corrected `seed-probe-002` supersedes it.
No input or emulation changed. No FCEUX was run by this arm. Root ran independent FCEUX next-level and full-run
checks; this arm hashes their manifests/traces in `run-summary.json` and the parent
experiment catalogs them as validation milestones.
