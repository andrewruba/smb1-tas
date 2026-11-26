# One-shot collision-phase discovery at Bowser

The initial 12 firing entries reproduce facing0 speed -87/16 and facing3
speed -122/16. Original-start FCEUX verifies both table indices and all 2 KiB RAM
over 39 frames per selected case. Jumping with LR+B preserves facing0 instead
of the grounded facing3 update; crouching prevents the shot. These effects
change projectile movement, not Mario's horizontal speed.

The unchanged Bowser observation supplies an actual two-part target: slots1/3
are Bowser/original+duplicate, HP initializes to5 at67006. The original ordinary
rightward fireball fired66977 hits at67044, decreasing HP only once. Both fireball
slots are inactive at66949, so a new isolated shot can distinguish one projectile
hitting twice from two projectiles hitting once each.

## Exact family, before changed trials

Research parent remains HappyLee/Mars608 warpless3728M, original-start SHA256
`a9a3403b639cd30bd06d721ebb44449555ac64f979d95b3ce1c77642bc4ba423`.
This is a controller-obtained Fire Mario setup on an attributed external research
route, not a competitive R000 prefix. Branch66949; horizon67130.

Define68 entries: inherited noop, no-shot control, and66 single-shot timings.
Clear only B during66950–67117; for each timing, insert B on one frame in
66961–67009 inclusive (49 values), or67100–67116 inclusive (17 values). Preserve
all A/directions, every other row, controller2 and original reset. The first
window changes the approach-shot vertical phase; the second samples shots near
the target from the other side. Actual inherited facing, availability, background
collision and ending freezes may reject a shot or prevent contact. That is an
observed limit, not a forced favorable setup.

Score accepted fireball births, raw speed/facing, projectile and both Bowser
bounding boxes, first enemy collisions, each HP decrease and survival. An HP
drop of2 in one frame is only a candidate until instruction hooks show the same
projectile's collision loop visited both halves. Ordinary right/left shots are
controls; faster malformed-facing shots require their own real reachable setup.

The initial allocation becomes81 entries:12 firing, one unchanged observation,
and68 one-shot probes (within128). No further family is implicit. A real multiple
hit can earn a separately defined part of the256 follow-up allowance. No finish
or main-route saving is claimed; the unchanged parent already reaches the axe
while Bowser remains alive.

The separate `bowser_run.py` reuses the immutable native RAM observer and parser,
with full-state restoration and direct/restored sequence checks. Original configs,
drivers, and evidence remain intact. Exact hashes are in `bowser-plan.json`.
