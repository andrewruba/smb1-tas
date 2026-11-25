# Tighten contact with the existing baseline Bill

Plan before trials: keep R000's complete cannon/slot history and alter only the
last column departure. This tests whether Mario can meet the existing Bill at
an earlier valid collision edge without entering a fireworks window. It is a
contact-phase control, not an earlier projectile-spawn claim.

Branch12395 (before the observed12396 top landing), horizon13250 with the full
correct8-3 target. Clear A12396–12480 and place a fresh A12410–12422 held1–12.
Four horizontal policies: original inputs; continuous Right; continuous RB;
original through12409 then RB. Preserve all later inputs.13×12×4=624 variants
plus explicit no-op =625 entries. The original jump starts12417 and holds3.
This changes launch speed/fraction and vertical phase together rather than
assuming the old braking still matches a new jump.

Use unchanged shared harness and E015's read-only micro observer to classify
pole engine, actual clock, fireworks, survival and ready time. No-op/restoration
must pass. Retain earlier local contacts even if the frame rule absorbs them;
independently replay any promising complete route in pinned FCEUX.

The625-entry screen finds no readiness before13122. The only two entries tying
13122 reproduce R000 (no-op and its exact original jump). The selected A12412h5
stomps the Bill12469, two frames earlier, and triggers direct engine5 at12474,
one frame earlier, with clock338/no fireworks. However, its Y163 pole contact
lands Mario on the block top instead of retaining the castle-walk skip; Mario
walks toX3554.9375 and8-3 begins13248. Direct engine5 alone is insufficient.
A full-start read-only native probe confirms the Bill stomp and lost skip.

Follow-up defined before trials: use that seed and the neighboring A12411h7
seed, retaining their A shapes and old steering. Insert R orRB pulses starting
12413–12447 by2, length1–3, preserving A. This is2×18×3×2=216 variants plus R000
no-op and each seed control =219 entries. Branch12395/end13250. The first seed
is X3441.25/Y165 at12472, so small added airborne acceleration could move pole
contact into the lower valid height window. This is a hypothesis until observed;
retain the actual ending type and next-level target, not just an earlier bounce.

The219-entry refinement yields14 entries reaching8-3 at13248,204 without the
target by13250, and only the explicit R000 no-op at13122. Seven seed-equivalent
or altered entries retain the earlier12474 contact, all with the castle walk.
Across both batches:844 entries; no new movie retains the full skip and a
readiness tie or gain. This bounds only the listed jump and steering families.
The source `PlayerEnemyCollision` checks `FrameCounter` parity before collision,
so eligible stomp checks occur on alternating frames; fractional gains must
cross an actual eligible contact, not merely move the projectile forward.

Reproduce the configs with `generate.py --out PATH` or `refine.py --out PATH`,
then run the unchanged `scripts/try_inputs.py` using R000. `summarize.py` checks
exact normalized-config reproduction, controls and trace hashes and builds the
small catalog. Observations use E015 `double-stomp/micro_observe.py`; the retained
candidate's detailed trace uses E015 `double-stomp/finish_probe.py`. This local
negative-control result is native-screened, not separately FCEUX-certified.
