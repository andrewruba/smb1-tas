# E027 — Support boundaries and long rides, before execution

The initial147 entries completed. They expose real platform-supported states
and−1 horizontal carrying, but none of the changed trajectories has a confirmed
route gain. This supplement uses42 of the45 remaining initial entries, bringing
the discovery allocation to189. It tests different support boundaries rather
than expanding the first families' endpoint-X grid. No conditional512-entry
followup allocation is consumed or automatically authorized.

> This is the preserved pretrial plan. The high-byte rejection prediction below
> was corrected by full-RAM and CPU evidence; see the completed findings in
> [README.md](README.md#confirmed-unusual-state-grounded-support-above-the-screen).

## Source and observed reason

The1-2 ascending lift continuously changes its Y byte without changing its
vertical high byte (`MoveLiftPlatforms`,10143–10153). Positioning a supported
player subtracts32 with borrow into player Y-high (11042–11064). At the next
collision pass `CheckPlayerVertical` rejects player Y-high other than1 and
sufficiently offscreen boxes (11070–11082). Thus support may be lost when the
lift carries Mario above the screen, while the lift itself wraps its Y byte.
This is a source prediction, not a demonstrated persistent teleport or shortcut.
The initial left-braked lift trajectories prove continued contact through3540
at Y118. A stop-and-ride policy can reach the higher boundary without spending
its input on repeated jumps. Observe head/background collision as well as lift
position: an overhead tile can change the state before platform processing.

The8-4 moving platform gives the player an actual−1 pixel on left-moving frames.
The first ride family loses contact within12 frames while the platform is still
moving left. Braking before landing changes the relative landing position and
speed, so it can test whether a stable ride survives to the rightward phase.
A safe carry or unusual camera correction may be useful research even when
its waiting cost makes this setup slower than R000. Do not treat stale
`Platform_X_Scroll` bytes during room loading as actual carry.

## Exact input families

Both use the original R000 movie and pinned hashes described in the main README.
All reset/controller2 data and rows outside these windows remain unchanged.
`boundary_generate.py` validates both finite configs, each21 distinct movies.
No input trials have run under this definition yet.

- **Lift boundary, branch3491/end3740:** one no-op, plus brake lengths12,16,20,24,28
  crossed with L,LB,LR,LD. Apply the selected complete mask from3492 for that
  length, then neutral through3740. No A. This produces20 changed inputs.
- **Carry boundary, branch15642/end15860:** one no-op, plus Left starts15643,15647,
  15651,15655 crossed with holds4,8,12,16,20. Neutral before and after the Left
  pulse throughout15643–15860; no A or B. This produces20 changed inputs.

The branch3491 state was already independently observed and supplied in the
first plan. Branch15642 is the unchanged R000 original-start prefix before the
platform landing; the runner pins the full movie and restores the entire
emulator state there. All diagnostic RAM will be recorded after every frame.

## Metrics and limits

Track genuine support and platform identity each frame, maximum uninterrupted
support, actual carry displacement, platform phase and wrap, Y-high transitions,
collisions, camera movement, later reattachment and survival. Separate position
updates and state changes from rendering artifacts and area initialization.
A useful new effect must survive subsequent frames or create a concrete new
route/setup. Record total frames spent reaching it; a later state is not a gain.
Any continuation family needs its own exact plan and root GO before execution.

No additional initial entries beyond the remaining192 ceiling or automatic
repair search is authorized by these results. Independent FCEUX verification
will cover selected outcomes if an unusual state is found. Full-run timing stays
unmeasured unless a complete repaired movie is tested.

After root reviews and commits:

```sh
python3 experiments/E027-object-discovery/boundary_generate.py
python3 experiments/E027-object-discovery/boundary_run.py lift-boundary --out local/experiments/E027/lift-boundary-001
python3 experiments/E027-object-discovery/boundary_run.py carry-boundary --out local/experiments/E027/carry-boundary-001
```

The separate driver uses the original unchanged per-frame RAM observer; earlier
configs, driver, worker and observed evidence remain intact.
