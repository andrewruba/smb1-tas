# E367 · Search independent steering from the early 4-2 tall-pipe support

The E311 remake latches the intended source pipe on 7161, the World
8 pipe on 7711 and playable 8-1 on 7933. A candidate needs the
actual correct 47/0 source entry by 7160, World 8 entry by 7710 and
the earlier playable split, followed by the original-start calibrated
displayed axe replay.

E327 verifies X1247.375/Y80 grounded inside the tall pipe on 7100.
One grounded exit stays alive past the plant with enough forward
movement for X1328.25 at best on 7152. The slower eastward nudges
retain more camera separation and can run into the descending plant.
E327 used short release recipes. A different combination of fresh
A, direction changes and low-speed steering may use the first body
support while preserving both movement and the camera hold. First
grant plant clearance to see whether ordinary terrain movement has
enough time. Any promising path must still survive the live plant.

## Bounded comparison

1. Use E327's pinned original-start `early-body.fm2` and `under-plant.fm2`
   traces at the first frame-7100 Y80 support. Deduplicate identical
   movement states. Read the loaded tall pipe, far brick and source
   rows from the measured camera at each support. Verify the E327
   original-start receipt and replayed controls. Check the behavior
   of pipe body feet and sides, `PlayerHeadCollision`, `DoFootCheck`,
   `ImpedePlayerMove` and scrolling in the verified source. Use the
   E349 exact dry movement step only where it agrees with these
   ordinary tall-pipe controls. Report and exclude unsupported
   special tiles or new mutable head contacts.
2. From each distinct checked support keep independent grounded
   input classes, all four air directions and optional fresh A on
   each grounded update through 7152. Preserve simultaneous
   directions. Track X, camera and the exact horizontal and
   vertical state. Use E349's favorable running and camera bounds
   for the ordinary X1336.625/raw 40/132 camera approach. Count
   terrain exits and other unsupported contacts. Allow 12 million
   movement checks and 450,000 states per layer for each of the
   at most two distinct pinned starts. This arithmetic grants plant
   clearance and supplies no actual survival claim.
3. Replay at most four joint qualifiers in the native harness with
   their exact input paths, both ports and original movie commands.
   Check actual plant clearance, held camera, position and correct
   destination. A live pass earns separately bounded source and
   World 8 timing continuations with pinned original-start FCEUX
   verification through playable 8-1 and the displayed axe. Keep
   raw traces and unused movies under ignored `local/experiments/E367/`.

## Grounded east release comparison

The independent-jump comparison reaches its layer limit on 7110.
Keep that interruption explicit. Test the distinct low release that
E327 verified in the emulator. Keep A released while Mario stays at
Y80 inside the tall pipe. Explore the exact grounded inputs and allow
the ordinary first east run-off; exclude a west exit or a drop from a
different height before that run-off. Once the east run-off occurs,
allow fresh jumps and any of the original movement classes through
7152. This second arm has the same 12-million-move and 450,000-state
ceilings. It asks whether the verified low route can keep the gap
without needing an early jump through the plant's vertical band.
