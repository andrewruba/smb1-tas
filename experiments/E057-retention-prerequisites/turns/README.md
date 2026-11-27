# Current7900 pack: turning oldest Spiny0

Source/evidence review after E056 final9694b05. No emulator runs, changed inputs,
gameplay state changes or external retrieval. **No concrete ordinary contact can turn
current oldestSpiny0 before its collision window closes.** Stop this specific
old-enemy-rescue arm. A later replacement sequence remains a different objective;
this finding does not close all possible inventory or ending routes.

## Actual starting inventory

E056 stair-pass is alive at7900, MarioX3372.25/Y112, grounded/raw0, camera3188,
SideCollisionTimer0. The source movie is only verified through7900; its later
suffix is not evidence. All five ordinary slots are occupied:

| Slot | Object/state | X/Y | Horizontal motion |
| --- | --- | --- | --- |
|0|Spiny0|3240/184|left0.5px/update|
|1|Lakitu0|3401.875/40|right, raw13|
|2|Spiny0|3303/184|left0.5px/update|
|3|Spiny egg5|3382.5/252, Y-high0|stationary horizontally|
|4|Spiny0|3328/168|left0.5px/update|

The old0-to-slot2 gap is63px, toslot4 is88px, and to the already-born egg142.5px.
Old0 is the leftmost potential collision participant. Its path toward the
left bound is plain floor: retained RAM columns3104–3312 contain only floor
`$54` at208/224. The staircase starts3328; there is no left wall or bumpable
block betweenold0 and its offscreen boundary.

## Existing contacts cannot close these gaps

Normal Spiny walking speed is±8, or0.5px/update. Landing initializes this speed
and selects a direction; side or enemy contact reverses the sign. It does not
create faster chase speed (11782–11810,11845–11892,10872–10898). Old0 continues
left at that same maximum rate on the measured plain floor.

Therefore another currently existing Spiny to its right cannot reduce its
horizontal gap while moving left. Rightward turns only increase that gap.
Falling from a stair does not add horizontal displacement. Egg3's birthX is
already fixed; moving Mario now can affect its landing direction, but cannot
relocate it toold0. Its eventual±0.5 walking speed still cannot catchold0.
The differing heights, landing parity and possible stair-face reversals do
not bypass this horizontal prerequisite. Inclusive collision boxes need
approximately10px origin separation, far less than the current63px minimum.

EnemiesCollision explicitly excludes Lakitu and Piranha as either participant
(10740–10775). Ordinary Spiny/Spiny contact would indeed reverse both enemies
(10813–10898), including an egg's direction bit, but it first needs actual
box overlap and an unset pair-collision bit. No present pair can supply that
overlap withold0 under these ordinary motion branches.

Direct Mario contact is not a safe substitute. Depending on approach, the
injury branch may reverse a Spiny before injury, but current Mario is small
with status0; the result is death. Falling/above contacts route a Spiny to
InjurePlayer directly. Existing injury invulnerability skips the relevant
reaction before it can supply the proposed safe turn (10555–10627,10702–10712).
No current star/fire/shell or local bumpable block provides another live turn.

## The collision deadline is earlier than erasure

The camera-left erasure bound for this Spiny isX3116, inclusive. At unchanged
camera3188 and uninterrupted−0.5 motion, old0 survives through8148/X3116 and
erases8149/X3115.5. That is not its useful enemy-contact window.

The masked bounding-box check runs before movement. At pre-move integerX3180
(camera−8), the left mask becomes4 and the enemy box becomesall255. The same
threshold is directly observed on the former slot3:7740 endsX3180.5 with mask0;
7741 begins from that position, endsX3180 with mask4 and an inactive box.
Source:12058–12109,14194–14282. Enemy/enemy collision requires a zero masked
offscreen value for both participants and runs only on odd internal counters.

Transferring this exact phase to currentold0 gives first masked update**8020**.
Frame8019 is unmasked but has even counter220; the last eligible ordinary
enemy/enemy collision update is therefore**8018**, counter219. These are
source projections, not new observed frames. Advancing the camera only makes
the left boundary reachold0 earlier; moving Mario left cannot move it backward.

## A future birth cannot rescue this old enemy

FrenzyEnemyTimer is108 at7900, so its next normal expiry is8008. All five
ordinary slots are full; the empty special slot5 is rejected by the Spiny
allocator before it resets the timer (7260–7271). Thus timer expiry alone
does not create another collision partner. Waiting with the current pack
cannot insert an extra egg before one ordinary occupant is lost.

Even granting an otherwise unavailable free ordinary slot exactly at8008,
a new egg startsY32, vy−3 and zero horizontal speed. It is still high above
floorold0 after the ten updates remaining through8018. A replacement cannot
reach the required floor-height overlap in that interval. Clearing another
slot would not fix this late-birth vertical gate without an additional timer
or launch mechanism that is absent from the current state.

Ordinary camera advancement removes the leftmostold0 before it can remove a
trailing floor Spiny. The fixed existing egg remains inside the right bound
and above solid stairs; Mario cannot move its birthX or remove its support.
Removing Lakitu defeats the required spawning source, and its reappearance
counter is not an immediate replacement source. No affordable alternate
empty-slot-and-early-birth sequence is established here.

## Moving left changes a later replacement problem

Mario can move left to change Lakitu's later position, but that does not alter
the current egg or the already-grounded walkers. Under the unchanged branches,
the first useful ordinary vacancy isold0 itself on8149; its next empty-slot
visit8150 can attempt a new birth if Lakitu, height and parser conditions permit.
That creates a new occupant afterold0 is gone; it does not rescueold0.

Left movement keeps camera3188 fixed, not lowered. On returning right, camera
motion is not deferred until a previous maximum worldX: with storedrelativeX
>=112, timer0 and no scroll lock, every positive integer movement is scrolled.
The present relativeX is184.25, with fewer than12 camera pixels before the
EndFrenzy region3200. A small left shift followed by a substantial return is
therefore not free. A deeper shift changes the80/112 scroll branches but still
needs measured return cost, collision-timer suppression, survival and new birth
coordinates (ScrollHandler4165–4217). No ordinary-return saving is assumed.

The next useful research state would need a newly specified replacement whose
birth/contact coordinates overlap another still-collidable old enemy, plus an
actual camera-safe departure. Merely sustaining five slots or changing
LakituX is not that prerequisite. Currentold0 cannot be the target of a fresh
ordinary birth from7900 under the verified timer/occupancy/contact gates.

## Evidence check

`audit.py` reads only pinned files and verifies the retained `facts.json` (`--write` regenerates it). It checks
the full7900 inventory, actual historical masked-box boundary, flat-floor
terrain, and the fixed-camera position/counter projections. Six pins include
verified source, RAM definitions, full stair-pass trace, final E056 summary
and evidence. No source-based projection is labeled a successful replay.
