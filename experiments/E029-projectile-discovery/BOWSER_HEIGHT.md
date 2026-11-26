# E029 — Bowser projectile height continuation, before execution

The 42 held-B trials completed. Only `hold-66977` damages Bowser, once at
67044 (HP5→4); its single shot and the original three-shot control agree on
that damage event. The earlier 68 single-pulse trials changed the later running
speed, so their misses alone did not isolate collision geometry. Holding B fixes
that confound for the successful 66977 case.

Observed near misses motivate one finite vertical continuation. Shots66974,
66976 and66978 pass horizontally through the seam between Bowser's two objects,
but their Y is below both collision boxes. The successful66977 projectile meets
the left side first, explodes, and cannot reach the seam. Source permits a second
HP decrement within the same enemy loop, but neither this mechanism nor a
two-hit projectile has been observed.

Define57 entries: one unchanged parent control plus56 variants. Parent is the
same pinned warpless3728M movie (SHA256 in `bowser-height-plan.json`), branch66949,
horizon67130. Preserve all original directional/controller2/reset inputs. Clear
A from66950 through67007, insert a fresh A hold at66956 lasting4,8,12,16,20,24,28
or32 frames. Clear B from66950 until one selected shot66973–66979 inclusive,
then hold B continuously through67117. Original A resumes67008. This tests eight
jump heights against seven nearby projectile phases without editing game state.

These57 are conditional continuation entries, including controls and repeated
movies. The32-frame A/66977 shot reproduces the already-tested held-B history;
its repeat is counted. Total initial123 plus conditional57 =180 entries,
within the defined128/256 ceilings. No further family is implicit.

Score actual births, HP decrements per frame/projectile, overlap and Mario
survival. Retain a real two-hit state for original-start FCEUX CPU-hook replay.
A hit alone does not establish a faster warps route; the legitimate Fire Mario
setup remains from an external warpless research parent. If the family produces
only misses/single hits, retain the bounded negative and geometry, not an
impossibility claim.
