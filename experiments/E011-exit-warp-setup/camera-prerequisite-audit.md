# 1-2 camera prerequisite audit

Read-only follow-up, 2026-11-26. No new controller histories, emulator runs or
changes to the original E011 evidence. This checks two proposed reopening
conditions; it does not prove the exit route optimal.

## Initial warp-object parity does not offer a free camera frame

The saved baseline has camera2498, Y112, ScrollLock1 and WarpZoneControl0 after
3544. On3545, Mario moves at raw40 to Y116; the camera stays2498, ScrollLock
clears and WarpZoneControl becomes1. Camera movement resumes3546.

The ordering explains the one locked update. `GameCoreRoutine` runs player
movement/scrolling before the enemy loop (`prg.asm:4080–4102`); the area parser
runs afterward (`4144–4159`). The parser's `ScrollLockObject` sets the lock
(`3134–3138`) at the end of3544. Thus3545 scrolling necessarily sees that lock
before the existing `WarpZoneObject` can clear it. Its Y-low AND Y-high test
already passes on3545 (`5357–5365`). Altering parity alone cannot clear it one
update earlier with this same parser schedule. The later correct warp mapping
still requires control4 at camera2816; control1 is insufficient.

## Existing full-speed clip states do not supply a better camera tradeoff

At3635, baseline X2757.4375 and camera2629 give separation128.4375. Among the
ten non-control E011 approach entries with raw speed40 and the same world/level,
three tie both coordinates. Every other entry has a worse value of
`2*camera_delta - X_delta`: −4.9375, −5, −5.0625, −5.875, −10, −20.875 or
−20.9375 pixels. The exact ties are `j3509-h19-b3549-c1`,
`j3507-h20-b3549-c1` and `j3505-h24-b3549-c1`.

This is only an optimistic distance screen: grant constant full speed, immediate
reversal and the same later geometry. Reaching fixed camera M and returning to
fixed pipe X=Q costs distance `X + 2*M - 2*camera - Q`, so the stated delta is
the reduction. It does not model braking, jumps, plant phase or parser work and
does not exclude slower states with a different useful contact. No retained
full-speed E011 seed provides the proposed lower-separation advantage. A new
source-supported way to create that state would be a prerequisite to another
activation/return family; this audit authorizes no new family.

## Exact inputs to this audit

| File | SHA256 |
| --- | --- |
| `external/smb1-disassembly/src/prg.asm` | `01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137` |
| `experiments/E011-exit-warp-setup/evidence/baseline-trace.csv` | `53a399b5dc0d6dec33c5d850b96f4fa1fdbd4eea959ff31895ea01c904767c1a` |
| `local/experiments/E011/local-001/results.csv` (ignored full screening output) | `006fc2506d1ca81eb69b1508e35ad55c3e8ecbf9de93bb1f8e9d83de7a0d2b2d` |
