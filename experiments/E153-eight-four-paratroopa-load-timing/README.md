# E153 · Change when the Paratroopas load in 8-4 room two

R000 enters the raised pipe on 16184, starts playable fish
room on 16354 and finishes with 17,868 displayed frames.
Any improved route must advance the actual pipe and verify
the earlier displayed finish and ending from power-on.

E152's direct west-lip route skips the intermediate floor.
Its measured second Paratroopa contact
is on 16087 at X2231.0625/Y148. Mario retains running speed,
but reaches the decorative pipe at Y137. The landing band
ends at Y132. Change when the Paratroopa begins its movement
to test a higher stomp, independently of the jump holds
covered in E152.

In the saved west-lip replay, camera 1921 on 16008 lets the
first Paratroopa load in slot zero. A later threshold at
camera 1977 can keep the X1960 Piranha active through 16031.
All five ordinary slots are occupied before the plant leaves.
In the original sequence, that erasure frees slot one and
the second Paratroopa loads there on 16032. The verified
`OffscreenBoundsCheck` uses the shorter left bound for plants.
A delay may change the actor's height when Mario returns to
it. Delaying the second actor also costs position, so score
the actual stomp and support separately from the slot change.

Use the E152 `plant-bounce.fm2` original-start prefix
through 15984. Take off on 15985 with A held 20, 21 or 22
updates. For the first actor, begin Left+B on 16000–16006
and hold it for one or two updates. Resume Right+B on
16008–16013. For the second actor, begin Left+B on
16019–16027 and hold it for one to three updates. Resume
Right+B on 16031–16036. Use B alone between braking and
recovery, and preserve A when scheduled. Use Right+B at
all other times through 16044. Exclude an overlapping
brake and recovery. The two batches have at most 738 changed
schedules combined, with one control each. Preserve original
commands and controller 2.

Record actual actor allocation, original plant erasure, first
live Y144 support and running position. A live supported
pose with shifted timing earns a separately defined bounce
test. Keep exhaustive output under ignored `local/experiments/E153/`.

```sh
for target in first second; do
  python3 experiments/E153-eight-four-paratroopa-load-timing/loads.py "$target"
done
```

## Continue the measured actor delays

The batches complete 252 and 486 changed histories. In the
earlier-brake batch, the second Paratroopa loads on 16033
in 153 histories and 16034 in 18. In the later-brake batch,
177 delay it to 16033. The fastest one-update shift keeps
X2100.4375/Y144 at raw 40 on 16035, a 5/8-pixel deficit.
The first Paratroopa is absent in that history. The eastward
pipe parser occupies the freed slot with another plant, and
the older first Paratroopa record is passed before the second
one loads. The strongest two-update shift grounds on 16037
at X2103.9375/Y144 and raw 40, a 2.125-pixel deficit.

Use six exact original-start histories spanning those two
delays, the earlier and later west-foot supports, and the
first actor's presence or absence. Take a fresh running jump
one to four updates after each observed landing. Hold A
22–33 updates. Use Right+B otherwise, with either no
brake or one Left+B on 16070 or 16080, preserving any A
hold. With a two-update actor delay, a 16089 contact can
place Mario high enough for the 16100 pipe frame. The
actual stomp, Y and support require playback. The 864
changed inputs and one control end at 16135. Compare
the decorative support, subsequent floor and horizontal
deficit before choosing a raised-pipe continuation.

```sh
python3 experiments/E153-eight-four-paratroopa-load-timing/bounce.py
```

The 864 continuations produce 129 second-actor stomps and
no running decorative-pipe support. The best one-update
shift stomps on 16087 at Y144, four pixels higher than
E152. It reaches the first decorative foot check at Y133
on 16099, one pixel below the landing band. The best two-
update delay still grounds on 16037 at the plant pipe.
Its next jump cannot begin on that grounding update.

## Retiming the high-pipe launch

Keep the same input through 15984, coast with B on 15985,
and jump on 15986 with 21 updates of A. Use Right+B on
takeoff, followed by 9–13 B-only updates while retaining A.
Use a two-update Left+B brake starting 16000–16003, then
B alone until the rightward recovery on 16011–16013.
The 11-update coast and 16001 brake with 16012 recovery
project a 2.25-pixel horizontal deficit and the same two-
update actor delay. Shifting the first jump can put the
plant-pipe foot in the legal band on 16036. From there,
try a fresh A on 16037 or 16038, held 25–30 updates. The
specific 16037, 27-update jump projects a second-actor
contact on 16089 and a decorative landing on 16100.

These 720 fixed histories end on 16105, before a separate
jump would be needed for the extra plant near X2280.
Observe the actual load, first foot, stomp and next foot.
An untested longer route and its timing stay conditional.

```sh
python3 experiments/E153-eight-four-paratroopa-load-timing/retime.py
```

