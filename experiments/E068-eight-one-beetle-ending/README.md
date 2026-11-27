# E068 — Measure the 8-1 underfloor Beetle flag route

## Hypothesis and objective

R000 reaches playable 8-1 at 7933, first attaches to the flag at 10344 and
reaches playable 8-2 at 10979. On its ordinary ending path the six-interval
timer would need to be set by 10685, 18 frames earlier than 10703. A faster
shaft contact only matters if the ending and timer also support an earlier
8-2. See the [ending audit](../E017-acceleration-physics/eight-one-ending-audit.md).

The authors of the [minimum-A submission](https://tasvideos.org/7094S)
describe retaining an underground Buzzy Beetle to enter the floor and bounce
to the 8-1 flag. The [late ground-Koopa audit](../E049-enemy-assisted-endings/README.md)
does not cover this route. A low moving Beetle may traverse terrain that stops
actors at normal ground height and offer a rising flag contact from below.
These are hypotheses for 8-1. Measure the source slot, each floor entry/exit,
the final bounce and shaft contact, eligibility delay, and correct 8-2 arrival.
Compare elapsed frames from each run's first playable 8-1 and distinguish a
possible late transfer from the cost of transporting the source actor.

Source anchors in the pinned `prg.asm` include `PlayerEnemyCollision` and
`EnemyStomped` for contact and bounce, `PlayerBGCollision` for the foot probe
and side correction, `HandleClimbing` for shaft attachment, and
`PlayerEndLevel` and `RunStarFlagObj` for later ending state. Terrain and enemy
order come from `L_GroundArea17` and `E_GroundArea17`. [Timing](../../docs/TIMING.md)
covers the full-run endpoint.

## Fixed observation and reproduction

One unchanged donor replay from power-on in pinned FCEUX 2.8.0, original PPU,
NTSC and the verified PRG0 ROM. Stop on 21,440 completed frames with a
180-second wall limit. Retain 8-1 through 28 updates after 8-2 becomes playable.
Record post-frame RAM from 14942 through 21440; read-only
instruction observations are confined to active 8-1, at stomp, grounding,
collision correction and first flag attachment address sites. Track all six
ordinary object slots; compare overlapping snapshots with E064 at
14942–15000 and E065 at 21252–21440. Score by comparable 8-2 control; preserve
nearby diagnostic states. The shared input harness is unnecessary for this
original-start instruction observation.

No inputs, state changes, ROM changes or candidate histories are generated.
The official movie is already archived by E064. This definition authorizes
one fixed observation. Any resulting controller-input trial needs its own
finite definition and separate pretrial commit.

```sh
python3 experiments/E068-eight-one-beetle-ending/observe.py --check
python3 experiments/E068-eight-one-beetle-ending/observe.py --out local/experiments/E068/donor-001
```

Keep raw RAM, copied FM2 and replay logs under ignored `local/experiments/E068/`.
The source and byte checks are pinned in `definition.json`. Reconstruct compact
results separately from the retained observation. No verified timing gain
exists at definition time.

## Original-start result

Pinned FCEUX finished 21,440 updates and retained 6,499 full post-frame RAM
snapshots and 7,748 read-only instruction observations. All 248 overlapping
RAM snapshots match the earlier E064 and E065 replays byte for byte. The donor
is Fire Mario. There were zero changed histories.

The last Beetle starts in slot 1 at X4528/Y184 on 17197. The same continuously
active slot turns right, falls to Y195 at the floor edge and is stomped at
X4637 on 17546. At Y195, adding 62 wraps to 1, so `SubtEnemyYPos` sends it past
the background collision checks. It later revives and continues at 0.5px per
update while staying at Y195. On 18934 a second stomp near X5171 lets Mario
contact the adjacent floor edge, and he settles at Y192/X5185 on 18948. The
Beetle passes both late pipes at Y195 and crosses the gaps in the broken stair
without changing Y. After jumping out of the floor and crossing the stairs,
Mario stomps the Beetle at X5949 on 20806. From X5961.9375/Y173, the −4
vertical-speed write gives Y165 two updates later. The flag grab is 18 updates
after the bounce, at pre-attachment X6006.9375/Y158 with positive Y speed.
The low contact routes into engine 4, then spends 62 frames before engine 5.

| Measured elapsed segment | Donor | R000 | Donor change |
| --- | ---: | ---: | ---: |
| 8-1 control → first flag attachment | 5,881 | 2,411 | +3,470 |
| Flag attachment → castle countdown | 160 | 126 | +34 |
| Castle countdown → clock finished | 56 | 201 | −145 |
| Clock finished → six-interval timer | 32 | 32 | 0 |
| Six-interval timer → next-level load | 180 | 110 | +70 |
| Next-level load → playable 8-2 | 160 | 166 | −6 |
| **Playable 8-1 → playable 8-2** | **6,469** | **3,046** | **+3,423** |

The donor freezes clock 055 and takes the no-fireworks path (counter $FF).
The six-interval timer reaches zero at 21182. Ending music clears at 21251
and permits the next load, 69 updates after the timer is ready. The shorter
clock conversion accounts for the donor's 47-frame post-flag advantage.
At the observed
bounce velocity and gravity, an exact two-update rising Y165 transfer to the
same left-side shaft would need Mario at X6006 rather than X5966.9375, an
additional 39.0625px at contact. The observed descending attachment does not
supply the early castle trigger proposed in E017.

## Transfer limits

At the measured R000 spawn on 9669, grant the Beetle an immediate rightward
turn and uninterrupted 0.5px/update. The walk from X4528 to the observed
final-bounce X5949 still takes 2,842 updates, putting the earliest arrival
at 12511, 2,167 frames after R000's flag and before charging Mario's bounce.

A single continuous rightward shell kick from the observed shallow-contact
X4637 also lacks a late recontact. Grant Mario the same initial X and
continuous speed 2.5px/update, and grant the shell intact retention at
3px/update through every obstacle. When the shell first reaches or passes
X5949 after 438 updates, it is at least 219px ahead, outside stomp range.
This bound assumes no shell stop, speed change or extra displacement.
The measured floor-bypass mechanism leaves open a distinct late actor source
or fast transport with a later recontact. No section or full-run gain was
verified.

Run `python3 experiments/E068-eight-one-beetle-ending/analyze.py` to check
[the compact evidence](evidence.json) against the retained local replay.
