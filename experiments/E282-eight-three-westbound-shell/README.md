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

## Results

All 36 post-stomp turns kick the same shell west and send it below the
ordinary floor at the gap. The soonest kick and lowest camera use
Left+B from 13986. Mario kicks on 14040 with camera X2086. He reaches
the camera clamp before the shell arrives at X2055.5/Y195 on 14080.
The shell remains active with offscreen mask 4 and no collision box.

Of 46 earlier-brake schedules, nine preserve the Koopa stomp, kick west
and produce a low fall. Thirty-three enter a death routine. The
[leading movie](candidates/early-west-kick.fm2) holds Left+B from 13980.
It keeps the stomp on 13984 at X2152.125/Y174 and kicks west while Mario
is still descending and moving east on 13996. The camera advances from
X2062 at the kick to X2075 after Mario turns. Four schedules keep the
camera at X2079 or farther west through the first low sample. All four
still fail the shell-relative camera or offscreen collision check.

Starting Left+B one update later gives a different chase. Mario is
already moving west at raw −21 at the 14030 kick, and camera X2077
holds through the fall. On 14070 Mario is X2085.625/Y176 at raw −40,
still 30.125 pixels east of the low shell, which has offscreen mask 4.
A four-update Left pulse on 13981 closes to 29.4375 pixels on 14072,
with camera X2078 and the same offscreen mask.

| Leading replay update | Mario X/Y | Raw X speed | Camera X | Shell X/Y | Shell state |
| --- | --- | ---: | ---: | --- | ---: |
| 13984 stomp | 2152.125 / 174 | +35 | 2040 | 2163.5 / 184 | 4 |
| 13996 west kick | 2174.4375 / 163 | +25 | 2062 | 2160.5 / 184 | 132 |
| 14027 first falling move | — | — | 2075 | 2069 / 184 | 196 |
| 14036 first low sample | 2162.8125 / 176 | −26 | 2075 | 2055.5 / 195 | 196 |

The shell covers 13.5 pixels in the nine falling updates from 14027 to
14036. At Y195 the camera would have to be at X2066 or farther west even
under the relaxed X+11 contact bound. Mario is still 107.3125 pixels east
of the shell and the shell's offscreen mask is 4. No tested schedule
offers an accessible low shell or a same-slot low bounce. The pinned
original-start replay matches all 2,048 RAM bytes on all 167 native
observations from 13959 through 14125. Neither arm qualified for a
later flag or 8-4 timing trial.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E282-eight-three-westbound-shell/scout.py post check
python3 -B experiments/E282-eight-three-westbound-shell/scout.py post run
python3 -B experiments/E282-eight-three-westbound-shell/scout.py prior run
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E282-eight-three-westbound-shell/candidates/early-west-kick.fm2 \
  --out local/experiments/E282/fceux-early-west-kick-001 --start 13959 --end 14125
python3 -B experiments/E282-eight-three-westbound-shell/scout.py all report \
  | diff -u experiments/E282-eight-three-westbound-shell/evidence.json -
```

Use `prior` in place of `post` for the conditional arm. Generated movies,
configs, traces and emulator logs stay under `local/experiments/E282/`.