All 720 histories find the west support on 16036. The second
Paratroopa loads on 16034 in 156 histories. There are 249
stomps and 13 live decorative-pipe supports on 16100. Pinned
FCEUX from power-on matches all 25 overlapping observations in
the [selected jump](candidates/decorative-bounce.fm2). It stomps
on 16089 and grounds at X2261.4375/Y128 with raw speed 40 on
16100. This position still gives up too much distance for the
first possible running foot check at the raised pipe.

## Cross above the extra plant

The small-deficit branch supplies a separate route. The
missing first Paratroopa leaves the lower-floor landing open.
A short jump off the west lip can land there early, then a
full running jump can clear the extra X2280 plant from
above and land near the decorative pipe's east edge. The
source projection for A on 16036 and A on 16071–16101
reaches that east support on 16114. It preserves enough
horizontal progress for the later raised-pipe right foot.
Measure the plant clearance and actual support first.

Use the three archived one-update shifts on 16035 at
X2100.375–2100.4375. Jump on 16036 for one or two A
updates, or on 16037 for one. For the next jump, test
16068–16074 with A held 25–32 updates. Use Right+B on all
rows and retain the independent A windows. The 504 fixed
histories and one control end at 16118. Compare the east
support, running cache and usable next takeoff to prior
raised-pipe approaches. Keep frame 16183 as the actual
pipe-entry gate.

```sh
python3 experiments/E153-eight-four-paratroopa-load-timing/overplant.py
```

All 504 histories land on the lower floor. The jump over the
plant reaches the east support on 16114 in 27 histories and
on 16115 in 45. The [selected route](candidates/east-pipe.fm2)
from power-on matches all 26 overlapping FCEUX observations
and reaches X2297.9375/Y128 at raw speed 40 on 16114. This is
five eighths of a pixel behind the uninterrupted reference
line. Two archived histories reach that position with different
acceleration remainders, 96 and 140.

## Jump from the east support to the raised pipe

Start with those two measured histories through 16114. Try
a fresh running jump on 16115, or one Right+B or Left+B on
16115 followed by the jump on 16116. Hold A for 29–32
updates. Following the initial takeoff, keep B alone for
zero through 31 airborne updates, preserving the scheduled
A hold, then resume Right+B. The stock game uses the running
vertical profile at takeoff. Coasting during the arc varies the
acceleration remainder without slowing a capped runner. A
Left+B step before launch can change the approach phase. The
projected right foot reaches the raised face on 16163 at a
height where the tested arc lengths can snap to Y96.

The 768 changed histories and one control end on 16168.
Observe X, cached speed, force and side mask on each live
Y96 footing from 16162 through 16167. Compare the result
to E129's near entry. Any distinct useful footing earns a
separate controller test for the real 16183 pipe latch.

```sh
python3 experiments/E153-eight-four-paratroopa-load-timing/wall.py
```

All 384 live running footings occur on 16163. There are 128
at X2419.375 facing left and 256 at X2419.4375 facing right.
Each carries running cache 40 and comes to a stop at the side.
The older X2419.1875 foothold needs room to move west before
its right side probe has risen above the brick. The new starts
advance X and change the incoming force and facing. A short
Left input may get the probe out of the face on the early rise.

## Continue every measured footing profile

The wall data give 125 representatives by footing position,
direction, side mask, cached speed, acceleration remainder and
previous action buttons. Branch from each of the two east-pipe
histories at 16114. Preserve its route to the selected footing
on 16163, then use fresh A for one, two or three updates. Through
16167 try E129's neutral, neutral, Right, Right sequence, or
replace exactly one of the first two inputs with Left or the
third with neutral. Hold Right on 16168–16174 and use E129's
Left+Right then Right+B tail through 16182. Use Down on 16183.
Also test five and six A updates on E129's unaltered direction
sequence, trying Right+B+Down on the sixth-hold variant for an
airborne landing. Use Down alone on 16184 and 16185.

These 1,875 changed histories and two controls end on 16185.
Observe the side clearance, first Y64 support, effective Down
and actual raised-pipe latch. Only an earlier live latch earns
a full-run timing attempt.

```sh
for seed in 0 1; do
  python3 experiments/E153-eight-four-paratroopa-load-timing/drop.py "$seed"
done
```

Across both batches, 70 changed histories first enter the
raised pipe on 16184 and 128 on 16185. None enters on 16183.
The best effective Down at Y64 reaches X2435.1875 on 16183,
13/16 pixel short of the mouth and 3/4 pixel behind E129.
The furthest airborne Down reaches X2434.875 at Y62.
The grounded movement model matches 13,493 observed updates.
Its 1,392 further ordinary ground updates from 42 qualifying
starts find no faster entry.

Pinned FCEUX 2.8.0 verifies the [raised-pipe route](candidates/raised-pipe.fm2)
from power-on, matching all 22 shared samples. It first
enters the pipe on 16184, reaches playable fish-room control
on 16354 and reaches underwater control on 16719. A separate
original-start timing replay measures the displayed axe on
17,868 and the ending on 18,757, tying R000. [Evidence](evidence.json)
