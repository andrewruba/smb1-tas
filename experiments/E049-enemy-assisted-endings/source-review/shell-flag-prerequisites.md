# E049 source review: late 8-1 shell-assisted flag contact

Read-only source calculation and existing E025 evidence, 2026-11-26. Zero new input histories, emulator runs, or game-state writes. This does not repeat E017's ordinary ground/cache search. **No finite gameplay family is justified by the inventoried late enemies and ordinary shell interactions.**

## Observed inventory and the spawn-timing exception

The independent inventory in `../prerequisite-review/` records the final three ordinary green Koopas at frame10048, X5426/5450/5474, Y184. The last observed survivor is slot4 at frame10196, X5469/Y184. The final group record is `6b bc`; there are no later mobile shell-capable records before the flag.

Do not use the first pipe alone as a universal barrier. `ProcessEnemyData` accepts the final record only while screen-right is at most encoded X5472 (`prg.asm:6918–6959`); `HandleGroupEnemies` places its three enemies at screen-right, +24, +48 (`7770–7833`). Thus a granted delayed spawn could place the last Koopa as far as X5520, inside the first pipe. The source grants this positional upper bound; an affordable controller history producing that delay has not been demonstrated.

The **second pipe** at X5680/5696 is beyond all these spawn positions. E025 visit11 columns346–354, X5536–5664, contain only floor tiles `$54` at Y208/224. Columns355/356 contain pipe top `$12/$13` at Y176, body `$14/$15` at Y192, and the same floor. There is no bumpable block under a shell on this floor. This terrain is retained in `../prerequisite-review/terrain.csv` and the original columns CSV.

## Verified movement and contact rules

| Mechanism | Verified source / listing entry | Consequence |
| --- | --- | --- |
| Enemy update order | `RunNormalEnemies`, `$C8E0`, prg8100–8114 | Enemy BG collision, enemy/enemy collision, player/enemy collision, then enemy movement and horizontal erasure. |
| Ordinary Koopa/Buzzy stomp | `HandleStompedShellE`, `$D9D4`; `SBnce`, `$D9F1`, prg10683–10698 | Enemy becomes state4 with revival timer. Only Mario's vertical speed is set to `$fc` (−4); his gravity, vertical fractions, jump origin, state and horizontal motion are not initialized as a fresh jump. The grounded enemy receives no upward impulse. |
| Shell kick | `HandlePECollisions`, `$D895`, prg10528–10542; speed table `$D84F` | State bit7 and horizontal speed `$30/$d0` are set: ±3px/update. Kick direction comes from relative enemy/player X, not Mario's facing. No shell Y launch or Mario-carry update occurs. |
| Forward wall check / reversal | `DoEnemySideCheck`, `$E0FE`, prg11845–11892; `RXSpd`, `$DB36`, prg10886–10898 | Forward side probes use enemy X+0/+16 and Y+20. A solid reverses speed by two's complement and XORs direction with3 before movement. |
| Falling shell | prg11823–11840 and8335–8380; vertical movement6554–6563 | Losing support sets bit6. A moving shell then falls with force `$3d`, nominal vertical cap3; its horizontal update is reduced from raw48 to24 (1.5px/update). A shell does not bridge pits as a platform. |
| Other upward enemy motion | `SetStun`, `$E02F`, prg11679–11738; `ShellOrBlockDefeat`, prg10342–10358 | A bumped block can give an enemy −3 velocity, but requires the bump marker `$23` underneath. A moving-shell hit instead marks its victim defeated with bit5, which makes player/enemy collision skip that victim. Neither supplies a usable upward carrier on the inventoried plain floor. |
| Lifetime | `OffscreenBoundsCheck`, `$D67A`, prg10168–10215; gfx13349–13363 | Ordinary late Koopa/Buzzy erasure uses carry-sensitive limits: with camera≥73, left=camera−73 and right=screen-right+73; erase below the left bound or at/above the right. Fully vertically offscreen normal enemies erase when Y-high is2. Stationary shells also revive after their interval timer expires; they are not permanent checkpoints. |

Normal enemy collision has no platform-carry operation. Mario's movement/BG resolution occurs before the enemy loop (prg4080–4113,4357–4420). A stomp can affect the **next** player movement; it cannot retroactively bypass the current frame's base collision. Player/enemy collision requires engine8, an eligible even internal counter, valid boxes and an undefeated enemy (prg10468–10504). A shell bounce therefore must precede flag attachment.

