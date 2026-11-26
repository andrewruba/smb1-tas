# E021 — Ordinary-controller completion after obstacle placements

## Verified results

All three finite beams found controller-only routes through a real flag ending
and into the next playable level. Pinned FCEUX replay from the original reset
confirms the native ending and next-level frames:

| Route | Expanded actions | Ending engine4/5 | Next playable start | Reference start | Difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2-1→2-2 | 18928 | 9513 | 10716 | 10485 | +231 |
| 3-1→3-2 | 10776 | 19043 | 19855 | 19212 | +643 |
| 5-2→5-3 | 18360 | 36336 | 37157 | 36926 | +231 |

Total48,064 expansions, within the90,112 declared ceiling. All selected
`completed-level.fm2` movies preserve their parent prefix, reset commands and
controller2 stream. Their verified scope ends at next-level readiness; later
inherited inputs are not a validated full run. This demonstrates successful
completion after the placements, with no timing improvement or R000 promotion.

`python3 experiments/E021-other-vines/finish/verify.py` checks the compact
immutable evidence against local original run artifacts. Beam runs do not
retain per-frame native trajectory traces, so independent FCEUX ending/start
checks must not be described as full native/FCEUX trajectory equality.

## Committed search plan and later extension

The following entries preserve the pre-trial bounds and their chronological
amendment. All planned runs are now complete.

The explicit suffix transfers reached no next level: 3-1's91 entries reached
at mostX2787; 5-2's18 reached at mostX1918. Their differing height, speed,
player size and enemies make blind reference timing unreliable. Before giving
up a live placement, test a separately bounded ordinary-controller route beam.
This is route repair, not a search for another displacement mechanism.

Commit before execution. Parents are the retained original-start
`three-one/candidates/staircase-placement.fm2` and
`five-two/candidates/gap-landing.fm2`, with hashes recorded in the preceding
arm plan and again in each run manifest. Start after safe far-side landings:
3-1 branch18665 X2339/Y176 (small Mario), 5-2 branch35672 X1537/Y176 (fire Mario).
Both are normal mode1/task3/engine8. No savestate reconstruction or RAM writes.

Use eight-frame actions RB, RBA, R, RA, neutral, B, LRB, LRBA. Opposite buttons
remain intact. At each layer restore full emulator states and expand all eight
actions from at most32 retained states. Retain at most2 per bucket consisting
of player state, 8-pixel Y bin, vertical-speed bin, size, and A-held flag. Rank
by worldX + signed speed/8 - 2*max(0,worldY-176), with deterministic path tie
breaking. Exact2KiB RAM dedup is heuristic pruning, not equality of whole
emulator states. Keep full states for all actual continuations.

Reject changed world/level, non-game mode, death engines6/11, and worldY>208;
retain only engine8 nodes between layers. This deliberately excludes deliberate
damage pauses and pipe/cloud routes; it does not prove those routes impossible.
The only success trigger is engine4/5 in the original level. Keep the earliest
such frame within that layer, then neutral for up to1600 frames to observe the
actual next-playable level. Measure actual arrival, including ending costs.

3-1:96 layers, at most24576 expansions /768-frame search horizon.
5-2:128 layers, at most32768 expansions /1024-frame search horizon.
Total ceiling57344 expansions, reported separately from explicit-grid entries.
Stop on the first successful layer or exhausted/lost beam. Export one selected
path per run, preserving original reset/controller2; later inherited suffix is
unvalidated. Automatic direct and restored baseline horizon RAM must match.
All branching is controller input plus full-snapshot restoration.

Use fresh ignored directories:

```sh
python3 experiments/E021-other-vines/finish/search.py three-one --out local/experiments/E021/finish-three-one-001
python3 experiments/E021-other-vines/finish/search.py five-two --out local/experiments/E021/finish-five-two-001
```

Only independent original-start FCEUX replay can verify any selected completion.
No local or full-run saving is assumed; both setups include substantial detours.
The pinned R000 benchmark remains17868 until an actual complete faster movie is
verified under its calibrated finish convention.

## Completion results and extension to 2-1

Both first beams reached real endings and next-level readiness in native
screening: 3-1 ending19043/3-2ready19855 after10776expansions; 5-2
ending36336/5-3ready37157 after18360expansions. Original-start FCEUX checking
is separate and underway. These are slower than reference starts19212/36926.

Apply the same already-defined action/scoring/control policy to the remaining
2-1 live continuation before stopping. Parent
`two-one/candidates/fast-obstacle-jump.fm2`, SHA256
`2e544085126d48a6a0f574b4f9192efad73aa4aa0bd0d919a8f9972d4320f277`.
Branch8852 atX1734/Y176, after the successful later obstacle jump and before
injury. Target world1/level1 (2-2) readiness, including its actual entry area.
128layers, at most32768expansions and1024search frames plus1600neutral ending
frames. The overall declared ceiling becomes90112expansions. Commit before
running `search.py two-one --out local/experiments/E021/finish-two-one-001`.
This extends a bounded route repair; it does not change earlier search inputs
or claim optimality, and no R000 saving is inferred from this different route.
