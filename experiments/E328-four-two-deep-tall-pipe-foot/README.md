# E328 · Enter the 4-2 tall pipe one tile lower

E311 enters the intended source pipe on 7161, the World 8 pipe on 7711
and playable 8-1 on 7933. A correct source latch by 7160 can test the
earlier World 8 pipe and playable split. The approach target is at least
X1336.625 with 132 integer camera pixels and destination 47/0 on 7152.
[E311](../E311-four-two-native-remake-start/README.md)

## Starting state and hypothesis

Use E326's original-start `earlier-ledge.fm2` after 7079. Its SHA-256 is
`e091d95f3a1f901aa9aedf1c96b8346ee1977656f43cca385c4797822516ac0e`.
The pinned root is X1205.5625/Y112, raw and cached speed 40, force zero
and camera X1093. E327 builds a Y80 support inside the X1248 pipe and
advances underneath the raised plant. Its verified box samples show the
descending plant can reach Mario's top at Y100 on 7127. A Y96 support
would move his top to Y116, while the collision timer could still hold
the camera. [E326](../E326-four-two-early-near-pipe-rebound/README.md)
· [E327](../E327-four-two-earlier-tall-pipe-body/README.md)

E042's saved terrain puts the pipe top at Y96 and body tiles at Y112 and
Y128. The small right-side probe first sees solid at integer X1235.
The right foot can see the body at X1236. At descending Y85–95 it takes
the deep foot branch before the side probe. A rightward step starting
west of integer X1235 can reach X1237–1237.4375 at cap, then the first
west correction leaves X1236–1236.4375. A leftward piece of movement on
the next update can then produce an eastward correction. On normal Y96
support, the left side probe needs at least X1246 for eastward nudges.
The distance available before landing depends on the actual fall phase.
[Terrain and probe evidence](../E042-top-clip-force-phase/ordinary-second-pipe/README.md)
· [Movement rules](../../docs/ACCELERATION.md)

One source-predicted witness uses A+B on 7080, Left+B on 7081, B alone
through 7090, Right+B on 7091, then B alone on 7092. It predicts
X1234.9375/raw 40 on 7091 and pre-foot X1237.4375/Y86 on 7092. A
Left+B pulse on 7093 tests the immediate east correction. The same
arithmetic reaches Y97 on 7096 and leaves Mario several pixels west of
the X1246 side probe. The fixed witness tests the deeper contact. Other
jump and coast lengths test whether the low support gives more room to
advance inward before that side probe has to take over.

## Bounded trial

1. Use Right+B except for fresh A on 7080–7082, held for one, two or
   three updates. Compare B-only or Right+B on takeoff. Independently
   begin a one- or two-update Left+B interval on 7081–7084, coast with
   B alone until the Right+B restart on 7087, 7089 or 7091, then compare
   B alone and Right+B on 7092. The brake or coast takes precedence
   over the takeoff direction if they overlap, and the A bit is always
   independent. Keep the explicit E327 five-A approach as a shallow
   control. Run at most 865 changed controller histories through 7094
   and 24,000 native advances. Compare the unmodified E326 path against
   its pinned observations. Retain at most four distinct first deep
   west contacts with post-contact X at least 1236 and Y85–95. Rank
   by later room to nudge before landing, then X and force, and retain
   the source-predicted witness if observed.
2. From each retained first contact, vary B, Left+B, Right+B and
   Left+Right+B independently on the next two updates. Use B thereafter
   through 7109, with at most 64 changed histories and 12,000 native
   advances across all roots. Track raw/cached speed, actual X
   correction, foot height, side timer and camera through settling.
   Distinguish a lower foot contact from a Y96 body support capable of
   further eastward nudges. A useful support must stay inside the pipe
   on the eastward-correction side, with live gameplay and enough
   relaxed forward motion to meet the 7152 source approach. A release
   requires its own bounded definition and must measure actual plant
   clearance and preserve the 132-pixel separation.

Keep both controller ports, commands and simultaneous directions.
Replay the strongest distinct contact from power-on in pinned FCEUX
after coordinating the replay lane. Keep selected movies and compact
evidence here, and native trial outputs under ignored
`local/experiments/E328/`.

## Verified result

The 757 changed scouts use 18,464 native advances and find 20
deep contact histories with 18 distinct states. The unchanged E326
control matches all 12 overlapping FCEUX observations, and the shallow
E327 controller history matches all 16 saved native observations.
The predicted route reaches X1236.4375/Y86 at camera X1125 on 7092
after the right foot corrects Mario west by one pixel.

The 64 changed recoveries use 9,059 advances and produce 16 histories
with Y96 support. On the [selected route](candidates/deep-foot.fm2),
Left+B on 7093 followed by B yields three eastward foot corrections,
reaching X1239.375/Y93 on 7095 without advancing the camera. The
ordinary foot snaps to Y96 on 7096 and the right side pushes Mario
back to X1238.375. That support is **7.625 pixels west of X1246**,
where the left probe could sustain eastward corrections. Every tested
Y96 support remains west of the gate, so no plant release qualifies.

The pinned original-start FCEUX replay matches all 31 native full-RAM
observations. The foot hooks on 7092–7096 read right tile `$14`,
left air, and vertical nibbles 6, 7, 10, 13 and 1. The last sample
confirms the change from deep correction to ordinary ground support.
No earlier source or next playable event was measured.
[Compact evidence](evidence.json)

```sh
python3 -B experiments/E328-four-two-deep-tall-pipe-foot/deep.py run
python3 -B experiments/E328-four-two-deep-tall-pipe-foot/deep.py pin
python3 -B experiments/E328-four-two-deep-tall-pipe-foot/deep.py report \
  | diff -u experiments/E328-four-two-deep-tall-pipe-foot/evidence.json -
```
