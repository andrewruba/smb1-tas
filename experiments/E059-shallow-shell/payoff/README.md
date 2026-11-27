# E059: ordinary running kickoff and one-hop payoff bound

**The cannon at X2800 prevents the audited ordinary full-speed kickoff followed
by one short hop from recontacting the moving shell.** This conclusion concerns
the retained shell at X2777.5/Y194 and unchanged nearby terrain. It does not rule
out other shell transport, altered terrain, another actor, a different position
writer, or a shell initially stopped elsewhere. No new gameplay was run for this
audit, and the hypothetical full-speed kickoff has not been demonstrated.

## Evidence and assumptions

The original-start FCEUX selected movie stops slot4 at Y194 on12107, kicks right
on12123, lands Mario on ordinary floor on12124, and lands on the cannon on12147.
That observed kick has Mario X2777.125 with raw horizontal speed250 (−6/16), not
full forward speed. Its shell moves3px/update. The following bound deliberately
grants a better setup: Mario advances2.5px every update and kicks near equal X.
It assumes small Mario, dry ordinary jumping, engine8, no pause, no additional
contacts or terrain changes, and the existing collision parity.

`facts.json` pins `prg.asm`, `ram.asm`, the actual full-RAM FCEUX trace, its
start/completion/sequence files, the selected FM2 and observer. The source is
the project's byte-identical verified disassembly. The checker reads evidence
and performs arithmetic only:

```sh
python3 experiments/E059-shallow-shell/payoff/check.py
```

The trace's12037–12160 window and callback ownership are retained; full native
comparison belongs to the parent experiment's `check_evidence.py`. This audit
does not replace the experiment's replay/provenance checker.

## Frame and collision order

Frame **f** means the completed update after FM2 row **f**. The first FCEUX yield
returns at counter0;12161 yield calls produce12160 completed updates. Do not
label snapshots by yield count. `verify.lua` uses before/after callback owners
and verifies consecutive completed counters; its156 samples include frames1–32
and12037–12160.

Let **K** be the update containing a right kick, **S=2777.5** the stationary
shell X before that update's enemy movement, **P** Mario X after his movement,
and **D=S−P**. `GameCoreRoutine`4080–4100 runs player control before enemy objects;
`PlayerCtrlRoutine`4390–4415 computes player bounds before background collision.
`RunNormalEnemies`8100–8114 builds the enemy box, handles collisions, and **then**
moves the enemy. `HandlePECollisions`10502–10562 sets state0x84 and speed48/16;
`MoveNormalEnemy`8335–8378 executes its movement in that same update.

Under the optimistic constant speeds, at K+t:

- Mario X is P+2.5t; the **collision-time** shell X is S+3t.
- The collision-time coordinate gap is D+0.5t.
- After enemy movement the stored shell X is S+3(t+1), so the **post-update**
  coordinate gap is D+3+0.5t.

Thus K+22 has collision-time gap **D+11**, not D+14. The actual FCEUX kick row
12123 stores shell X2780.5 but its box starts at worldX2779: old X2777+2. At12124
the stored X is2783.5 and the box starts2782: old X2780+2. These directly check
the order used here. No instruction hook is inferred from these snapshots.

Collision uses integer coordinates. Small Mario's box is X+3..X+13/Y+20..Y+32;
Koopa box3 is X+2..X+14/Y+9..Y+21 (`BoundBoxCtrlData`12026–12038). Inclusive edge
contact is accepted by `SprObjectCollisionCore`12200–12253. Right-kick direction
uses integer X (`EnemyFacePlayer`10710–10720, `PlayerEnemyDiff`11893–11900), so
subpixels need not satisfy exact P≤S. The integer bounds below retain this detail.

## Shortest ordinary hop

`InitJS`4930–4977 resets vertical fraction/dummy and selects, at capped speed,
vy−5, initial force40, fall force144. With A held one update then released,
`JumpSwimSub`4754–4799 permits fall force from update2 (`DiffToHaltJump=1`).
`ImposeGravity`6664–6699 advances position before adding force. The resulting
top-Y sequence from ordinary floor Y176 is:

| Jump update | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 19 | 20 | 21 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Mario Y |171|166|161|158|155|152|150|148|169|173|177|

The complete21-update table, including fractions and speed, is in `facts.json`.
A moving shell at Y194 starts its box at203, so ordinary descending contact
first becomes possible at playerY171. `PlayerEnemyCollision`10472–10489 only
tests on even internal counters; the kick itself uses that same parity.
Longer A holds postpone the return. A standing shell can be kicked while rising,
so the audit also grants the optimistic case of A on the kick update itself.

## Cannon conflict and head-probe check

The actual FCEUX block buffer at12107 contains cannon metatile0x64 at
X2800–2815/Y176–191 and0x65 beneath it. X2784–2799 is empty; floor resumes at2864.
The earlier floor ends at2783. Small Mario's block probes (`BlockBufferAdderData`
12295–12308) are head **X+8/Y+18**, feet **X+3 or X+12/Y+32**, and right side
**X+13/Y+24** for both halves. These are distinct from sprite-box offsets.

The right-side sample remains at or below cannon top through jump6 (Y152+24=176)
and clears it on jump7 (Y150+24=174). `DoPlayerSideCheck`11234–11295 and
`ImpedePlayerMove`11549–11586 treat0x64 as a solid: they shift Mario−1px and set
horizontal speed0. There is no coin, climb, hidden-block or side-pipe early exit
at this sample. Ascending foot contact cannot provide a landing before this
side test (`ChkFootMTile`11199–11229).

Granting2.5px/update throughout, these are incompatible necessary conditions:

| Most optimistic launch | First eligible recontact | Kick P required by integer boxes | Kick P needed to avoid cannon through jump6 |
| --- | ---: | ---: | ---: |
| A on K | K+20, Y177 | floor(P)≥2776 | P<2774.5 |
| Ground kick, A on K+1 | K+20, Y173 | floor(P)≥2776 | P<2772 |
| Descending kick, land, A on K+2 | K+22, Y177 | floor(P)≥2777 | P<2769.5 |

For example, a near-equal-X A-on-K attempt reaches the cannon with its right
probe around jump5/Y155, before vertical clearance. The−1px ejection plus the
following update from speed0 consumes more horizontal progress than the small
remaining overlap margin. Slowing before the wall cannot close the gap between
the two necessary conditions either: in the best A-on-K case, avoiding the wall
requires lost progress L>P−2774.5 by jump6, while final overlap allows only
L≤P−2776. The ordinary speed cap prevents recovering that lost progress later.
Later launches or longer holds increase the shell's lead. This is a bound on
the stated single-hop route, not on an additional object or exceptional
displacement after collision.

A ceiling bonk does not shorten this route: the head's X+8 reaches the cannon
five pixels after the body's X+13 probe, and the2.5px step cannot skip that
interval. The side clamp occurs first. The actual cannon contact is not a
ceiling fixture or an independent upward/downward position writer.

Retain the verified floating shell and living recovery as setup evidence.
A new payoff trial needs a concrete changed prerequisite, such as a different
shell location or an independently supported collision/position interaction;
another long retreat followed by this same kickoff/hop is not justified here.
