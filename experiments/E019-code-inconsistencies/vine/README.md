# E019 vine arm

Source facts: 4-2's `$03,$85` object is at page4 column0, world X1024 Y80.
Its collision-buffer base is `$0500`; therefore PutPlayerOnVine's low-byte-zero
page rewrite is geometrically applicable. Underground 1-2 has no vine object.
The baseline passes X1024 at FCEUX after-frame7039; this alone does not prove
vine activation. Source contact requires player X nibble6..9, a side `$26`
metatile, and no left-edge facing override. Ground LR can install facing3;
airborne land movement retains it. A climbing LR side-switch can install0.

First read-only family `observe`: original movie, branch6980, end7140, one explicit
no-op, automatic direct baseline and restored baseline. The custom experiment
worker adds per-frame vine/buffer/facing state absent from the shared harness;
shared tools remain unchanged. Only controller input and RAM reads are used.
All later families must be defined and committed before execution. Arm cap2048
explicit entries, including no-ops; automatic control runs recorded separately.

Run generator to a fresh local path, then `run.py --config PATH --out FRESH`.
Movie, ROM, runner, worker, driver and config hashes plus git provenance are saved.
Outputs and full trial traces stay under ignored local/experiments/E019/vine*.
No emulator-confirmed new effect or time gain has yet been established.

## Approach family, defined before execution

Observation: native baseline/noop activate the vine at7039 with count2; height26
at7090, then despawn before7100 while scrolling away. No climb tile/attachment.
`approach` keeps the original spawn prefix through7039, then replaces7040..7190.
Hold Left from7040 for20,28,36,44,52 frames, neutral afterward. Override a single
jump starting7072..7144 step4, duration8 or24, with Left+A or Right+A. This is
380 combinations plus explicit no-op; direct/restored baseline are automatic.
Objective is a controllable high foothold/attachment setup while preserving vine,
not a time gain. All masks and horizons are explicit; no adaptive emulator policy.
A later family may extend a selected grounded foothold into a second jump.

## Step family, defined before execution

Approach381 entries: no attachment;84 variants reveal the lowest hidden block
(X1056,Y144). Select `approach-b44-j7100-h24-L.fm2` from approach-001 (SHA256
`191fa5a812e498df181178156100a62e8497c32c2a49fbc3632d5f49b52f3a79`), which is stopped at X1069,Y176 at7190, facing2,
with the vine alive. `step` branches7190 and overrides7191..7300 to neutral
except A at7200 for24/40 frames and Left beginning7200+delay for4/8/12/16 frames;
delay=0..36 step3. 104 combinations plus noop. Objective: land on the revealed
Y144 block (playerY112) while retaining the vine. Added two read-only buffer watches.

## Attachment family, defined before execution

The 105-entry step family produced no attachment, but several grounded footholds
at playerY112. Select `step-d18-l16-h40.fm2` from step-001: X1058, Y112,
facing2, vine count2 at7300. Branch7300/end7460; neutral7301..7308,
set Left or Left+Right at7309, jump7310 with A held8/24/40 frames, and hold
Left for8..40 frames in steps of4 beginning7310. Neutral afterward.
54 combinations plus noop; original-start parent prefix and command/controller2
bytes are preserved. The same custom read-only vine worker supplies attachment,
page and buffer observations. Objective: reach a climb tile from the foothold,
comparing ordinary facing2 against grounded LR-facing3. No gain is assumed.

## Ceiling-corner family, defined before execution

The 55 attachment entries produce no climbing. Both facing2 and3 are reached,
but jumping immediately from X1058 hits the bricks above (headY80) before
approaching the vine. The side probe then remains below the climb tiles.
`corner` uses the same step parent, branch7300/end7460. Hold Left starting7301;
jump at7305..7324 inclusive with A held24/40 frames; hold Left until
jump+8/16/24/40, then neutral horizontal. The frame immediately before jumping
uses Left or LR. There are320 combinations plus noop. Objective: leave the
foothold near its left edge with enough leftward speed to clear the ceiling
corner, while retaining facing2 or3 through airborne contact. This is bounded
setup work; attachment and page displacement remain unconfirmed.

## Right roof approach, defined before execution

The321 corner entries also produce no attachment. Test the opposite ceiling
edge: from the same X1058/Y112 foothold, hold Right from7301, jump at7305..7320
inclusive, hold A24/40, reverse to Left at jump+8/16/24/32 for20 frames, then
neutral. Horizon7460 and branch7300 are unchanged. 128 combinations plus noop.
The head probe is X+8,Y+18; clearing the right roof edge1072 before rising
into it may allow landing on the roof at playerY48. This is a setup hypothesis.

## Roof-to-vine contact, defined before execution

Six of129 roof entries reach and retain the roof atY48. Select
`roof-j7309-d8-h40.fm2`, X1063/Y48 at7460. Branch7460/end7560. The ordinary
control holds Left throughout7461..7560. Variants insert one LR frame at
7470..7501, with either no jump or Left+A on the next8 frames, then Left.
64 combinations plus explicit left control and inherited noop =66 entries.
Objective: observe actual attachment with facing2/3 and the page-table lookup,
then the following screen clamp. A transient page rewrite is not sustained
world traversal. The small player's side probe Y+24 now samples row64,
which contains the grown vine metatile at column0.

## Side-switch boundary family, defined before execution

The66 touch entries reproduce actual climbing and facing3 page28/X255.
Pinned FCEUX original-start instruction snapshots verify `touch-p7499-j0`:
at7499 facing3, buffer$0500, camera-right page4 -> player page28/X255;
at7500 screen clamp selects the left edge, page3/X183. No sustained forward gain.
`switch` takes `touch-left.fm2` at7499 (attached normally, facing2, X1031,Y48).
Neutral7500 clears the climb-side timer; Left7501 should switch to facing1;
neutral7502 clears the timer again. Enumerate all64 R/L/D/U/B/A masks for
1/2/8/32 frames beginning7503, neutral afterward through7700. Start/Select stay
released.256 combinations plus noop, within the2048 vine cap. This tests
facing0 from climbing LR, Up+Down precedence and hold-duration limits. Watch
attachment, page rewrite, camera clamp and auto-climb/area transitions; no
memory writes and no speed claim.

## Height boundary, defined before execution

The257 switch entries reach facing0 in64 LR variants. On7503 they rewrite
to page11/X138, then clamp to the left edge7504. Source bytes explain X138:
the byte immediately before ClimbXPosAdder is$8a (TXA), while the page adder
at ClimbPLocAdder-1 is$07. The earlier facing3 high-contact candidate
`touch-p7478-j1` was independently replayed in FCEUX through7900: it climbs
automatically at X951 away from the vine, loads destination$2f, and becomes
control-ready at7885. The page leap still lasts only one frame.

`highswitch` uses the ordinary touch parent at7499 with the same neutral/Left/
neutral setup7500..7502. Hold Up7503 until pulse7515..7525 inclusive; on the
pulse use Up, Down, LR+Up or LR+Up+Down, then neutral through7900.44 combinations
plus noop. This tests whether the facing0 snap can retain auto-climb at the
Y<32 boundary and compares the ordinary directional controls. It does not
attempt full-run optimization. Total vine entries after this family:1360.
