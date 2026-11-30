# E510 · Test short near-pipe arcs on the fastest 4-2 shore

R000 is the timing reference. E130's fast floor stands at
X1103.0625 on 7038 with 112 camera pixels. E136 clears both
pipes at cap and reaches X1310.5 on 7121, 36.625 pixels
ahead of E500's gap-123 line. The same E130 start can enter
the first pipe's Y144 body, but E409's later clearance
spends the lead at only gap 125. E136 tested longer first
jumps. Shorter holds may change where Mario first descends
onto the pipe and how soon a new A jump is available after
a real camera hold.

## Bounds

1. Authenticate E130's fast floor, E136's capped crossing,
   and E500's wider shore. Read verified `CheckForJumping`,
   `JumpSwimSub`, `DoFootCheck`, `ImpedePlayerMove`, and
   `ScrollHandler`. Compare their actual cap pace, X, height
   and camera margin. Verify the near-pipe tiles at X1152.
2. From 7038 on E130, hold Right+B and start A on 7039–7047
   for 1–7, 9, 10, 12, 13 or 15 updates. Include a single
   preceding Left+B on 7040–7047. These A lengths are outside
   E136's first screen. The E130 low-body tests also changed
   later alignment and return input. Observe the actual first
   stop, shallow Y128 support, body footing and plant clearance
   through 7081. Allow 204 changed histories and 16,000 native
   moves including the restored control.
3. Select up to six actual useful stop or support histories,
   favoring a larger gap than 112 at a lead over E500 and a
   different shallow or interior pose. Test one to three
   Left+B, Left+Right+B, B-only or Right+B updates from an
   actual first reset, plus up to four fresh rehop durations
   from retained genuine Y128 or Y144 support. Allow at most
   96 changed histories and 14,000 moves through 7110. Keep
   plant, run pace, side hold, and real released gap together.
   An end state at ordinary cap must still have enough time
   and camera room to reach X1348 on 7160. Use a favorable
   remaining movement allowance for branch selection only.
4. Pin up to one new useful state from the original start in
   FCEUX. A convincing joint state earns the intended source
   replay by 7160, World 8 by 7710 and playable 8-1 by 7912,
   followed by the calibrated displayed axe. Preserve commands,
   controller 2 and opposing directions. Keep bulk data under
   ignored `local/experiments/E510/`.

### Check the two measured early pipe shapes

The first grid turns up actual Y128 support on 7053 at cap,
and a different rising 7053 side stop whose held approach
reaches X1149.9375/gap 121 on 7068. The unmodified short
follow-ups either hit the plant or lose the tall-pipe
crossing. Compare the two earliest shallow supports with
long fresh jumps on 7054 or 7055, using each even A hold
from 26 to 40. Require actual footing before takeoff.
On the rising-side-stop approach keep its 7044 Left+B and
7045 jump, with odd A lengths 17–29. Compare ordinary Right
and B-only steering while A stays held on the blocked 7054
update. Observe whether the neutral row preserves cached
speed for the first unblocked update. Allow 53 histories and
13,000 native moves through 7132. Pin one actual lead that
survives the near pipe, or the strongest materially changed
shallow or held pose if the pace and camera conditions split.

## Results

All 292 edited histories use 37,652 native moves. The E136
control uses 82 cap steps and one 39/16-pixel step from 7038
through 7121. The first grid finds 127 first stops, 52 shallow
supports and 15 interior supports. A6 on 7039 first stands
at X1140.5625/Y128 at cap on 7053, 16 updates before E136's
retained near-pipe support. It needs a new input to clear the
Piranha. Long fresh A on 7054 clears the first plant by 7066
at cap. That arm supplies a new early tall top for E514.

The separate rising side stop on 7053 holds camera X1028.
B-only steering on 7054 while A remains held preserves
cached speed 40 across the blocked update. In the pinned
A29 continuation it gains **4/16 pixel** over the matched
Right+B comparison at 7110. It leaves the first pipe's
camera hold at gap 122 and reaches **X1229/Y176/raw 40** on
7110. That is 13.3125 pixels ahead of E130's fast interior
exit, with three fewer camera pixels. This particular tape
then stops at the tall pipe. None of the new continuations
combines cap and a useful camera gap through 7132.

Original-start FCEUX matches all 95 samples for the
[held-camera approach](candidates/short-near-pipe.fm2).
No actual earlier 47/0 source entry was found.

[Compact evidence](evidence.json)

```sh
set -o pipefail
python3 -B experiments/E510-four-two-fast-near-pipe-shallows/shallows.py \
  | diff -u experiments/E510-four-two-fast-near-pipe-shallows/evidence.json -
```
