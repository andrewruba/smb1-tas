# Synchronized ending: a real later shot, no fireworks

The [completed section movie](candidates/synchronized-no-fireworks.fm2) reaches
correct 8-3 readiness at **13185** with the Bullet Bill flagpole glitch,
castle-walk skip and **no fireworks**. This is **147 frames faster than E015's
late 13332 diagnostic**, while remaining **63 frames slower than R000 at 13122**.
The actual lower rightward shot changes from 12275 to 12290; this is not another
attempt to hold Mario around the old unchanged Bill. No record is promoted.

The arm tested **2,192 explicit entries / 2,182 distinct movies** in six finite
batches, within its 6,000-entry allocation. Shared harness/emulator/ROM unchanged;
all controller changes are input-only. No-op and R000 controls pass in each batch. The canonical movie is
SHA-256 `071cf71b30f0576fe64f855eeab300079d30e517bfcb02166520114750323a18`.
[Independent FCEUX replay](../verification/README.md) confirms the section
readiness, direct pole engine, clock 335 and no fireworks. Its trace SHA-256 is
`97eafae80b5d86247e33d710bcafb1162f8fda9915d02bcedd759319edb29e86`.

| Event | Completed diagnostic |
| --- | ---: |
| Final paratroopa loads into slot 0 |12229|
| Slot 1 Goomba clears |12269|
| Lower Bill allocation / accepted rightward flight |12289 /12290|
| First column top / taller column top |12361 /12393|
| Same-prefix direct pole-base arrival, without added waiting |12452|
| Actual Bill stomp |12537, Mario X 3437.3125/Y 173|
| Direct pole engine 5, skipping flag descent/castle walk |12541, clock 335|
| Fireworks counter initialized |12542, 255 (none)|
| Correct 8-3 ready |13185|

The native full-start trace contains no death before readiness. The inherited
8-3 suffix later dies at 13285; this candidate is a validated section setup,
not a completed full-run record. Section targets are distinct from later
movie-suffix behavior.

## Waiting is explicit

This deliberately scheduled diagnostic does not establish natural-pace
synchronization. The selected ledge setup uses 12 Left frames 12230–12241 and 8
neutral frames 12242–12249 to change slot 1 clearance/cannon sampling. After the
taller-column top 12393 it adds LR at 12394, Left 12395–12422 (28 frames), neutral
12423–12448 (26), RB 12449–12480 (32), then Left 12481–12482 (2) before jumping 12483.
Thus 26 frames are explicitly neutral, and 31 are braking/repositioning inputs
after that top. The new pole entry 12541 occurs 89 frames after the same-prefix
unpaused **base** arrival 12452; those are different endpoints, so 89 is not
reported as a pure waiting reduction or a run-time gain.

## Evidence and reproduction

`run-summary.json` pins controls, hashes, all 163 noncontrol readiness successes,
the selected movie and the section/waiting measurements. `screening.csv` retains
one row per explicit entry, including target and ending type; a recorded death
after a target is labeled separately. `selected-events.csv`,
`selected-checkpoints.csv` and `timing.csv` retain the decisive transitions.
Full trials and traces are ignored under `local/experiments/E016/sync-*`.

Run each generator below with a fresh `--out`, then the unchanged
`scripts/try_inputs.py` with that config, a fresh output directory, `--timeout 240`, and seed
`experiments/E015-bill-route-rebuild/double-stomp/candidates/early-chain-paratroopa-slot0.fm2`.
Use the paired read-only observer and a fresh output directory. Later generators
read their named predecessor movies, so reproduce earlier families first.

| Generator | Entries | Horizon | Observer |
| --- | ---: | ---: | --- |
| `ledge_wait.py` |50|12320|`observe.py`|
| `contact.py` |802|12440|`contact_observe.py`|
| `wall_repair.py` |34|12480|`wall_observe.py`|
| `direct.py` |402|12560|`direct_observe.py`|
| `park.py` |38|12450|`direct_observe.py`|
| `launch.py` |866|13430|`finish_observe.py`|

All use branch 12030 and include two controls. The final family uses the full
correct 8-3 predicate from the project timing convention; earlier short screens
are state-retention tests. `python3 experiments/E016-bill-synchronization/synchronized-ending/summarize.py`
verifies hashes/counts/restores and regenerates the compact evidence. The
full-start native timing probe reuses E015's read-only `finish_probe.py`;
the independent FCEUX evidence is archived in `../verification/`.

## Source facts and finite bounds recorded before each family

Plan committed by parent before execution: `2f86eb7`. This arm changes controller
inputs only, using the verified E015 slot 0 setup as a diagnostic seed. A gain over
its 13332 readiness is not a gain over R000 at 13122. Shared harness unchanged.

## Source-backed first family, defined before trials

On the E015 slot 0 seed the paratroopa loads 0 at 12229. The still-live slot 1 Goomba
clears 12244; lower cannon 3 cooldown 3 decrements on 12250,12256,12266 and fires
12274, with accepted right flight 12275. `ProcessCannons` in pinned `prg.asm:5665`
only samples slots 0–2 when each slot is empty; the selection is the slot-indexed
LFSR byte masked by the hard-mode mask. Therefore postponing slot 1 clearance can
skip decrements rather than merely postponing Mario's approach to an unchanged
shot. Expected later slot 1 selections 12285,12289,12296 are hypotheses until a
real controller movie confirms the entire occupancy/cooldown schedule.

