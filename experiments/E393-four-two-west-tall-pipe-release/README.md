# E393 · Leave the earlier west Y80 tall-pipe foothold in 4-2

R000 is the parent. E311 reaches the intended 47/0 source pipe
on 7161, enters the World 8 pipe on 7711 and starts playable 8-1
on 7933. A candidate must reach the live 7152 approach with
X1336.625 or greater, raw speed 40, 132 integer camera pixels
and destination 47/0. Then check the actual source latch by 7160,
the preserved destination through descent, World 8 by 7710,
playable 8-1 by 7912 and the calibrated original-start displayed axe.

## Archived lead

Use E327's western Y80 support from
`local/experiments/E327/body-001/candidates/coast-6-turn-7096.fm2`,
SHA-256 `13020cd532b8089030629b13713d13031fabc96ccca6960d7e7325d7b1dc535f`.
The native trace has X1243.375/Y80 at camera X1130 on 7100,
raw speed zero, cache 1, force 20, facing and moving left,
right blocked, and side timer 16. The same batch supplies eight
western force/cache states at X1243.3125 or X1243.375 with the
same clock and plant slot. E367 and E369 use the farther-east
X1247.375 state. E388 instead starts at Y96. E327 compares four
short western jump recipes from one west state.

The western `root-3-west-0-9` release runs from the same snapshot.
Neutral A leaves Mario at X1242.375/Y76 on 7101 and
X1241.375/Y72 on 7102, with a westward correction on each update.
It survives at X1263.625/Y59 on 7126 and hits the plant on 7127,
when the incoming box reaches X1265.125/Y63. The left edge of
Mario's box must be east of the inclusive plant box, requiring
integer X1267 at that check. A negative-speed takeoff could retain
more of the old X before the side clears. Use `Left+B+A` on 7101,
`B+A` on 7102–7103 and `Right+B+A` on 7104–7109 for the explicit
comparison, with `Right+B` afterward. Check the incoming raw sign
and both side probes at 7101–7103 against the archived neutral
takeoff. The expected extra X could clear the plant. Clearance at
X1267 on 7127 alone grants only X1329.5 at full cap through 7152,
so it cannot constitute a pace pass.

## Bounded check

1. Authenticate E327's archived original-start native controls,
   all eight distinct west supports and the four old west
   release movies. Check the pinned E327 east replay for the
   shared plant identity, clock and box setup. Revalidate actual
   E327 western movement and first fatal updates against E367's
   dry physics and E369's stock plant collision predicate. Read
   the verified `JumpSwimSub`, `X_Physics`, `DoFootCheck`,
   `ImpedePlayerMove` and `PlayerEnemyCollision` branches. Treat
   results outside supported terrain or uncertain box parity
   explicitly.
2. Run the explicit negative-motion sequence in the stock model.
   Separately compare every distinct western root with all
   supported independent dry directions, including simultaneous
   directions. Remain on its initial Y80 footing until a first
   fresh jump on 7101–7107. Zero or left raw motion can remain
   west of the left-side opening. Check the right-side correction
   and a favorable remaining-pace bound before using 7107 as a
   latest launch date. At and after the first jump, allow independent
   steering, A holds and releases, and subsequent fresh jumps
   from verified supports. Check E369's observed plant window
   through 7132 and require actual modeled plant clearance or
   a proven nonoverlapping box through the first crossing. Where
   the plant window is uncertain keep the path for later replay.
3. Apply E388's ordinary forward bound and the E378 joint
   position, held camera and terminal raw-speed bound on each
   layer through 7152. Preserve every passing modeled state
   within eight million exact advances total and 450,000 states
   per first-launch-date layer. Cap the favorable arithmetic at
   400,000 cached states and six million reset checks, with the
   conservative fallback. Show any capped date or excluded
   traffic separately. Preserve a useful explicit clearance in
   the compact model record even if its pace fails.
4. Only exact 7152 pace and camera passes earn changed controller
   gameplay. Use at most four native replays and one independent
   pinned original-start FCEUX verification for a qualifying path.
   Continue any confirmed pass through the timing conditions
   above. Keep both original controller ports and movie commands
   outside the described controller 1 masks. Keep raw evidence
   under `local/experiments/E393/`.

## Result

All eight native west supports match the pinned east replay's
loaded terrain, plant slot, timer and game counter on 7100.
The four old western launches match 106 dry movement and box
updates through their first fatal checks on 7125–7129. From
the still-blocked western foothold with no earlier jump, a first
launch on 7108 already has a relaxed X1335.625 position ceiling
on 7152. The exact search retains the earlier launch window.

The modeled negative launch avoids both early west ejections.
On 7103 it reaches X1243.1875, **1.8125 pixels** ahead of the
neutral A9 control. The reversal reaches raw zero with force
20 on 7104, while the older neutral control has force 228.
By 7126 the lead is only **0.3125 pixel**, at X1263.9375/Y59.
The coming 7127 odd check still has incoming integer X1265 at
Y63, inside the stock live plant box. The explicit check takes
27 modeled advances and gives no live clearance.

All eight roots pass the initial favorable arithmetic. The
independent input comparison takes **1,520 exact advances** and
empties on 7102. The joint position and camera check rejects
1,414 moves before any later launch. There are no out-of-model
tiles, mutable head contacts or plant exclusions in that exact
frontier. The favorable envelope uses 11,875 cache states and
167,706 reset checks without fallback or limits. No 7152 pass,
changed native history or earlier source timing results.

[Compact evidence](evidence.json)

```sh
python3 -B experiments/E393-four-two-west-tall-pipe-release/west_release.py search \
  | diff -u experiments/E393-four-two-west-tall-pipe-release/evidence.json -
```
