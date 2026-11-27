# Follow-up: can an earlier slot occupant supply a stronger initial arc?

Separate source check from the Y61 ordinary-hop bound in README.md. No new
inputs or emulator runs. **The proposed shell-defeated late Goomba does not
supply a stronger inherited launch.** No controller-reachable stronger writer
was identified among the existing 8-2 enemy mechanisms reviewed here.

The storage caveat remains true: InitEnemyObject clears state, the green
jumping-paratroopa initializer does not reset vertical physics, and ordinary
EraseEnemyObject leaves it behind. This alone is not a useful prerequisite.
A prior writer must actually produce a velocity more negative than−3 at the
time of erasure/reallocation, or another demonstrated state outside the bound.
With initial vy≥−3, force0 and every inherited position fraction already give
the most optimistic upward case: minimumY61 from the new originY104.

## Actual vertical writers in this area

| Existing object/path | Source behavior | Stronger initial launch? |
| --- | --- | --- |
| Green jumping paratroopa14 | Terrain bounce sets−3; gravity28/256 only increases velocity. First demotion calls InitVStf, setting speed/force0. prg6599–6609,10665–10680,11919–11936. | No |
| Normal Koopa0/1, Buzzy2, Goomba6 | Normal initialization reaches TallBBox/InitVStf and clears speed/force. Falling gravity61/256 increases velocity; landing clears it. Ordinary shell creation/kick writes state/horizontal speed, not a negative enemy Y speed. prg7144–7153,7206–7215,8335–8385. | No |
| Shell/block/fireball defeat of these enemies | ShellOrBlockDefeat calls ChkToStunEnemies→SetStun, which sets−3 on dry land. The old Y is decremented2, but new enemy allocation replaces Y with104. prg10342–10358,11693–11738. | No |
| Goomba above a bumped block | KillEnemyAboveBlock briefly writes−4 (11945–11949). Its Goomba caller uses JSR then continues through GiveOEPoints and SetStun, overwriting it with−3 before normal movement returns (11679–11721). The direct−4-return caller is HammerBroBGColl; 8-2 has no Hammer Bro record. | No retained−4 from this Goomba path |
| Lakitu17 | Normal `$a0+x` use is LakituMoveDirection, values0/1; defeated movement uses ordinary downward gravity. Stomp's SetStun is followed by InitVStf, clearing enemy velocity. prg9062–9140,10649–10663. | No |
| Spiny18 | CreateSpiny uses SmallBBox→InitVStf, then sets−3; egg gravity32/256 and ordinary falling gravity only increase it. Shell defeat uses−3. prg7297–7359,6554–6563. | No |
| Cannon Bill51 | Horizontal flight preserves the cell; a successful stomp calls SetStun but then InitVStf clears enemy speed/force. Defeated Bill falls with positive gravity. New Bill initialization does not create a negative speed. prg5700–5710,5757–5763,10649–10663. | No new stronger value |
| Jumpspring50 | Strong spring force writes **Player_Y_Speed**, not Enemy_Y_Speed. Spring animation writes enemy Y position directly; new paratroopa allocation replaces that position. prg5519–5556. | No |
| Piranha13 | Enemy_Y_Speed shares `$a0+x` with PiranhaPlant_MoveFlag, which is initialized0, incremented to1 for movement, and reset0 at each endpoint. Actual plant vertical speed is the separate `$58+x`. prg7836–7850,9717–9773. | No |
| Power-up46 | Uses reserved slot5; ordinary final-paratroopa parsing accepts slots0–4. Star hop also uses−3. prg6052–6104,6867–6877. | No ordinary donor slot |

The source has other strong writers for Podoboo, Hammer Bro, flying fish,
Bowser and balance-platform motion. These are not object sources in the
existing 8-2 stream/terrain. They are not assumed available merely because the
handlers share storage. `ram.asm:288–290,441–483` lists the aliases:
horizontal-flying-paratroopa counters, firebar phase, Blooper counter and
fireworks animation are other `$a0+x` interpretations. None supplies an
additional pre-final-paratroopa 8-2 writer in this reviewed route. Lakitu and
plant aliases are accounted for above. No arbitrary memory/state alteration
is part of this proposal.

## Erasure and slot priority do not repair the writer deficit

Defeat sets state bit5; it does not immediately clear Enemy_Flag. The normal
enemy loop updates slots0→5 (prg4093–4103). An occupied slot calls its handler;
it is not parsed again after erasure inside that same call (6726–6749).
Ordinary horizontal erasure compares against camera−73 for a Goomba/Buzzy
once the camera is beyond the initial underflow region (10168–10215).
Normal vertical erasure occurs only when fully offscreen with Y-high2, not
merely because the enemy is rising above its old support (13349–13363).

The next eligible empty-slot visit runs the enemy parser. A free lower slot
can consume the final paratroopa first; AreaParserTaskNum7 defers parsing.
Cannons run after the main enemy loop, scan2→0 and can refill those slots in
between (4109–4113,5665–5722). The existing E016 slot3 controls demonstrate
that allocation history is controllable, but they still peakY61.

Even granting the proposed victim an immediate erase and the exact desired
reallocation priority, SetStun's best−3 launch plus force0 and any inherited
position fraction is already within the Y61 bound. Waiting for actual erasure
cannot make ordinary positive gravity create a more negative velocity. Thus
there is no reason to spend a controller pilot merely on making a shell hit
the late Goomba for this particular inherited-height objective.

A genuine stronger initial arc remains a distinct, **unmet** prerequisite.
Reopen only with a concrete writer plus its reachable object/erasure/allocation
sequence, or an observed new arc; then assess conversion and stair traversal
before scoring the ending. The general initialization caveat is preserved,
but no currently affordable route is claimed from it.

Reviewed files are the pinned prg.asm and enemy stream in facts.json, plus
ram.asm SHA256 `c1a7eb70dc551df7a92c03daaad9f0177368a802e34823de39c0f1d3af0ca164`.
The late Goomba terrain X2864–3008 consists of floor `$54` and solid stairs
`$61`; the retained columns do not contain a local bumpable block. A scan of
the loaded columns X2000 through the final stairs likewise found none.
