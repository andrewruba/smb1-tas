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
