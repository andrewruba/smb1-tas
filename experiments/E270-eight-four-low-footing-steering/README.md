# E270 · Vary airborne steering from the lower 8-4 raised-pipe support

R000 enters the raised pipe on 16184, reaches playable fish-room
control on 16354, and finishes on displayed frame 17,868. E129's
usual Y96 route misses effective Down by 1/16 pixel on 16183. E165
verified two different Y112 footholds but only tested eight short
steering preparations before sustained Right+B. Test all effective
airborne steering from those exact roots before discarding the lower
contact as a race option.

## Measured roots and search bounds

Use the two E165 pinned original-start observations on 16163. The
forward root is X2420.0625/Y112, raw zero, cache 40, force 152.
The reverse root is X2420/Y112 with force 136. At Y72 or below the
right-side probe can still contact the pipe when X is at least 2419.
It can reset rightward speed and move Mario west a pixel. The source
dry arc cannot rise above that probe before 16173 even with a running
jump and A held. Steering left first or accelerating during the west
clearance can change the speed on the first update above the side.

Validate the E155 ground and airborne step against all adjacent
gameplay updates from both pinned E165 traces on 16163–16183.
Replay the known X2428.375 comparator arithmetically. Use the loaded
E025 pipe and ceiling tiles. From each root force a fresh A on 16164
and independently vary all four horizontal masks. After launch, vary
Left/Right and A independently while airborne. After the first Y64
support, allow E155's ground masks without a second jump. Apply
effective Down as a separate candidate on each update from 16177
through 16183, including airborne Down with steering. A grounded
Down plus horizontal input does not request the pipe. Accept a
modeled top contact only with matching pipe tiles and grounded Y64.

Use the existing generous horizontal travel allowance to drop paths
that cannot beat the E165 comparator. Exact-deduplicate movement and
collision state in each frame. Cap each root at 350,000 live states
and 12 million modeled advances. Compare the best actual input
trajectory and the time of its side clearance. A strictly better
modeled Down attempt or actual earlier mouth pose earns original-start
pinned FCEUX replay. An earlier latch by 16183 must load the correct
playable fish room and later beat the calibrated finish to count as a
run gain. Keep output under ignored `local/experiments/E270/`.

## Movement result

E155's movement and collision calculation matches all 40 adjacent
updates in the two pinned E165 traces. It reproduces E165's effective
Down at X2428.375/Y64 on 16183. E270 considers eight airborne masks
per update, with independent steering and A. B does not affect the
airborne movement classes. The ground mask set is unchanged from E155.

| E165 root | Modeled updates | Peak live states | Best effective Down |
| --- | ---: | ---: | --- |
| Forward | 370,076 | 15,120 | Below X2428.375 |
| Reverse | 450,768 | 12,272 | X2429.25/Y64 on 16183 |

The reverse route adds **7/8 pixel** to E165's Down attempt. Fresh A
alone on 16164 and Right+A on 16165 give two westward corrections. The
second puts Mario at X2418/Y102. Left+A on 16166 keeps him west of the
side probe, and Right+A on 16167–16172 builds speed while he is clear.
He first rises above the pipe's side-probe row on 16173 at X2419.0625,
Y69 and raw +7. Right continues through 16182. On 16183 an airborne
Right+Down yields X2429.25/Y64 at raw +24, **6.75 pixels short** of the
two-tile mouth threshold X2436. Neither model root reaches the mouth,
with or without Down, by 16183. The forward result only excludes
histories that can match the overall E165 comparator within the stated
horizontal allowance.

The [selected reverse movie](candidates/reverse-independent-steering.fm2)
replays from power-on in pinned FCEUX. Its frame-16163 starting RAM
matches all 2,048 archived bytes. Every modeled field agrees on all 20
changed updates through 16183. FCEUX records effective Down at
X2429.25 and no latch through 16185. This improves the lower-foothold
approach locally. It still trails E129's verified X2435.9375 from the
usual Y96 route, so no fish-room or full-run timing replay qualified.
[Compact evidence](evidence.json) retains the inputs and hashes.

## Reproduce

Use the archived E165 observations and pinned FCEUX 2.8.0. The report
reads any finished verification in the stated local output folder and
checks its controller inputs and movement state against the model.

```sh
python3 -B experiments/E270-eight-four-low-footing-steering/search.py check
python3 -B experiments/E270-eight-four-low-footing-steering/search.py export
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E270/reverse-witness.fm2 \
  --out local/experiments/E270/fceux-reverse-001 --start 16163 --end 16185
python3 -B experiments/E270-eight-four-low-footing-steering/search.py report \
  | diff -u experiments/E270-eight-four-low-footing-steering/evidence.json -
```
