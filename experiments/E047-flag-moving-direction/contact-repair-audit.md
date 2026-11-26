# Earlier final jump: source-only repair check

This audit introduces **zero new input histories and zero emulator runs**. It
checks one proposed repair of E047's measured early-ground failure. The numbers
below are source predictions unless explicitly labeled measured; they are not
a claim that every alternative flag setup fails.

## Measured prerequisite

R000 lands on the final stair at frame 1231, X3030.9375/Y48, raw and cached
horizontal speed 40, facing 2/moving 1, force 136. Frame 1232 is grounded RB;
it changes facing to 1. The fresh jump at 1233 holds A for **one frame**. There
is no shorter positive hold on that same launch.

E047 measured that adding Right at 1078 retains a 5/16px lead through this
approach. With the original launch, frame 1281 changes from
X3155.9375/Y161 airborne to X3156.25/Y160 grounded. The right foot at X+12
enters the flag base at world X3168. Its vertical nibble is 1, so the source
lands Mario instead of beginning the intended deeper foot corrections.

The existing map records shaft $25 at Y176 and base $61 at Y192 in column 198
(world X3168), parsed on frame 1190. The original low-clip contact starts one
frame later: frame 1282 pre-correction X3158.4375/Y165, then a -1px correction
to X3157.4375.

## Exact unexecuted earlier-launch construction

Grant the same 5/16px approach lead, retain Right at 1078 and 1234–1237,
add A to the existing RB at 1232, and remove A at 1233. This gives a legal
fresh one-frame jump from the observed ground at 1231. Retaining A at 1233
would instead make a two-frame hold and does not give the required descent:
its predicted Y values are 158 at 1281 and 162 at 1282, allowing the Y160
base landing again.

With the one-frame hold, the shifted free-flight Y sequence is 165,169,173,177
on frames 1281–1284; floor contact would align the final value to 176. This
fixes the vertical nibble but starts the horizontal reset earlier and farther
left: frame 1281 reaches X3156.25 before the -1 correction, leaving X3155.25.

The earlier fresh jump skips the grounded facing update at 1232, retaining
facing 2. The changed approach has force 80 at 1231; RBA at 1232 adds 456
modulo 256, producing 24. The four later capped Right updates produce force
56. Under the direct one-frame shift of the original clip tail—LR at 1282,
neutral at 1283, Right at 1284, fresh LRA at 1285, then neutral—the calculation
is:

| Frame | Y after background processing | X after background processing | Raw speed | Force | Explanation |
| ---: | ---: | ---: | ---: | ---: | --- |
| 1281 | 165 | 3155.25 | 0 | 56 | First foot correction subtracts 1px |
| 1282 | 169 | 3156.125 | 0 | 112 | Left friction 456 gives -2; foot correction adds 1px |
| 1283 | 173 | 3157.125 | 0 | 112 | Neutral retains moving 2; another +1px correction |
| 1284 | 176 | 3156.1875 | 0 | 64 | Right friction 208 gives +1 raw, then landing/right-side -1px |
| 1285 | 172 | 3156.0625 | -2 | 160 | Fresh low-speed jump; Left friction 416 |
| 1286 | 168 | 3155.9375 | -2 | 160 | Negative speed avoids the base's -1px correction |
| 1287 | 164 | 3155.8125 | -2 | 160 | Too far left for the thin shaft contact |

The shaft checks the player's horizontal nibble for 6 through 9; at this
left approach that requires integer X3158–3161. The proposed 1287 grab fails
that alignment. Even granting the best fractional force to this shifted
negative-flip/neutral/Right tail, the first flip can advance at most 15/16px,
the neutral frame 1px, and the facing-2 landing update at most 1/16px before
its -1px correction: X at ground 1284 is at most 3156.25. Granting a free
facing-1 friction multiplier raises that loose ceiling only to 3156.3125.
Neither bound establishes a universal limit on different masks or launch
geometry; it explains why the obvious shifted tail does not preserve the
new approach gain.

E028's final-flag grids concern 8-3, not this 1-1 coupling. The earlier 1-1
A1232 check was source-only. These calculations therefore close an unexecuted
specific repair, rather than report a repeated experimental negative.

## Source and evidence identities

Source anchors in `external/smb1-disassembly/src/prg.asm`: `JumpSwimSub` around
4755 (release selects falling force); `ProcJumping` around 4922 (fresh grounded
jump); `X_Physics` around 4990 (force selection before movement dispatch);
`ChkFootMTile`/`LandPlyr` at 11202–11234; `HandleClimbing` at 11370–11380;
`ImpedePlayerMove` at 11547–11588. All paths below are repository-relative.

| Input | SHA256 |
| --- | --- |
| `external/smb1-disassembly/src/prg.asm` | `01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137` |
| `local/experiments/E017/physics-baseline-001/trace.csv` | `551204508b9b531f15a69e2222653daab85caa1a2b6a32d34d6af648e37aced1` |
| `local/experiments/E025/fresh-r000-001/columns.csv` | `4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477` |
| `experiments/E047-flag-moving-direction/evidence/results.json` | `d84554600bb260b4de308a49af75ec1a7087df0b7ad70d0a9b5e9e18eff1fdce` |
