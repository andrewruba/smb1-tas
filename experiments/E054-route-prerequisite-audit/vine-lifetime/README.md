# Ordinary vine child after its primary is replaced

Source-only audit,2026-11-26. No emulator launches, new controller histories,
game-memory writes or external retrievals. The scope is the existing ordinary
vine/slot5-powerup interaction and other stock vine blocks. The parked late4-2
bonus-roof family is excluded. `inventory.py` pins five local inputs and
reproduces the coordinates in `facts.json`.

## Persistence is a real source consequence, conditional on the setup

`Setup_Vine` writes ID47 and **flag1**, then records its slot in VineObjOffset
and increments VineFlagOffset (`prg.asm`5573–5593). The ordinary child is not a
Bowser-style high-bit duplicate that automatically checks a parent's flag.
`EnemiesAndLoopsCore` only performs that parent-flag check when the child's
flag has bit7 set (6726–6748).

The secondary vine comes through `CheckFrenzyBuffer` only when VineFlagOffset
equals1 (6977–6993). After its successful setup, require VineFlagOffset2 and
an ordinary slot0–4 with ID47/flag1. `VineObjectHandler` immediately returns
when its slot is not5 (5602–5604,5657–5659). Thus the ordinary child runs no
movement, drawing, collision, growth or offscreen-deletion routine of its own.

`SetupPowerUp` directly replaces slot5 with ID46 and writes the powerup's
position/state (6050–6084). It does not clear VineFlagOffset, VineHeight,
VineObjOffset or VineStart_Y_Position. The only ordinary vine offscreen cleanup
is inside the **slot5 ID47 handler**, which traverses the saved child list
(5629–5640). Replacing that primary prevents this cleanup from being dispatched.
The subsequent powerup collection/despawn erases slot5 alone; it does not
traverse the old vine list (8208–8219).

Consequently a correctly formed ordinary child can remain active after the
primary is replaced and both positions leave the screen. This is a source
prediction, **not a reproduced orphan state** in the evidence reviewed here.

## Deletion and collision limits

- Area initialization clears the child and vine bookkeeping (2135–2143,
  2254–2273). It cannot be carried into another scene by this mechanism.
- `KillAllEnemies` erases slots0–4 (9251–9259); castle loopback and Bowser
  completion/defeat call it (6832,9197,9249). These calls are not ordinary
  normal4-2 offscreen maintenance.
- A later genuine slot5 vine handler could again traverse the retained list.
  Another actual object writer or explicit deletion could replace the child;
  ordinary empty-slot allocation respects its active flag.
- Ordinary enemy/shell collisions exclude ID>=21 for either participant
  (10740–10772), so they do not remove ID47. The child does not dispatch the
  ordinary player/enemy collision path. Star contact likewise has no child
  collision call to act on. Flag contact's `KillEnemies` request names only
  cannon Bullet Bills, not vines (11386–11397).
- Floating-score and timer processing do not provide a generic despawn path.
  There is no general OffscreenBoundsCheck after every enemy handler; each
  handler has to call it. The nonprimary vine handler does not.

## Effects beyond occupancy

No direct alias of the retained vine bookkeeping to route, camera or player
position state was found. The primary's old climbable metatiles remain in the
block buffer until normal column replacement, but the orphan does not grow
or write new vine tiles. Vine collision reads those metatiles, not the child
object (11420–11462). This supplies no new direct position writer.

One conditional secondary effect is worth retaining: **stale fireball contact**.
Setup_Vine does not initialize its ordinary child's bounding-box bytes or
EnemyOffscrBitsMasked; its returning handler never refreshes them. Fireball
collision scans ordinary slots0–4 and excludes IDs36–42, but does not reject47
before its box test (10226–10276). If retained mask/box/state permit a hit, it
first sets the fireball's exploding state128. `HandleEnemyFBallCol` then rejects
ID>=21, leaving the orphan unchanged (10278–10343). Thus an orphan may absorb a
fireball at an old box location. Actual retained bytes, overlap and fiery Mario
are unobserved prerequisites; no speed or route benefit is established.

## Nearby powerup inventory and affordability

Coordinates are source block positions, not vine-side Mario contact positions.
All five stock vine blocks are atY80. The nearest powerup-bearing block in each
normal area is:

| Area | VineX | Closest powerup block | DeltaX |
| --- | ---: | --- | ---: |
| normal4-2 |1024 |mushroom/flower880,Y144 |-144 |
|2-1 |1328 |star1104,Y80 |-224 |
|3-1 |2096 |mushroom/flower1872,Y80 |-224 |
|5-2 |1360 |star2000,Y80 |+640 |
|6-2 |1296 |mushroom/flower832,Y144 |-464 |

Normal4-2 also has star1296/Y144,272 pixels ahead. No other stock vine offers
a closer raw overwrite block. This inventory alone does not price a route:
the earlier block must remain unused and reachable after the child exists,
and the slot5 vine must still exist when the replacement is triggered.

For the earlier4-2 block, head probeX+8 requires integer MarioX872–887. A return
there therefore needs camera<=887. Ordinary vine activation requires head
probeX+8 in1024–1039, hence MarioX1016–1031; normal near-middle scrolling can
already place the camera around904 or farther. A successful pilot must measure
an actual retained-camera setup or other already-authorized contact sequence;
simply walking back144 pixels is not sufficient. The later star similarly
requires replacing the parent before its normal offscreen cleanup.

## Concrete proof gate, without a trial here

Record a native controller-produced transition from primary47/ordinary47 with
VineFlagOffset2 to slot5 ID46 while that same ordinary child remains ID47/flag1.
Then continue through the old vine's ordinary offscreen deletion region and
show the child still occupies its slot, ideally after slot5 itself is empty.
Log camera, all six IDs/flags, vine bookkeeping, the child box/offscreen mask
and actual ending/next-room timing if a later route is attempted. This separates
proof of the different object state from proof of a faster completion.

This review ends at the source audit. No new mechanic expansion or gameplay is
performed, and no controller reachability or timing gain is claimed.
