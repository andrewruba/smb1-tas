# E282 · Kick the last 8-3 Koopa west into the floor gap

R000 starts playable 8-4 on 15223. The proposed faster 8-3 ending needs
a no-fireworks grab by 14658, castle task 2 on the following update, and
the ending timer write by 14929. A low shell in the earlier floor gap
could let Mario bounce into the lower row. This comparison measures the
kick, drop, and first catch before attempting the remaining route.

## Starting state and hypothesis

Use the exact R000 movie through 13985. The pinned E025 trace observes
Mario at X2155.5625/Y170, moving right at raw +40 with vertical speed −4
and camera X2043. The Koopa from the X2192 record was stomped on 13984.
It is stationary in slot 1 at X2163/Y184 in state 4 through at least
14062 in R000. Mario's unchanged landing on 14000 is at X2193.0625/Y176
with raw +40 and camera X2081, already east of the target gap.

A separate east-side contact can kick the shell west at raw −48. Its
X+8 underfoot probe first samples the empty X2048–2079 gap when the
shell reaches X2071.9375 or farther west. Once the falling bit sets, the
temporary movement adjustment slows the westbound shell to 1.5 pixels
per update. Mario can close some of the distance at running speed. At
Y194 the terrain-check offset wraps, so the falling shell can continue
below the floor. A camera beyond X2079 blocks Mario's return to the gap.
The shell's active slot can survive beyond the camera edge, where its
offscreen mask can still rule out player collision. From the east,
Mario's left box edge is X+3 and the shell's right edge is X+14. Even
granting Mario the leftmost screen clamp, contact requires camera X at
most the shell's integer X plus 11. The actual fall, camera, and
same-slot contact decide whether the chase is usable.

Source anchors in `external/smb1-disassembly/src/prg.asm` are
`PlayerEnemyCollision` and `HandlePECollisions` (10468–10549),
`EnemyFacePlayer` (10710–10718), `EnemyToBGCollisionDet` and the falling
state update (11636–11669, 11822–11839), `ChkUnderEnemy` and `SubtEnemyYPos`
(11912–11917, 11966–11969), the movement adjustment (8243–8244,
8335–8383), the screen clamp and enemy margins (4214–4244, 10168–10206),
and `HandleStompedShellE` (10683–10697). Loaded terrain is the E025
visit-13 columns 128–131. E281 supplies the enemy and ending budget audit.

## First native comparison

Keep both controller ports and movie commands through 13985. Start a
continuous left turn on one of 13986, 13987, 13988, 13990, 13992, 13994,
13996, 13998, 14000, 14001, 14002, or 14004. Use Left+B throughout or
wait 12 or 24 updates before adding B. Use these inputs through 14125,
preserving controller 2 and commands. All 36 changes and the unchanged
control use the bounded V2 native harness with a restoration check. The
cap is 19,305 emulated updates including the prefix and control.

Track the first same-slot state-4-to-westward kick, the camera on that
update, the live moving shell in the gap at Y194 or lower on the screen,
and the best on-screen overlap. Register a confirmed low catch only when
the moving slot-1 shell returns to state 4, Mario receives vertical speed
−4, and the gap is still accessible. Track deaths and actor removals and
keep the first cause and frame available in the raw trace.

## Conditional earlier turn

If the post-stomp schedules lack a player-accessible low shell, try an
earlier brake from the unchanged movie through 13959. There are 26
continuous Left+B onsets from 13960 through 13985. The second family
applies Left for 2, 4, or 6 updates beginning at 13963, 13966, 13969,
13972, 13975, 13978, or 13981. Keep only pulses that finish by 13985,
restore the original controller through that update, and use Left+B
from 13986. Preserve the original A pattern through 13985 in both
families. There are 46 changed controller histories, the same 14125
horizon, and at most 21,927 emulated updates including controls.
Require an observed stomp of the original slot-1 Koopa before scoring
its westward kick. Compare the minimum camera reached on a verified kick.

A confirmed catch earns a separately defined continuation to lower-row
support, the flag and the actual 8-4 split. From a catch at X2079 the
optimistic cap requires 534 further updates to reach X3414. Even that
projection must reach 14658 to qualify for the proposed ending. Confirm a
useful local witness with original-start pinned FCEUX. Any scored gain
requires an earlier playable 8-4 and calibrated displayed axe timing.

```sh
python3 -B experiments/E282-eight-three-westbound-shell/scout.py post check
python3 -B experiments/E282-eight-three-westbound-shell/scout.py post run
python3 -B experiments/E282-eight-three-westbound-shell/scout.py post report
```

Use `prior` in place of `post` for the conditional arm. Generated movies,
configs, traces and emulator logs stay under `local/experiments/E282/`.
