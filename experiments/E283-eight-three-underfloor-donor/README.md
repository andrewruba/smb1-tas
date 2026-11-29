# E283 — Trace the minimum-A donor’s 8-3 lower-floor openings

R000 reaches playable 8-3 on 13122 and playable 8-4 on 15223.
E281 and E282 identify a possible low contact at the east lip of the
X2048–2079 gap. The archived [minimum-A donor](https://tasvideos.org/7094S)
already supplies a stock original-start replay of its reported 8-3
ground clip. Compare the live actor, controller inputs, camera and
interior support with the low shell in E282.

## Fixed archive audit

Use E065's exact pinned FCEUX movie, after-frame RAM and hook archive.
Inspect playable 8-3 through the first correct playable 8-4. Record the
first Y192 support, how the X2192 Koopa enters the middle gap, the exact
stomp-to-interior-support inputs, and the final gap and flag approach.
Compare the E282 original-start west-kick and low-shell frames and
recalculate the earlier flag timing from E268's conditional window.
No new movie or emulator trial is in scope. A saving would still
require an earlier playable 8-4 and a calibrated displayed finish.

## What the donor actually does

Playable 8-3 begins on **25132**. Mario stomps a jumping Paratroopa on
26220 and demotes it to a Green Koopa in slot 0. A second contact with
that actor at X1217.25/Y222 on 26246 gives Fire Mario vertical speed
−4 at X1208.0625/Y205. On 26265 he reaches the first lower interior
support at X1230.125/Y192. This is a 19-update bounce after an elapsed
1,114-update setup. The actor revives and keeps its low height. It
supplies another bounce in the gap before the X2016 pipe on 28080.

The later stock Koopa loads at X2192/Y184 in slot 1 on 27926 and
walks west at **−0.5 pixel per update**, including during its fall.
It begins falling on 28168 and reaches X2066.5/Y194 on 28177. There
is no kick between its birth and the stomp. The donor prepares the
gap approach using a jump on 28095. The useful no-A phase starts
with Right on 28164 from near X2046 at the west edge of the gap.
On 28177 Mario is descending at X2054.6875/Y200, moving right at
raw +20. Camera X1959 leaves the entire collision visible.

### The 19-update middle-gap rebound

The Right update on **28178** stops the Koopa in state `$04` and
gives Mario −4 at X2056/Y204 and raw +21. Mario has facing 3,
moving direction 1, fall force 96, Y position fraction 172 and
Y velocity fraction 0. The same actor remains stopped throughout
the bounce. The replay uses upright Fire Mario with player size 0,
power 2, crouching 0 and bounding-box control 0 throughout the
contact and landing. [E274](../E274-no-bill-donor-four-one-eight-one/README.md)
demonstrates related stock contacts in other levels.

| Inputs | Last update | Result |
| --- | ---: | --- |
| Right from the stomp through 28189 | 28189 | X2071.4375/Y181, east foot response clears horizontal speed |
| Left for one update | 28190 | X2072.375/Y181, stored movement becomes left |
| Neutral for six updates | 28196 | X2078.375/Y190, foot responses advance one pixel each update |
| Left+Right for one update | 28197 | X2078.4375/Y192, grounded with mask `$fd` |

The route clears X2067 above the side probe at X2067.9375/Y183 on
28186. The right foot reaches the floor at integer X2068. The
first retained lower footing arrives at integer X2078, where the
left side probe samples the floor first and permits travel east.
The observed steering crosses that interior threshold before the
first descending lower support. A stop near the right-foot threshold
alone supplies no such continuation, as E239's final-gap witness shows.

Upright Fire Mario and Small Mario share both foot probes at
X+3 and X+12/Y+32 and the lower side probes at X+2 and X+13/Y+24.
Those probes give the same X2068 and X2078 terrain thresholds.
The head probes use Y+4 and Y+18, respectively, and Fire Mario
has additional upper side probes. Small Mario also has a shorter
enemy collision box. At the donor's Y204, its vertical span is
224–236. The shell box spans Y+9 to Y+21, so a Small Mario contact
at that height needs shell Y203–227. The donor's shell at Y194
overlaps Fire Mario's longer box. Small Mario needs a verified
different restomp height or shell height before applying the rebound.

## Comparison with E282 and the timing gate

E282's pinned early west kick occurs on **13996** with camera X2062.
On **14036** the same slot contains a moving, falling shell at
X2055.5/Y195, 19.5 pixels behind the camera at **X2075**. Its saved
offscreen mask is `$04` and all four box coordinates are `$ff`.
Even granting Mario the leftmost screen position, physical box
overlap would require camera at most X2066. The donor's lower contact
arrives from the west with eastward speed and with the camera much
farther west. On 14039 the E282 shell reaches Y203 at X2051, 24 pixels
behind the same camera. Mario is at X2157.5625 and the box overlap
would require camera at most X2062. The fast west kick supplies a low
actor at a useful elapsed time, while this recorded camera prevents
a corresponding stomp.

The donor spends **3,046 updates** from playable 8-3 to the middle
stomp, and only **19 more** to reach the interior footing. From
X2078.4375, grant 535 consecutive 2.5-pixel updates to shaft X3414.
Under that assumption, E268's 14658 no-fireworks deadline allows a
middle stomp by **14104**, 68 updates after the E282 low-shell
observation. A real route must still reach the stomp, establish the
matching rise and cross the last gap. The calculation grants no
detours, setup losses or final shaft-alignment time beyond the X gate.

The archived donor continues on Y192 through X3147.375 on 30601.
It then jumps on 30602, gets two more −4 bounces from the retained
slot-0 and slot-1 Koopas on 30890 and 30906, and exits onto the
ordinary upper floor at X3331.0625/Y176 on 30934. Fire Mario crouches
for those stomps and the Y95 grab on 30969, which takes the ordinary
flag-slide route. It reaches playable 8-4
on **31559**, an elapsed **6,427** updates versus R000's 2,101.
An affordable crossing of the final gap and a low rising flag grab
remain separate requirements.

E065's instruction observer excluded 8-3, so this diagnosis uses
the adjacent full-RAM frames, same-slot contact transitions, and FM2
inputs. The checked source anchors are `PlayerEnemyCollision`,
`HandleStompedShellE`, `DoFootCheck` and `ImpedePlayerMove` in
`prg.asm`. The [compact evidence](evidence.json) pins both original-start
traces and the archived hook scope. Zero new emulator trials ran.

```sh
python3 -B experiments/E283-eight-three-underfloor-donor/audit.py \
  | diff -u experiments/E283-eight-three-underfloor-donor/evidence.json -
```
