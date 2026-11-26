# E043 — Screen-edge ending

## Hypothesis and objective

The [2026 walkathon submission](https://tasvideos.org/10180S), published as
[6972M](https://tasvideos.org/6972M), attributes a 21-frame improvement in 4-1 to
skipping the castle entry. The [2014 author explanation](https://tasvideos.org/4409S)
describes repeated block pushes that move Mario toward the right screen edge,
followed by a marginal flagpole interaction. [MrWint’s mechanics explanation](https://tasvideos.org/5862S)
connects screen wrap and a subsequent block collision with ending the castle-walk phase.
These are attributed source claims, not observations of the donor in this project.

This first stage replays the donor without changing its inputs. It measures the
cost of building separation, the flag interaction, the actual ending trajectory,
and the next 4-2 control state. R000 is a separate unchanged benchmark. A useful
result is a reproducible, specific controller mechanism and its actual setup
states; there is no transfer or time-saving claim. The relevant frame-rule deficit
for a transferred setup remains unmeasured.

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

Exact commands after the root commits and authorizes this definition:

```sh
python3 experiments/E043-screen-edge-ending/observe.py --check
python3 experiments/E043-screen-edge-ending/observe.py --parent donor --out local/experiments/E043/donor-001
python3 experiments/E043-screen-edge-ending/observe.py --parent r000 --out local/experiments/E043/r000-001
```

Outputs, complete RAM dumps, logs and replay job inputs stay in ignored
`local/experiments/E043/`. A failure preserves its manifest/error and does not
expand the scope. `--check` parses/pins/serializes only and never starts emulation.

## Results and conclusion

Defined, not executed. Zero changed-input histories and no new record.
[results.csv](results.csv) is intentionally empty until observation. Compare the
donor’s section-relative setup and ending durations, not its absolute movie clock,
with R000. A native repeat proves local determinism; independent pinned FCEUX and
calibrated full-run timing remain necessary for any eventual improvement claim.
