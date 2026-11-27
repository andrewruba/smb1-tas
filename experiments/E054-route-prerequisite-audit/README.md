# E054 — Alternate route and timing prerequisites

Parent record: R000. This is an offline source/retained-evidence audit, with
zero new controller histories and zero emulator launches. The initial source
investigation preceded this catalog entry; the definition pins those notes and
their evidence before the combined reproducibility check. No search or emulator
run is represented as having been predefined retroactively.

## Hypotheses and scope

Check five prerequisites before spending more input trials:

- Could 1-2 select world8, or its shared bonus room enter a later room directly?
- Could pause, music dispatch or star-task order remove an ordinary ending wait?
- Could six occupied enemy slots suppress an 8-4 loop and omit the water room?
- Did mutable prospective pipe destinations hide an earlier existing arrival?
- Could six occupied slots preserve the ordinary 4-2 pipe's earlier destination?

The source is the byte-identical local PRG0 disassembly. Evidence is unchanged
R000 and retained experiment observations, with complete paths and SHA-256 pins
in each audit. New input bounds are empty. There are no RNG seeds, new starting
savestates, input mutations or emulator settings to define for this offline task.
The success gate remains correct next-section control earlier than R000, or
the calibrated displayed finish before17868; no source condition alone earns it.

## Separate checks

### Warp selection

[Source and nineteen historical states](warp-selector/README.md) supply only
selector values0/1/4/5 during the ordinary fresh1-2 lifecycle; world8 needs low
bits2. A shared bonus-room shortcut instead needs a demonstrated camera/scroll
unlock before its later destination record. Neither prerequisite is supplied.

### Ending clocks

[Five ending gates and retained pause evidence](ending-clock/README.md) show
ordinary pause freezes gameplay and interval updates together. The minimum
pause costs45 real frames. A pending-music-queue condition is real in the source,
but requires an affordable queue within42 updates of timer expiry; the inspected
R000 and screen-wrap donor states do not have that setup.

### Castle loops

[Loop and slot audit](route-state/README.md) finds a conditional six-slot
dispatcher suppression. Five occupied ordinary slots are insufficient, and the
inspected castle inventory supplies no reachable sixth slot before the relevant
loop. An initial flying-fish queue exception is explicitly retained as a missing
inventory prerequisite. No claim of global route impossibility is made.

### Room-arrival scoring

[Retained-score audit](route-state/room-predicate-audit.md) distinguishes loaded
area identity from the mutable future destination. Its stated scope is123
retained histories /192858 rows and128 selected continuation terminals. This is
not full per-frame coverage of the continuation searches. The combined checker
will verify that the recorded first-hit scores do not change.

### Normal 4-2 object inventory

[The ordinary corridor audit](normal-four-two-slots/README.md) records132 slot
rows,24 allocation/erasure events and12 E017 approach states. The second Buzzy's
spawn window closes at camera1153; baseline's first plant releases its slot at
camera1177, too late. The fifth ordinary slot is therefore missing when a
six-slot destination stall would matter. Source predicts that replacing a vine
parent can preserve its inert child, but input reachability and a useful final
inventory remain unestablished: the child can displace another needed enemy.
This concerns the normal first-pipe corridor, not the parked bonus-roof arm.

The appended [vine lifetime source notes](vine-lifetime/README.md) preserve
the cleanup paths and nearest power-up inventory at all five stock vines.
Its five source pins and generated inventory were checked separately; it adds
no gameplay proof, and is outside the initial eight-artifact combined check.

### Incomplete independent review

A separate agent assigned an independent review of the audit notes was stopped
by an automatic content check. That review was not completed or retried and
provides no validation evidence. Completed source/retained-evidence audits are
recorded separately; no new emulator trial was launched in response.

## Reproduction and outcome

Definition commit: `bb416fa`. The combined check passed after that commit:

```sh
python3 experiments/E054-route-prerequisite-audit/check.py
```

It validates51 distinct source/evidence pins and reproduces eight deterministic
artifacts byte for byte in temporary directories. The separate warp-state table
also matches its pin and contains19 retained observations. No first-hit arrival
score changes. See [RESULTS.md](RESULTS.md) for counts and scope.

The checker neither loads a ROM nor changes game state. Large source traces
remain ignored, local-only prerequisites; compact facts and selected states are
committed here. Zero new input histories, emulator runs or timing improvements
are claimed. The source-supported conditional mechanisms remain useful notes,
with their missing input setups explicitly retained.
