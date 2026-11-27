# Powered-route prerequisite: the already revealed 8-2 mushroom

Source-only recommendation prepared before reading any E053 result. This audit
adds no emulator runs or controller histories. Root separately owns E053's
committed two-history acquisition pilot. `source-facts.json` pins ten source and
historical-evidence files; `baseline-states.csv` copies seventeen R000 rows.

## Observed acquisition opportunity

The8-2 block atX1600/Y144 is metatile55, a mushroom/flower item block. R000
already bumps it on11620: MarioX1600.5625/Y140, raw40, and slot5 becomes
powerup46 atX1600/Y136/state1. Thus acquiring it does not first require finding
a new item or approaching an unhit block. R000 misses it because it continues
right while the item rises.

`SetupPowerUp` creates slot5 at the block's X and Y−8 (`prg.asm:6050–6084`).
`GrowThePowerUp` moves it up and advances state only on FrameCounter mod4=0;
collision is enabled from state6 (`6110–6139`). R000 reaches that state on11639,
at mushroomX1600/Y131, while Mario is alreadyX1648.0625/Y153. The mushroom
starts rightward movement on11688 at1px/update and disappears on11699 as the
camera leaves it behind. These are actual unchanged trace observations, not a
universal item lifetime; holding the camera back changes the erase condition.

The adjacent terrain is continuous floorY208. A brick atX1584/Y144 and the item
atX1600/Y144 form a two-block overhead obstacle. The next cannon isX1680,
top176/body192. A simple vertical pickup jump directly under the mushroom would
hit the block again. A player just to its right, X1608..1611, has headX+8 outside
the block while retaining horizontal body overlap with the item's box.

The baseline branch11611 is grounded atX1578.0625/Y176, raw40, force244,
cache40, facing/moving1, RunningSpeed40, RunningTimer0. Both the E025 trace and
the separately pinned E017 physics trace describe that state.

## Fixed diagnostic proposed to root

Two changed histories share this prefix, starting after11611:

| Frames | Buttons |
| --- | --- |
|11612|Left|
|11613–11616|Left+A|
|11617–11630|Left|
|11631–11634|Neutral|
|11635|Left+Right|

The first holds A alone11636–11651; the second is neutral11636 then holds A
alone11637–11652. Each then holds Right+B through11730. Unrelated controller
bits, second-port inputs, original prefix and remaining movie tail stay intact.
Simultaneous Left+Right is intentional. Root's committed config is authoritative;
this is the source rationale, not another input generator or executed family.

Conditional arithmetic predicts the delayed first jump still bumps the item on
11621. That lies in the same quarter-rate emergence interval as11620, leaving
its first collectible frame11639 unchanged. The delayed bonk lands on11634.
Left braking followed by four air-neutral updates leaves X1608.8125/raw9 there;
the grounded Left+Right skid on11635 sets raw1/force160 and X1608.875, facing3.
An immediate A jump preserves the tiny1/16px air drift. One neutral ground
update instead yields raw0/force0 before the later A jump. Neither predicted
head probe re-enters the block column.

This calculation relies on the measured branch state and the source order:
physics uses old facing/moving; grounded animation can skid-reset raw speed and
force; facing then updates; friction applies; fresh jumps skip grounded skid
(`4702–4788`, `4992–5140`). It is **not** a simulated or measured new trajectory.
Actual landing, collision bits, forces and pickup must decide whether it holds.

## The crossing Bullet Bill is a decisive control

An already initialized leftward Bill occupies slot2 atY168. On11641 it isX1620,
and on11643 it isX1617. Cannon Bills use box9, offsets(+3,+14,+13,+20), while
small Mario uses(+3,+20,+13,+32) (`5685–5710`, `12026–12038`). The item's
quarter-rate increments on11623 establish that the odd movie frames here have
even FrameCounter, the eligible ordinary enemy-collision phase.

For the first pickup jump, the source prediction is:

-11641: MarioX1609.25/Y153 has right edge1622; Bill's left edge1623 leaves a1px
 gap.
-11643: MarioY147 has bottom179; Bill's top182 leaves vertical clearance.
-11651: Mario is approximatelyY127, overlapping the mushroom atY128; this is the
 predicted pickup, followed by ordinary powered control around11711.

The later jump instead predicts Y150/bottom182 on11643. This can overlap the
Bill while rising. `ChkForPlayerInjury` allows a stomp when playerY+12<enemyY,
and the Bill stomp writes player vy−3 (`10556–10576`, `10621–10669`). It therefore
may survive but lose ascent height needed for pickup. That is a useful narrow
edge control, not a second promised pickup. No branch prediction assumes that
the inherited enemy history survives a collision unchanged afterward.

## Budget and continuation gate

E016's verified ordinary no-firework route reaches the pole12374,101 frames
before R000's Bill-assisted12475, but starts8-3 later. E050 quantifies113.05
full-speed-equivalent frames of local slowdown in R000's final alignment. These
observations make a pickup plausible enough to measure; they are not freely
available slack in an arbitrary altered cannon history.

The primary predicted pickup near11651 is about69px behind R000's position on
that frame, or27.6 full-speed-equivalent updates. Growth adds59 nonmoving
updates; reacquiring running speed could add further time. A rough total near
100 updates is within the measured slowdown scale, but this is only a budget
estimate. Growth freezes ordinary timers and cannon motion while RNG/counter
behavior differs. It can change later shot history and the ending clock, so the
old wait cannot simply be shortened by the same number of frames.

End11730 was recommended because it should include pickup, growth and initial
powered recovery before a Right+B-only continuation reaches cannon1680. A longer
straight run would mainly test an omitted jump at that cannon. The diagnostic
gate is live engine8/status1/size0 after an actual engine9 pickup, with exact
enemy/contact context. Acquiring power is a reusable setup, **not a time gain**.
A later separately defined continuation must compare accepted lower Bill flight,
full flag shortcut, clock/fireworks and correct8-3 control against13122; retaining
power through the next level must also be observed.

## What power could change, and the current limit

Status/size at$0756/$0754 survive ordinary InitializeArea's clear through$074b;
the intermediate display temporarily saves/restores status (`2135–2145`,
`2254–2273`, `793–804`). This provides a source carry path, not a powered replay
through8-3/8-4.

Big Mario does not move faster or reach an earlier ordinary foot/pipe/axe
threshold. Feet remainY+32 and lower sidesY+24. Standing head changes fromY+18
toY+4; a genuine ordinary brick shatter writes an empty tile and vy−2 rather
than the small-player bump's vy0 (`6150–6225`, `6324–6337`). The8-3 HammerBro
platforms contain breakable51 rows atY80/144, X960–1072 andX1840–1952. Those are
real new geometry-editing opportunities for a powered route. However R000
already traverses that section at running speed, so brick destruction alone
has no demonstrated timing payoff. The rejected upper-side flag-shaft idea
remains rejected: that probe skips climbable tiles.

The inspected8-4 rooms are primarily solid62 and pipe tiles; power cannot
shatter those or remove the raised pipe. The sole inspected5f item block at
X2400/Y144 is handled as an unbreakable item block for both sizes. No justified
raised-pipe shortcut follows merely from having a larger head. The bigger
standing enemy box is one pixel wider on each side and extends12px upward;
that could change a precise enemy-contact window, but no winning such contact
is established here. It needs an actual powered entrance state and a separate
source-backed gate rather than reusing a small-player trajectory as proof.

Therefore the justified immediate experiment is the small acquisition/survival
prerequisite only. Neither this audit nor a successful pickup alone establishes
an affordable full powered route or a new time-saving glitch.
