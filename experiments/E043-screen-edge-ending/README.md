# E043 — Screen-edge ending

## Hypothesis and objective

The [2026 walkathon submission](https://tasvideos.org/10180S), published as
[6972M](https://tasvideos.org/6972M), attributes a 21-frame improvement in 4-1 to
skipping the castle entry. The [2014 author explanation](https://tasvideos.org/4409S)
describes repeated block pushes that move Mario toward the right screen edge,
followed by a marginal flagpole interaction. [MrWint’s mechanics explanation](https://tasvideos.org/5862S)
connects screen wrap and a subsequent block collision with ending the castle-walk phase.
The published 21-frame comparison belongs to the walkathon category. The donor's
mechanism is now independently observed below; its saving has not transferred.

This first stage replays the donor without changing its inputs. It measures the
cost of building separation, the flag interaction, the actual ending trajectory,
and the next 4-2 control state. R000 is a separate unchanged benchmark. A useful
result is a reproducible, specific controller mechanism and its actual setup
states; there is no time-saving claim. For R000's same ending/loading path, the
earlier timer-arm threshold is5914, nine frames before5923. A transferred setup
must satisfy its actual ending, clock and loading gates.

## Original movie and bounds

The complete [original movie](source/mars608-happylee-10180S.fm2) is by **Mars608
and HappyLee**; [provenance](source/provenance.json) records its original download,
archive and movie hashes. It contains 24,429 input rows and uses a disconnected
second controller. The downloaded FM2 says `emuVersion 22020`, while the publication
names FCEUX 2.6.4. That discrepancy is recorded without rewriting the header.
This is a walkathon donor, not a newly claimed NTSC warps record. No ROM is included.

[plan.json](plan.json) defines two permitted unchanged observations, `donor` and
optional `r000`. Each starts from its original full movie and runs at most through
input frame 13,000. Observation begins at the first normal 4-1 control state and
ends at the first correct underground 4-2 control state, or the fixed bound.
No input is changed, generated, substituted, or exported. All simultaneous
Left+Right and Up+Down masks are preserved. A tiny local parser accepts the donor’s
empty disconnected P2 field; the shared harness otherwise requires two pads.
For R000, parsed inputs must exactly equal the shared parser’s result.

The bounded input harness is not used to generate trials because this stage has
zero edited histories and dynamically locates the two section boundaries.
The worker reuses the established E028 watch list and native full-savestate
observation pattern. The pinned toolchain, ROM, source, original movies, parser,
worker and definition are checked before execution. No shared tooling is changed.

## Observation and controls

The native observer records every frame from 4-1 control through 4-2 control:
player position/fraction, camera, side timer, speed/cache/force/facing, pose,
collision flags, screen-relative X, clock and ending tasks, enemy slots, and all
2,048 RAM bytes. Seven size-sensitive probe positions and loaded bytes are
reconstructed **after the frame**. These are not claims that a particular collision
instruction executed. `events.csv` retains every 4-1 after-frame timer-16 sample,
ending-state transitions and screen-relative wrap candidates. Consecutive timer-16
samples do not by themselves prove separate reset instructions.

The original 4-1 branch uses a full native savestate. An unchanged repeat must
match the restored RAM/counter, every watched row, every full RAM snapshot, probe
rows, next-section time and terminal RAM. R000 additionally must reproduce 4-1
control at 3981 and correct 4-2 control at 6584. Its known flag engine-5 transition
is 5424; StarFlagTask 2 begins at 5550. These are comparison points, not donor
frame predictions. Full snapshots preserve both sides of any decisive transition
for a later independent FCEUX replay and executed collision hooks.

Original commands, executed from the committed definition (the exact pinned README is preserved in [evidence/initial/README.md](evidence/initial/README.md)):

```sh
python3 experiments/E043-screen-edge-ending/observe.py --check
python3 experiments/E043-screen-edge-ending/observe.py --parent donor --out local/experiments/E043/donor-001
python3 experiments/E043-screen-edge-ending/observe.py --parent r000 --out local/experiments/E043/r000-001
```

Outputs, complete RAM dumps, logs and replay job inputs stay in ignored
`local/experiments/E043/`. A failure preserves its manifest/error and does not
expand the scope. `--check` parses/pins/serializes only and never starts emulation.

## Results and conclusion

The unchanged original donor reproduces the screen-edge ending in pinned FCEUX.
At frame 7585 it grabs the flag at X3593.5, Y44, camera3351: separation242.5.
At7647 the climbing switch adds14, giving separation256.5. Executed hooks show
an offscreen mask255, a left-edge clamp to3351.5, and a collision correction to
3350.5 with collisionbit0 cleared. StarFlagTask reaches2 on that same frame.
This establishes the donor mechanism. The separate running-pipe pilot below
tests one transfer prerequisite, not a complete transferred ending.

| Event | Donor (FCEUX) | R000 (native, exact restored repeat) |
| --- | ---: | ---: |
| 4-1 control | 5136 | 3981 |
| Flag contact | 7585 | 5424 |
| Castle-walk engine5 | 7646 | 5424 |
| StarFlagTask2 | 7647 | 5550 |
| StarFlagTask3 | 7946 | 5891 |
| StarFlagTask4 | 7978 | 5923 |
| Correct underground4-2 control | 8642 | 6584 |

Flag-to-StarFlagTask2 takes62 donor frames versus126 in R000. Their countdowns
also differ:299 versus341 frames from task2 to task3. Their entry-to-flag/setup
trajectories differ substantially. These are different-category observations,
**not a transferable64-frame or106-frame saving**. The author's21-frame claim
compares walkathon versions; it is not an improvement over R000.

This observation stage had zero changed-input histories: one external original donor and one
original R000 benchmark. Four native original-start attempts comprised the failed
unadapted donor, successful R000 observation, unchanged donor prefix diagnostic,
and failed strict power-on adapter. One restored section repeat completed for
R000 (2604 frames ×121 watches and2604 full RAM pairs). One canonical original-start
FCEUX donor replay observed13000 complete RAM frames and the executed ending hooks.
No candidate or record was promoted.

The unadapted native donor failed to reach4-1 by13000. Its first RAM/watch difference
from FCEUX is frame3; native1–40 instead match FCEUX2–41 exactly. The sameStart42
lands on a different interval phase, and normal1-1 control is216 instead of196.
A separately committed playback adapter used existing `emu.poweron()` before the
unchanged original row1. Its strict gate matched42 complete RAM frames, then
stopped at43: only sprite-shadow addresses$022c/$0230 differed (native0, FCEUX248).
All121 watched fields agreed there, but the full-RAM requirement was not waived;
no later native donor claim or adaptive correction followed. Both diagnostic
source manifests retain their actual dirty flags and checked dependency pins.

Compact evidence and checks:

- [Timing and executed hook summary](evidence/observation-summary.json),
  [event table](evidence/timing-events.csv), and
  [wrap hook states](evidence/wrap-hook-summary.csv).
- [Native diagnosis and scope](evidence/native-diagnosis.json),
  [prefix definition](prefix-plan.json), and [strict adapter definition](adapter-plan.json).
- Root-owned FCEUX verification and original full traces remain separate; full RAM,
  logs and mismatch snapshots are local-only. Native donor compatibility remains
  unverified; FCEUX is authoritative for the observed donor mechanism.

Run `python3 experiments/E043-screen-edge-ending/catalog.py` to validate the
preserved historical definition, original movies, all observation sources,
counts, timing and hook evidence. The original `observe.py --check` pins its
pre-outcome README; the catalog explicitly validates the preserved copy instead.
The adapter/prefix checks retain their separately pinned files. A running-route
transfer still needs an affordable measured setup and an earlier next-section
boundary; no such saving is claimed by this observation stage.

## Four running-pipe contact trials

The separately committed [running-pipe pilot](running-pipe/RESULTS.md) completed
four fixed controller histories, including an unchanged R000 control. The4808
launch reaches the predicted interior landing at4831: X2111.375/Y128, camera1993,
separation118.375. Its subsequent corrections reach4841 atX2121.375 with
separation128.375, gaining16.3125px of separation while losing26.6875px of
progress against R000. The fixed recovery dies to the descending plant at4858.
The adjacent launch controls stay outside the pipe.

The selected full movie preserves this native-observed setup and failed exit.
All515 full snapshots,26,265 watched values, historical R000 comparisons and
restoration controls pass. These are four new fixed entries (three changed
movies), separate from the unchanged source observations above. No changed-movie
FCEUX check, recovery expansion or faster completed section is claimed.

## Scoped transfer bound

The [source-derived cost bound](offset-cost-bound.md) closes further ordinary
running-pipe recovery for this high-grab ending. It grants ideal contacts,
friction, support and recovery, but still requires at least126 charged updates
to build the needed camera separation. Including only a generous startup cost,
the earliest flag grab is5487 and the earliest StarFlagTask4 is5920. That misses
the required5914 boundary by six frames. The calculation uses the actual clock
phase and accounts for the fact that later contact reduces the displayed clock.

This is a bound on ordinary small-Mario movement with unchanged startup/timer
phase and the donor-style high-grab ending. It does not exclude powerup/injury,
other position or camera writers, different loading paths, or a different ending
contact such as the165–167 band. It is not an emulator search or global optimality
claim. The separate [low-contact audit](low-contact-source.md) covers simple
Y162–164 substitutions. No additional controller trials ran for either audit.

Run `python3 experiments/E043-screen-edge-ending/offset_bound.py` to reproduce
the pinned source/trace and exact-arithmetic checks. The successful foothold,
failed fixed recovery and verified published mechanism remain available as
evidence if a different mechanism changes these assumptions. E043 closes with
no frame-rule or calibrated finish saving; R000 remains the record.

## Other ending prerequisites

The [follow-up source audit](followup-source.md) checks an8-3 transfer, a simple
right-side flag approach, and the apparent injury timer exception. In8-3, the
camera position needed for the wrap has not loaded the castle's star object.
Setting task1 cannot start timer conversion until the camera catches up and
that object loads, consuming the apparent ending benefit before setup costs.
The simple over-pole/right-side route also fails its height/alignment gates.

Injury does call the controller during shrink animation, but the size-change
flag blocks movement in most of those calls: only0–3 moving updates remain
before ordinary timers resume. The audit corrects the tempting39-update
interpretation and records its scoped cost estimate. All three checks use
existing evidence and source; they add zero input trials or timing claims.
