# E290 · Jump directly from the last 1-1 pipe to the Y64 stair

E258 verifies a running Y96 landing on 1198 from its jump at 1173,
then a Y48 stair landing on 1217. Its leading flag route reaches the
castle probe one quarter pixel short on 1413. The timer writes on 1817,
one update after the cutoff for playable 1-2 on 2465. R000 starts
playable 1-2 on 2486 and finishes at the displayed axe on 17,868.

The exact E090 surface movie is still at running cap on the last pipe
on 1174 and 1175. The terrain column at X2992 has top Y96, so a Small
Mario right foot can make a Y64 landing from integer X2980. A dry
running-jump projection at 2.5 pixels per update gives X2981.5625 on
1211. It predicts a first Y64 landing from A on 1175 held at least 32
updates, or from A on 1176 held at least 30. This bypasses the Y96
support and changes the last running jump's launch height. The direct
landing and usable next jump require replay.

Use the pinned E090 surface trace and E025 visit-4 columns 179–190.
Relevant verified source is `CheckForJumping`, `JumpSwimSub`,
`ImposeGravity`, `DoFootCheck` and `DoPlayerSideCheck` in `prg.asm`
(4755–4796, 4910–4973, 6664–6696, 11180–11271). The supplied controller
movie remains stock NES input with original commands and controller 2.

## Fixed pilot

Branch after 1174 of E090's `faster-surface-start.fm2`, grounded at
X2889.0625/Y144 and raw and cached speed 40. Start A on 1175 or 1176
for 28, 30, 32 or 34 updates. Use either A alone with neutral through
1211 outside the hold, or Right+B throughout that segment. Preserve
the parent before takeoff. Test 16 changed histories through 1211,
one unchanged and one restored control, at most 1,840 emulated updates.
Observe the first support after launch and preserve actual Y64 support
on 1211 at running cap, with A released, for a conditional continuation.

If the pilot confirms the support, select at most two different movement
states. Group by X, position fraction, speed/cache, facing, moving
direction, force, vertical fractions and collision. Prefer farther X,
then distinct force phases, with schedule ID breaking ties. For each
selected movie, try a fresh A on every update 1212–1216 with holds
1, 3, 5, 8, 11, 14, 18, 24 or 30. Use Right+B through 1278, keeping
the original later inputs. Stop on 1293. Each root has 45 changed
histories plus its own controls, at most 5,065 advances per root.
Compare accepted launch height and frame, Y48 support, the measured
1278 approach at X3148.5 or farther, and any inherited flag contact.
Keep the two-port prefix and both original commands. This stage
varies the approach from the new stair with the flag inputs inherited.

Replay the strongest selected actual route from power-on in pinned
FCEUX and compare complete RAM at every shared update. A new flag
approach can earn a separately defined timing continuation. Score actual
playable 1-2 and displayed axe before claiming any saved time.

```sh
python3 -B experiments/E290-one-one-direct-high-stair/scout.py check
python3 -B experiments/E290-one-one-direct-high-stair/scout.py pilot
python3 -B experiments/E290-one-one-direct-high-stair/scout.py carry
python3 -B experiments/E290-one-one-direct-high-stair/scout.py report
```

Generated configs, candidate exports and full traces stay under
`local/experiments/E290/`.
