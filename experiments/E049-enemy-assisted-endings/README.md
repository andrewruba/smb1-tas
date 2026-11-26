# E049 — prerequisites for enemy-assisted flag endings

## Completed source/evidence audit

Neither proposed ordinary setup supplies a justified input pilot:

- **8-1:** Kicking the late Koopas cannot lift them over the pipes. Even granting
  delayed group spawning and passage through the first pipe, the second pipe
  leaves more than 328 pixels from the last possible bounce to the shaft. That
  takes at least 132 full-speed updates, versus at most 35 rising updates for
  the generously modeled ordinary bounce. The inventory and bounds are in
  [the retained-state audit](prerequisite-review/README.md) and
  [source review](source-review/shell-flag-prerequisites.md).
- **4-1:** Shrinking changes neither Y nor the obstructed foot/lower-side probes.
  Granting injury at the measured descending Y166 contact still returns through
  foot impedance before flag attachment. The actual route also has no damaging
  enemy near the flag. A powered route with a different pose remains untested;
  see [the damage audit](damage-source-review/README.md).

No emulator or new input history ran. The review checks 14 source/evidence
hashes, 1062 retained damage-state values, 22 enemy spans, 15 transitions and
55 loaded terrain columns. Recheck without emulating:

```sh
python3 experiments/E049-enemy-assisted-endings/check_evidence.py
```

These are bounded prerequisite findings, not proof that all enemy or damage
routes are impossible. Reopen with a usable enemy beyond the second pipe,
a demonstrated enemy-launch operation, or a concrete powered collision pose.
There is no timing gain or record promotion from this audit.

## Hypothesis and scoring

An enemy bounce or damage-related contact might supply the rising flag-shaft
height that the ordinary low-speed jump cannot reach. A full flagpole shortcut
could then repay its earlier setup. This is a prerequisite audit before input
trials, using the verified game source and retained R000 measurements.

Parent record: R000, `movies/reference/happylee-smb-warps-1715M.fm2`, SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
The objective remains an earlier comparable next-level control event, followed
by original-start full-run verification. R000 reaches 8-2 control at 10979;
for the ordinary ending path, the six-interval timer needs to be set by 10685
instead of 10703 to reach the earlier tick. A different ending or clock needs
its own measured comparison; flag contact alone is insufficient.

The two initial read-only questions are:

1. **Late 8-1 enemies:** Can one of the last ground Koopas be preserved, kicked
   or spawned later to supply a rising contact near X6006/Y165–167? Inventory
   actual spawn/contact/unload states, the group-spawn window, intervening
   terrain and ordinary shell movement. Include the setup time and gravity.
2. **4-1 damage:** Does injury or shrinking supply a distinct useful position
   or collision state, beyond the ordinary camera-offset mechanism already
   bounded in E043? Charge power-up acquisition and animation time, and identify
   a concrete reachable contact before defining any trial.

## Initial bounds and evidence

This initial stage launches **zero emulators and zero new input histories**.
It reads the pinned disassembly and the existing E025 complete baseline trace
and loaded terrain. It neither injects a state nor treats an optimistic bound
as a reachable input sequence. Any new gameplay pilot requires its own finite
definition, complete movie prefix, input window and continuation score first.

Relevant prior findings are E017's ordinary 8-1 ending bound, E027's earlier
paired-Koopa discovery, E043's screen-edge/injury bounds, E047's rejected big
upper-probe setup, and E048's demonstrated collision-parity difference. E048
does not establish an advantage for transporting its early Buzzy Beetle; this
audit starts with the late enemy inventory instead.

The setup/runtime remains the pinned Japan/USA PRG0 ROM and FCEUX 2.8.0 NTSC
original PPU for any later validation. All gameplay modifications, if justified,
will be controller inputs only, preserving opposite-direction masks. Source
facts, retained observations and untested alternatives stay separately labeled.

Local working notes are under `local/experiments/E049/`. Compact reviewed
findings and evidence will be retained here. No candidate or timing saving is
claimed by this initial definition.
