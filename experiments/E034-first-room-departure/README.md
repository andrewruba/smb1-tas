# E034 — Earlier running departure from the first 8-4 entrance

## Hypothesis and evidence before trials

Parent R000 is the original-start17,868-frame warps movie, SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
Read the project workflow, progress, frame rules, current trick setups, toolchain,
game code, acceleration reference, E006 hypotheses and harness guide before
forming this finite family. Root handles commits, catalog updates and independent
FCEUX; this experiment never changes shared tools, ROM or emulator.

The already-recorded original-start FCEUX baseline is
`local/experiments/E025/fresh-r000-001/trace.csv`. At15223 Mario is grounded at
X40/Y80 with zero speed/force. R000 uses LR15224, a tiny hop15225, reaches walking
speed24 at15244, then lands atX70/Y112 on15253. RB15254, Left15255 and a second
hop15256 reach speed40 on15263. Every later active X step through the first pipe
is2.5px apart from the expected four-page maze loopback. Thus retiming only the
last jump or Down cannot manufacture the needed horizontal lead.

The first-room entrance has distinct geometry from E004/E017's final-room
startup. `L_CastleArea6` (`levels/objects.asm:89–92`) begins `$05,$32`, `$06,$33`,
`$07,$34`: three solid rows beginning atX0, atY112/128/144 with lengths3/4/5
tiles. They supply descending player support atY80/96/112. In particular,
walking off the first ledge can encounter the intermediateY96 ledge, which the
baseline first hop clears. This geometric decoding is a source fact; the exact
new grounded frame and affordable acceleration still require emulator evidence.

`X_Physics` (`prg.asm:4991–5048`) can select the running cap on ground with RB
while facing/moving state differ, doubling friction. `GetPlayerAnimSpeed`
(`5055–5085`) can instead clear speed below11 during a mismatched-direction
skid. Ground movement changes facing after the physics selection. The proposed
ground departure and delayed LR/RB alternation aim to exploit these ordered
states on a different landing, not simply repeat the old final-room tiny-hop
grid. Parallel experiment E035 examines a related policy on final-room geometry;
its completed254-entry family finds no leading prefix. That negative is relevant
but does not establish the intermediate step's timing in this distinct room.

Hypothesis: omitting the initial hop permits an earlier useful ground contact,
running-cap boost and later jump, leaving enough horizontal lead for an earlier
first-pipe entry. This is untested. Earlier falling, a higher speed byte, or a
dead inherited continuation alone is not a run-time gain.

## Exact99-entry initial family

Branch after15223; common horizon15980. Parent inputs/reset/controller2 remain
unchanged except the explicit controller1 windows below. Full-state native
restoration and no-op/direct-repeat checks are required. LR/UD masks remain
intact. All entries, controls and repeated histories count; no adaptive search.

- One inherited no-op.
- One pipe-window control: original startup, with Down added on15740–15748.
  Original A/B and other bits are preserved. Those original rows have no
  horizontal input, so this is a dedicated Down opportunity without grounded
  Down+direction filtering.
- One plain ground departure: LR15224, RB15225–15305, no A in that window,
  plus the same Down window.
-96 delayed-hop entries: LR15224; RB until a selected alternation start
 15230/15232/15234/15236. Then alternate LRB,RB beginning with LRB until
 a fresh RBA jump on one of15240–15251 inclusive. Hold RBA for1 or4 frames,
 then RB through15305. Add the same Down window15740–15748. All prior A pulses
 in15224–15305 are replaced by this definition. Original input resumes15306.

`generate.py` reconstructs the99 exact movies and pins parent/config/movie
hashes. Initial ceiling99; at most128 separately defined continuation entries
may follow only a surviving useful state. A new family requires its own written
definition and root commit before execution. No further search is implicit.

## Scores and decisive gates

Observe support height and true grounding on the intermediate step, accepted
fresh jump, speed/force/facing/moving state and X at15305/15320. Preserve useful
local leads even if later inherited jumps need finite repair. Compare against
the original complete state; do not merge states using X/speed tuples alone.

The first pipe requires left/right foot tiles `$10/$11`
(`prg.asm:11497–11512`). On R000's approach the first acceptable X is276 after
loopback. At15746 Mario is273.5625/Y96, and at15747 is276.0625 and enters. A
one-frame earlier entry therefore needs at least2.4375px extra progress at the
old15746 frame under this normal contact geometry. A landing alone is not enough.
The maze loopback preserves normal motion and is not itself a time loss.

Primary score: correct second-room control before15917, requiring world7,
level3, mode1/task3/engine8, castle area3, pointer229, entrance7, player page7.
Record first engine3 pipe contact and destination through the complete animation.
No universal21-frame formula is assumed for this room transition. An actual
earlier room must be repaired through later room/water events and calibrated
displayed finish before17868, replayed from original start in pinned FCEUX,
before any new record can be promoted.

If no earlier useful departure or affordable surviving lead appears, stop this
family and preserve the bounded negative. No claim of global startup optimality.

## Reproduction after root commit and GO

```sh
python3 experiments/E034-first-room-departure/generate.py
python3 scripts/try_inputs.py --config experiments/E034-first-room-departure/departure.json --out local/experiments/E034/departure-001 --timeout 180
```

Native/ROM and FCEUX are the pinned toolchain in`toolchain.json` and SETUP.md.
Bulk logs and all unselected movies remain ignored under`local/experiments/E034/`.
No trials have run at this definition stage.
