# Revealed hidden-block route: retained evidence and conditional timing bound

Source and existing-observation audit only. **Zero new input histories, emulator
updates, or replay runs.** `facts.json` pins all 13 inputs; `audit.py` reconstructs
the counts and selected terrain. This does not reopen the parked roof work.

## What the saved observations establish

The target is the hidden coin block at world X2400, tile row Y144. In this loaded
page its block-buffer address is `$0646` and its hidden value is `$5f`.

| Saved evidence | Coverage | Result |
| --- | --- | --- |
| E044 `observed-001/geometry-ram.csv` | 5 observed histories, 384 complete RAM snapshots each,16037–16420 | No `$23` or `$c4` at `$0646`; all295 samples across16125–16183 are `$5f` |
| E044 `recovery-observed-001/geometry-ram.csv` | 32 observed histories,335 complete RAM snapshots each,16086–16420 | No `$23` or `$c4`; all1888 samples across16125–16183 are `$5f` |
| E038 `approach-001/entries.csv` | All414 archived entry RAM snapshots | Every one retains `$5f` |
| E038 `useful.csv` and `paths.csv` | All archived compact rows | No logged Y112 ground near X2400; no post-frame state in the exact head-activation region below |

These counts include automatic baseline/noop observations; they do not mean37
distinct input histories. The zero tile values elsewhere in E044 occur before
loading or after leaving/resetting the area. The direct frame16125–16183 checks
avoid that ambiguity. All37 histories have complete RAM coverage across that
59-frame interval, so an activation followed by a quick replacement could not
hide between samples.

E038 performed925,728 adaptive expansions and64 selected continuations. Its
worker writes full RAM only for entries and terminal controls; intermediate
`useful.csv` and `paths.csv` omit the tile state. Its usefulness predicates
(`search.lua`128–132) also do not specifically retain a hidden-block activation.
Thus **whether an unarchived generated/rejected branch activated the block is
unknown**. No exhaustive activation coverage follows from this beam's negative
room result. Post-frame geometry is also not a substitute for an executed
collision hook: an ejection can alter X before a logged state is written.

## Exact collision and replacement order

Verified `external/smb1-disassembly/src/prg.asm`:

- Probe adders12298–12308 and `BlockBufferCollision`12321–12361 put the small
  player's head at `(X+8,Y+18)`, feet at `(X+3/Y+32,X+12/Y+32)`. Crucially,
  returned `$04` is **Mario's unmodified coordinate nibble**, not the probe's
  coordinate nibble.
- `HeadChk`11146–11178 processes the head before feet and sides. For this tile,
  a rising activation requires integer X2392–2407 and **Y126/127 or132–141**,
  negative vertical speed, non-water area and expired BlockBounceTimer. The
  initial shorthand Y130–141 was incorrect and is not used in the checker.
- `PlayerHeadCollision`6151–6228 writes `$23` immediately into the original tile
  and sets BlockBounceTimer16. The hidden coin match chooses eventual `$c4`.
  `BumpBlock`6244 onward zeros Mario's vertical speed, not his vertical fraction.
  `$23` is solid to the player's collision code; it is not a temporary hole.
- `DoFootCheck`11180–11234 runs after that write. In the narrow Y126/127 case,
  the same block can now be a foot contact with invalid nibble14/15, producing
  an impedance/ejection. This does **not** make Mario grounded. The lower
  activation heights have feet in row160. Foot grounding needs nibble0–4.
- `ImpedePlayerMove`11547–11585 changes X/speed/timer and collision bits, not Y.
  On the next ordinary jump update, nonnegative vertical speed selects falling
  force (`JumpSwimSub`4755–4775).
- `$23` lifetime is **not simply16 frames**. `BouncingBlockHandler`6429 onward
  sets a replacement flag when its block motion finishes. `BlockObjMT_Updater`
  6449–6474 writes saved `$c4` when the VRAM buffer permits. Both intermediate
  and final tiles provide solid collision, unlike `$5f`, which the feet and
  sides explicitly skip (`ChkInvisibleMTiles`11461 onward).

The terrain witness is E044 `jump-16090-h6`, frame16150. Columns2384/2400/2416
have floor at208, with only the hidden block at2400/144. Raised-pipe columns
2432/2448 have top96, body112/128, solid144, **empty160/176/192**, and floor208.
Exact decoded rows and full-input hashes are in `facts.json`.

## Generous bound for activation → floor → revealed block → pipe

This is a **conditional ordinary-terrain bound for that specific sequence**,
not a bound on every possible post-head contact, enemy bounce or earlier route.

Use the observed common capped-motion envelope from frame16070 X2188.5625.
Without an additional forward position writer, capped speed40/16 first reaches
the head's minimum X2392 on16152 (16151 reaches only2391.0625). This agrees with
the saved E038 per-layer path envelope. Do not extend this premise to an
unmeasured earlier X gain.

After an activation, Mario is at Y≤141 with vertical speed0. In the stated
terrain-only sequence, he must next land on the floor atY176 before a fresh
jump can reach the revealed block's top atY112. The126/127 invalid-foot
ejection can change horizontal motion but cannot supply this ground state.

Grant all of the following independently, even when mutually unattainable:

1. **At least9 updates to the floor.** A head bump starts raw vertical speed0.
   Ordinary land falling force is at most144/256, adding at most one raw unit
   each update. `MovePlayerVertically`6540 sets limit4; the source's fractional
   clamp can transiently retain raw5, which is generously allowed here, plus
   a positional carry every frame. The first8 downward displacements are then
   bounded by1+2+3+4+5+6+6+6=33, less than the minimum35 pixels fromY141 to176.
2. **At least13 updates from floor to a landing atY112.** Grant immediate
   running jump, any X, and the best foot rounding fromY116 to112. At most5
   pixels can be gained upward per update. On the final grounding update,
   vertical speed must be nonnegative after physics; because acceleration is
   less than one raw unit per frame, that final movement can rise at most1.
   Twelve updates therefore rise at most11×5+1=56, below the required60.
3. **At least10 more updates to enter the pipe from that support.** Grant
   immediate fresh jump and perfect pipe alignment/Down, including rounding
   fromY68 to64. Nine updates rise at most8×5+1=41, below the required44.

The two jump bounds use the most negative ordinary land launch speed−5
(`PlayerYSpdData`4864) and allow instantaneous favorable acceleration, fraction,
horizontal alignment and grounding. They do not charge a separate input-release
frame. An ordinary direct floor jump cannot replace both jumps: its maximum
running arc fromY176 reaches onlyY93, as derived in E044's earlier-floor audit,
short of the pipe-top landing band64–68.

Consequently this sequence needs at least32 updates after activation:
**16152+9+13+10=16184**, already later than the actual-entry deadline16183.
Real head recoil, ascent/descent, horizontal braking and movement between the
block and pipe can only add costs within these premises. A higher wall landing
instead of the revealed block is not faster than the optimistically granted
Y112 intermediate support, but other external Y writers are excluded.

## Decision and remaining prerequisite

No new ordinary reveal-and-rejump pilot is justified by these retained parents.
The activated-block route was **not** shown to have been broadly tested; its
specific ordinary recovery is instead too late under the conditional bound.
A useful distinct proposal would need an earlier activation outside the stated
X envelope or a concrete enemy/other vertical contact after activation that
avoids the fall-and-two-jump sequence. Neither prerequisite is established by
these archives. There is no claim of a global optimum or a newly verified gain.

Run the offline check from the repository root:

`python3 experiments/E055-alternate-contact-routes/revealed-block-route/audit.py`
