# E349 · Search the coupled first 4-2 shelf approach and release

E311's correct source entry on 7161 reaches World 8 on 7711 and
playable 8-1 on 7933. An equivalent source entry by 7160 can target
World 8 on 7710 and playable 8-1 on 7912. The first-shelf requirement
for the ordinary capped source approach is X564.125 with running
speed and 132 integer camera pixels on 6843. Actual correct entry,
playable split and calibrated original-start finish remain the scores.

E339 allows only Right+B or up to two B-only coasts after 6802 and
stops at the first open Y112 shelf. It finds X564.375 with 129 camera
pixels, and X563.5 with 132. A change in late steering can affect a
remaining side correction or the facing and force at the shelf edge.
A different landing can make another A edge usable before the
ordinary carry. Test both the approach and the actual movement after
the shelf, with no fixed brake and launch recipe.

## Bounded comparison

Use the E311, E318 and E294 power-on roots after frame 6796, their
full RAM and loaded tile rows, and the E339 phase witnesses as
controls. Reuse the verified E333 horizontal and vertical step,
side corrections and camera update. Check it against controls
through 6843 wherever the actual tiles and ordinary player state
agree. The verified game routines are `PlayerPhysicsSub`,
`LRAir`, `ScrollHandler` and `ImpedePlayerMove`.

Compare all effective Left/Right and B combinations in air. Permit
a fresh A after any checked ground contact and retain the actual
previous-A and fall state. Include the effective grounded Up/Down
filter classes already used by E339. Keep the full motion, X/Y,
camera and side timer when merging histories within a frame.
Include simultaneous Left+Right. Use a generous movement bound
of two raw speed units per step up to 40, allowing a full
one-pixel east correction when that is stronger, to prune
only states that cannot reach X564.125 by 6843. Count each root's
coverage separately. Limit each root to eight million model advances and
300,000 retained states. Report any interrupted layers.
A model terrain departure or a state where the enemy and ordinary
movement assumptions fail leaves this comparison.

A jointly qualifying modeled route earns up to four native replays
from its original-start movie with both controller ports and movie
commands preserved. Retain one middle diagnostic where useful.
Measure through 7160 and the correct area load. Independently pin
any qualifying World 8 latch and playable split, followed by full
calibrated replay. Keep unselected movies and raw traces under
`local/experiments/E349/`.

## Joint camera prune and additional floor roots

The first comparison completes the remake and early wall-jump roots.
The faster E294 floor hits the advance limit in the final layer.
Repeat that root with a camera-and-pace bound, then apply the same
comparison to the eleven verified E316 floor phases used by E339.
Deduplicate identical exact root states, keeping one original movie.
Use eight million movement checks for the repeated faster root and
four million per new floor phase. Keep the original width limit.

Without a later side-timer reset, ordinary scrolling cannot increase
a gap beyond 112 after the current hold ends. Give the player all
optimistic progress through the remaining timer and retain the
state if that could produce a 132-pixel gap. If not, a new collision
must trigger another hold. That collision clears raw speed, and
reaching raw 40 again takes at least 20 updates at two raw units per
update. Grant the collision one cap-speed step and a bonus eastward
pixel, then grant the remaining capped travel and one-pixel motion
when beneficial. The earliest future reset gives the greatest such
endpoint bound because replacing a capped step after the reset can
add no more than that step before it. Discard only states failing
both allowances. Keep separate counts for the camera prune and
the original position prune.

## Results

The model matches all 47 updates for each of the remake, early
wall jump and both pinned E339 witnesses. It matches 28 updates
of the faster E294 route before the first mutable head contact.
On 6825 that actual route replaces the overhead brick in the
buffer and clears vertical speed, so it leaves the static-terrain
comparison at that update. Mutating contacts were counted and
excluded separately.

The first pass completes the remake and early roots. The faster
root uses all eight million allowed updates and stops in the
6843 layer. The joint prune completes its repeat and all eleven
additional E316 phase roots. That pass checks 8,618,848 movement
updates, with 2,400 inherited phase updates checked against the
archived controls. No variant qualifies at X564.125, raw 40 and
132 camera pixels. The runs use 18,716,792 exact model advances
in total, including the interrupted pass.

The result covers the observed terrain and named floor states.
Intermediate landings and new jump inputs remain in the model
until their ongoing pace or camera bounds fail. Mutable brick
contacts, moved actors and changed terrain need separate trials.
No native source timing follow-up qualified in this static
terrain family.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
mkdir -p local/experiments/E349
python3 -B experiments/E349-four-two-open-shelf-carry/continuous.py screen \
  > local/experiments/E349/screen.json
python3 -B experiments/E349-four-two-open-shelf-carry/continuous.py joint \
  > local/experiments/E349/joint.json
```
