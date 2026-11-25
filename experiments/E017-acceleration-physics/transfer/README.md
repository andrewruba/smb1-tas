# Transfer acceleration-state techniques to 1-2

## Completed outcome

The recovery-hop family is blocked by the level geometry. Coasting-force
preparation does create a 1.9375-pixel lead after the clip. The later
[repair work](repair/README.md) carries that state through the roof, Piranha
Plant and return hop in `coast-threshold-return`. Independent original-start
FCEUX verifies 4-1 readiness at 3981 and the complete run at 17,868 displayed
frames, both baseline ties. The local acceleration effect survives; it has
not crossed a frame rule.

## Original recovery-hop plan

Plan before trials. The full-start E017 FCEUX physics trace shows Mario standing
on the exit structure after the 1-2 clip: ground recovery reaches raw speed 25
at 3611 but does not reach 40 until 3628. He faces right throughout that final
stretch, so acceleration uses 228/256 raw-speed units per frame. The emerging
4-2 hypothesis suggests preparing a left-facing frame while retaining speed >= 25,
then jumping right to preserve doubled 456/256 acceleration in air.

Use R000, branch 3609, horizon 4100, complete correct 4-1 target matching E011:
world 3/level 0, mode 1/task 3/engine 8, ground area 1, pointer 194 and entrance 6,
confirmed from the original-start FCEUX baseline at 3981. Prep frame 3610–3621, mask L,
LR or RB, then fresh R+B+A next frame held 1/2/4/8, R+B thereafter through 3643.
Preserve the rest of the movie. 12 × 3 × 4 = 144 variants plus one no-op = 145 entries.
Run the same 145 entries at 3643 for local position/state and 4100 for the full
transition: 290 total explicit trial-horizon entries. Early/walking-cap and
no-mismatch cases are explicit mechanism controls.

Record actual downstream outcome, then independently observe selected local
leaders and repair the activation-turn/return path if the fixed suffix fails.
Earlier X alone is not a time saving; the warp must still select world 4. This
is root's separate transfer arm under its 7000-entry allocation. Shared harness
and all previous experiments remain unchanged.

## Coasting-force preconditioning, defined before trials

The late recovery-hop family found no gain: 144 changes miss 4-1 by 4100 and trail
by at least 47.3125 pixels at 3643. Inspecting one representative will distinguish
ceiling interference from a failed acceleration predicate.

A separate free-state-change hypothesis follows directly from `ImposeFriction`:
while airborne at capped speed 40, Right still advances the fractional force
before clamping speed; neutral skips friction. R000 coasts 3509–3547 with force 196
before the 1-2 approach brake. Add Right to the first N of those frames, preserving
A/B and all other buttons, for N = 0–39. This changes the acceleration remainder
without changing capped horizontal movement during the preparation window.
Use branch 3508 and measure both 3609 (post-clip state) and 4100 (correct 4-1 target).
40 tuples plus a no-op at each horizon = 82 entries. This tests inherited force
through the existing brake/clip sequence, not arbitrary RAM edits. Any further
local lead must survive camera/warp activation and the eventual pipe.

The coasting test changes no X/Y/camera through 3548. N = 9 changes force 196→200
and then changes the clip's one-pixel ejections, yielding +1.9375 pixels from
3590 onward, with camera 2 pixels behind R000. The inherited rooftop jump 3664 is
now too late: Mario already walked off its edge. This is a repairable geometry
failure, not loss of the acceleration-state effect. The original suffix stalls.

Next bounded repair, defined before trials: use retained coast-force-lead.fm2,
branch 3660, clear inherited A 3661–3670 and insert a fresh A 3661–3664 held 1–4,
preserving horizontal inputs. 16 tuples plus no-op; evaluate 3724 (turn/activation
state) and 4100 (correct 4-1 readiness), 34 explicit entries. Retain useful turn
states before defining any coupled activation/return repair.

The one-frame-earlier rooftop jump restores the crossing. At this point the
end-state result was initially interpreted as a warp-activation failure. Next
define a coupled repair on coast-roof-repaired.fm2: branch 3700, horizon 4100. Retain the force prefix and
A 3663 held 2. Translate the existing activation-turn pattern by 0–5 frames, return
hop by 0–6, hold return A 4/6, Down by −2…+6. Use the same original RB/R/R/LR then
Left+A and Left-brake pattern documented in E011; this is a new inherited force
and collision state, not a repeat of E011's original prefixes. 6 × 7 × 2 × 9 = 756 tuples
plus no-op = 757 entries. Score the full correct 4-1 predicate and preserve any
successful continuation; no completed route is assumed from rooftop progress.


The 757-entry activation repair finds no target. A subsequent full native trace
corrects that interpretation: coast-roof-repaired dies on the Piranha Plant at
3701, before the altered turn begins. The earlier rooftop jump lands one frame
earlier, overlapping the plant. Keep this failed grid in the count; it cannot
establish anything about surviving activation alternatives.

One focused survival repair is defined before trials: branch 3660 on the original
coast-force seed, roof jump starts 3661–3663 held 5–24 instead of the previous 1–4.
Clear inherited A through 3690, preserve horizontal inputs. 60 variants plus no-op,
horizon 4100. Longer airborne time may avoid the plant's collision window; if
none survives use the partial force state as a future seed, not a completed gain.
