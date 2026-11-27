# Acquisition observed; ordinary Bill payoff does not repay it

Exactly two new controller histories were executed from the original R000 prefix.
One acquires the existing mushroom and survives powered through the bounded
horizon. This is a retained setup, not a verified timing improvement.

| Observation | Catch11636 | Catch11637 |
| --- | ---: | ---: |
| Mushroom first collectible |11639|11639|
| Pickup / growth engine9 |11651|not reached|
| Engine8 / powered size0 |11710|not reached|
| First ordinary control update after growth |11711|—|
| End11730 X |1608.8125|1666.0625|
| End11730 Y / raw speed |159 /5|176 /1|
| First failure signal through11730 |none|none|

Pickup is X1609.875/Y127. The59-update growth freezes interval1, but preserves
PreviousA_B_Buttons128 from the pickup input. The first normal-control boundary
at11710 therefore does not supply a fresh A press. Actual11711 begins ordinary
movement; RB recovery then encounters repeated foot/side collision corrections
near the used block, including speed0/ejections on11716–11721. At11730 it is
266.75px behind the simultaneous R000 position. That gap is not a certified
number of frames lost.

The proposed release-A-on-pickup and fresh post-growth jump is preserved in the
[source recovery note](acquisition-source/recovery-source.md), with exact
prerequisites. **It was not executed.** The later affordability check below
means that a cleaner escape alone does not justify another timing pilot.

## Why the old cannon wait is not free acquisition time

The useful lower cannon is X3056. Its rightward shot needs Mario integerX3097
or beyond. Starting at the observed11710 pickup state, even granting instant
2.5px/update and no obstacles requires595 updates to reach that position:
**12305, at least80 frames after R000's first useful flight12225.** The slowdown
we hoped might absorb growth happens after that shot, while Mario waits for
its1.5px/update Bill to travel toward the flag. Delaying the approach also delays
the projectile. A one-pixel-wider powered enemy box does not remove that dependency.

The [joint dependency bound](acquisition-source/cannon-dependency.md) grants
favorable slot/cooldown/RNG, the best inherited projectile fraction and a generous
single ordinary rising lower-Bill bounce. The [contact appendix](acquisition-source/cannon-contact-appendix.md) verifies the
rising-contact requirement and includes both projectile flight and Mario travel:
even this generous route cannot touch the flag before12539,64 frames after R000.
This is too late for the shifted ending opportunity. Its scope excludes a separate ending shortcut,
additional position/bounce writers or altered cannon coordinates; no universal
impossibility is claimed. The same mushroom cannot ordinarily be retained near
the distant cannon and collected after the shot: its1px movement and offscreen
erasure cannot span that gap in the relevant window.

The [geometry/timer audit](powered-geometry/README.md) also establishes:

- Big Mario changes head/upper-side and enemy-box geometry, while feet,
  lower-side and background horizontal probes remain unchanged. Axe recognition
  uses the foot path; size alone does not advance its horizontal threshold.
- The loaded8-4 castle route has no ordinary breakable-brick shortcut. The
  larger enemy box can change a paratroopa contact, but no faster required-room
  route is established by those retained states.
- A59-update timer freeze changes interval and ending-clock phase. Near-baseline
  contact would have clock341 and one firework. The firework counter decrements
  at allocation, so its full visual animation must not be charged as a mandatory
  delay. Favorable phase arithmetic still requires actual contact/ending states;
  Mario-only bounds that ignore the delayed Bill are insufficient.

## Verification and retained artifacts

Pinned native execution used3 episodes,1 restoration control and exactly12,087
updates, with119 replay comparisons. V3 retained80 context snapshots for5 event
references. All1,608 shared baseline field values match existing E025 evidence;
run outputs, all3 complete exports and the selected setup movie pass hash checks.
The [evidence checker](acquisition-pilot/check_results.py) reproduces the event
inventory and [compact checkpoints](acquisition-pilot/checkpoints.csv) offline.
Full RAM and logs remain local-only in `local/experiments/E053/acquisition-001`.

[Selected setup movie](candidates/catch-11636-setup.fm2) is unverified beyond the
native11730 horizon. No full continuation or original-start FCEUX timing replay
was attempted because the intended ordinary Bill repayment fails its prerequisite.
R000 remains17,868 displayed frames. Reopen this powered setup only with a
concrete different payoff; do not expand the catch/recovery grid on the assumption
that the downstream113-frame-equivalent slowdown was available upstream.
