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
180-second wall limit. Retain 8-1 through 28 updates after 8-2 becomes playable. Record post-frame RAM from 14942 through 21440; read-only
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
