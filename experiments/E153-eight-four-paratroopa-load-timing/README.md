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