## The distinct rising flag prerequisite

E017's retained ending audit identifies pole column X6016, shaft through Y176, base Y192 and floor Y208. Small-Mario probes are head(X+8,Y+18), feet(X+3/+12,Y+32), and sides(X+2/+13,Y+24); the thin shaft accepts Mario's integer X low nibble6–9 (`BlockBufferCollision`, prg12321–12363; `HandleClimbing`, `$DE2E`).

For a clean first **rising** Y165–167 grab from the left, X6006/6007 is the useful geometric subset. At X6008/6009 the small head already samples shaft `$25` at row176; its low-Y nibble≥4 takes the solid-head branch, sets vertical speed+1, and permits the base foot-impede return before shaft attachment (prg11144–11224). At X6006/6007 the head is outside the pole; negative vertical speed can bypass the occupied-base foot check and the right side can attach. This is a source prerequisite, not an observed new setup.

Such a grab reaches engine5 immediately because `FlagpoleRoutine` accepts player Y≥162 (`$B855`, prg5466–5507). On the next automatic-Right update, climbing physics sets vertical speed/fraction0 and the nonexpired climb-side timer prevents a side switch. Feet at Y197–199 have player-Y nibble5–7, so they impede rather than snap to Y160. With retained moving-direction1, that impedance clears collision bit0 and `PlayerEndLevel` can start the castle task at the base (`$B2CA`, prg4654–4675; `$DF4B`, prg11547–11587). Moving-direction2 needs separate follow-up accounting. Loaded flag/star objects and the actual ending/clock sequence remain required validation gates.

## Optimistic necessary bound

A Y184 rightward shell samples the second pipe's solid Y192 body at X+16. With at most3px/update, its first forward overlap is at integer X5664–5666, where it reverses before moving again. The 16px column cannot be skipped. Grant its furthest integer position **X5666**, plus the full inclusive horizontal bbox overlap: Mario's left edge is X+3 and the Koopa's right edge X+14, giving **Mario integer X≤5677**, or generously **real X<5678** after allowing every positional fraction.

The first shaft alignment X6006 is then more than328px away: **at least132 ordinary full-speed updates**. Granting a −4 shell bounce, arbitrary initial vertical fraction, continuously held A, and the smallest ordinary land jump gravity30/256 gives at most `ceil(4×256/30)=35` rising updates. This is the ordinary movement branch with no power-up/injury physics change; switching to fall gravity only shortens the interval. Even granting full raw40 throughout, the rise travels at most87.5px, reaching X<5765.5. This is far short of the pole. A later fresh grounded jump is a different ordinary setup, not a continuation of this enemy ascent.

This closes direct late-group walking/kicking/stomping transport and an uninterrupted final enemy ascent, including the granted delayed-spawn positions through5520. It does **not** establish global optimality or exclude a different source of upward shell displacement, a different enemy/route, or a new collision writer. Reopen only with a concrete controller-reachable enemy beyond the second pipe, a demonstrated new traversal/launch mechanism, or another comparably specific prerequisite. No new trial is recommended merely to confirm the existing wall check.

## Provenance

Repository-relative paths; large evidence remains ignored/local. Inventory facts were independently supplied by the inventory agent and the second-pipe tiles were reread from its retained CSV. Source and listing hashes were checked directly.

| File | SHA256 |
| --- | --- |
| `external/smb1-disassembly/src/prg.asm` | `01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137` |
| `external/smb1-disassembly/src/ram.asm` | `c1a7eb70dc551df7a92c03daaad9f0177368a802e34823de39c0f1d3af0ca164` |
| `local/reference/smb1-disassembly/smb1.lst` | `7632fbed440361dad1e447dbbdc9bd3896b1540e541504e7de195b6a1084eee3` |
| `local/experiments/E025/fresh-r000-001/trace.csv` | `558082d7de5a2e64159893bd3df96615c9a5f66593e85c964a45489f894a919c` |
| `local/experiments/E025/fresh-r000-001/columns.csv` | `4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477` |
| `experiments/E017-acceleration-physics/eight-one-ending-audit.md` | `f0c89b5f77fa5a1dec7957074eac94d29f0a1ef2553adfdf4c21177dfadb4806` |
