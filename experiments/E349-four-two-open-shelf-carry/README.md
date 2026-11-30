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