At 12229 Mario is grounded on the cannon ledge at X 3059.9375/Y 128 with speed 24.
The first finite family brakes there after the paratroopa has loaded, waits,
then resumes RB. Bounds: brake starts 12230/12231; Left lasts 6/8/10/12 frames;
neutral wait 0/4/8/12/16/20 frames; continuous RB afterward. All A pulses after
12229 are cleared in this short screen so the old fixed contact jump does not
reject a useful changed setup. This is 48 variants plus the seed no-op and R000
controls, 50 explicit entries; branch 12030, horizon 12320. Retain actual lower
right shots, slot 0 provenance, slot 1 clearance and live Mario states. Then rebuild
the floor/paratroopa jump and later wall climb from measured landings, scoring
complete correct 8-3 readiness and the actual gameplay clock/fireworks state.

Priority diagnostic: a shot around 12290/12297 could support a matched pole
contact near 12540/12547, within the 335 clock window, instead of the old 336/six
firework ending. No timing or final-slot result is claimed before replay.


The first 50 trials preserve para 0 and produce accepted lower-right shots 12290
in four inputs, 12297 in one. The selected 12290 state is `ledge-s12230-b10-w8`
(Goomba 1 clear 12268, floor landing 12269, Mario X 3109.3125 at 12290). The 12297 state
is `ledge-s12230-b10-w20` (clear 12275, floor landing 12281). These are actual
projectile timing changes, not completed ending improvements.

## Contact reconstruction family, defined before trials

Retain four delayed-shot prefixes: b 10/w 8, b 10/w 12, b 12/w 8 and b 10/w 20, all with
braking start 12230. Replace the later floor jump with A starting 12290–12314,
hold 8/12/16/20/24/28/32/36, continuous RB otherwise through 12440. The family has
4×25×8=800 variations plus seed and R000 controls, 802 entries; branch 12030,
horizon 12440. Preserve the entire source prefix through 12289. Observe accepted
Bill timing and paratroopa demotion, then retain successful landing states for a
separate walljump/ending repair. The two later trajectories cannot be assessed
by replaying the fixed E015 jump at 12258.


The 802 contact trials retain the delayed right shots and find 34 paratroopa
stomps. Most now occur too far left for their short bounce to reach the first
column. A useful temporary ground state remains in `contact-s2-j12293-h32`:
frame 12344, X 3235.5625,Y 112. The next family is defined before trials: preserve
that movie through 12344, hold RB afterward, and fresh A at 12345 for 1–32 frames.
32 variants plus seed/R000 controls = 34 entries; branch 12030, horizon 12480.
This repairs the observed column-side floor check rather than judging the old
fixed suffix. Retain actual top landings for a later direct-jump continuation.


The 34 repair trials regain the first column top for holds 1–12, ranging from
12361/X 3240.8125/speed 12 to 12377/X 3259.9375/speed 24. Next finite family: retain
holds 1/4/8/11/12, fresh second A starts 12365–12380, held 8/16/24/32/40; RB otherwise.
This is 400 variants plus two controls, 402 entries; branch 12030, horizon 12560.
The direct jump is motivated by the pace-control arm's measured shortcut over
the columns; retain top/ground states and validate actual projectile schedule.


The 402 direct continuations produce 108 taller-column top landings. The earliest
is 12393/X 3294.875/Y 48/speed 40; a lower-speed option is 12395/X 3286.25/Y 48/speed 24.
The fastest same-prefix path reaches the pole base 12452, without added waiting
once on the first column. That base arrival is not a flag or 8-3 time. Matching
the 12290 Bill near 12540 will require substantial added waiting; this must remain
explicitly a diagnostic synchronization rather than a natural-pace claim.

Next finite parking screen, defined before trials: use those two top states;
optionally one LR frame immediately after landing, then Left for 0/4/8/12/16/20/
24/28/32 frames and neutral to 12450. Two states × two LR choices × nine Left holds
= 36 variants plus controls, 38 entries; branch 12030, horizon 12450. Retain grounded,
stopped states on the taller column and measure their exact X before defining
a final acceleration/launch family. Count all parking/braking/neutral frames in
the later comparison against the direct 12452 base arrival.


The 38 parking trials retain two stopped states: fast-top/LR 1/L 28 stops 12444 at
X 3287.5625, and low-top/L 28 stops 12440 at X 3287.0625, both Y 48/speed 0. Next finite
family, defined before execution: preserve each through 12444, remain neutral
until RB begins 12445–12456, run 28–36 frames, optionally replace its final 0–3
frames with Left, then anchor the original three-frame-A air tail to the fresh
jump. This is 2×12×9×4=864 variants plus two controls, 866 entries; branch 12030,
horizon 13430 with complete correct 8-3 predicate. Actual pole engine, gameplay
clock, Bill defeat, fireworks and castle-walk distance will be observed.

Intentional post-top setup is explicit: fast state uses LR at 12394 and Left 12395–
12422, then neutral 12423 until the new RB start; low state uses Left 12396–12423,
then neutral 12424 until restart. These are added braking/waiting inputs relative
to the direct same-prefix arrival 12452, not a claim of natural-pace alignment.
