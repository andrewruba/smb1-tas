# E033: first and second 8-4 entrance prerequisites

This separate post-search audit uses verified source and retained R000 evidence.
It adds **zero controller histories, zero emulator replays and no search/model
cases**. E033's existing files remain unchanged. The question is whether an
earlier usable pipe can reach the same required room sooner, especially instead
of the raised-pipe entry at16184.

## Destination selection is a camera prerequisite

`ParseRow0e` reads a three-byte enemy-stream command, verifies its world field,
then writes `AreaPointer` and `EntrancePage` (`prg.asm:6997–7013`). The preceding
enemy-loader boundary check computes an extended right boundary of
`floor((cameraX + 303) / 16) * 16`: screen-right is camera+255, then48 is added
and the low nibble is cleared (`6879–6944`, `4254–4262`). A command at or behind
that boundary can be processed; processing may be delayed by the actual parser
and object state. This is a necessary spatial threshold, not a general promise
of loading on a particular frame.

The relevant `E_CastleArea6` commands are in
`external/smb1-disassembly/src/levels/enemies.asm:43–50`. Page-control commands
and the intervening page-increment flags place them as follows:

| Required destination | Command bytes | Command world X | Necessary camera X | First R000 load |
| --- | --- | ---: | ---: | ---: |
| pointer229 / entrance7 | `3e e5 e7` | 1328 | 1025 | 15682 |
| pointer101 / entrance12 | `fe 65 ec` | 2544 | 2241 | 16136 |

Both observed loads occur exactly at those camera thresholds. Immediately
before them, R000 has camera1023 at15681 and camera2239 at16135. At the respective
load frames it has X1137.5625/Y114 and X2353.5625/Y166. The earlier lower pipes
instead see pointer101/entrance1, installed at15509 and15967 respectively.

The other ordinary pointer writers are area initialization (`LoadAreaPointer`,
`prg.asm:3952–3954`) and the warp-zone branch of `HandlePipeEntry`
(`11515–11538`). No new controller-reachable warp-zone selector was identified
in these castle-room states. Object-slot occupancy does not let a command cross
the right-boundary prerequisite early: row-$0E explicitly bypasses the ordinary
sixth-slot restriction (`6862–6877`). Occupancy or parser scheduling can delay
processing; this audit does not claim every such delay is exhausted.

## Actual pipe geometry

E025's retained `columns.csv` logs the following left-column pipe tops. Their
paired right columns contain the corresponding11 or13 tile. The vertical-pipe
renderer uses10/11 for entrances and12/13 for decorative pipes
(`prg.asm:3411–3429`); Down entry requires both feet to sample10/11
(`11497–11513`).

| Visit | Pipe world X | Top Y | Top tile pair | Left-column loaded frame |
| ---: | ---: | ---: | --- | ---: |
| 14 | 304–335 | 176 | 12/13, decorative | 15214 |
| 14 | 816–847 | 176 | 10/11, usable | 15455 |
| 14 | 1296–1327 | 128 | 10/11, usable | 15647 |
| 15 | 1840–1871 | 176 | 12/13, decorative | 15805 |
| 15 | 1952–1983 | 160 | 12/13, decorative | 15809 |
| 15 | 2112–2143 | 176 | 10/11, usable | 15814 |
| 15 | 2272–2303 | 160 | 12/13, decorative | 16008 |
| 15 | 2432–2463 | 96 | 10/11, usable | 16072 |

In particular, the tempting nearby lower pipe atX2272 cannot replace the
raised pipe: its top is decorative. The previous actual entrance isX2112.
Small-Mario foot probes X+3/X+12 require integer X2116–2124 for that mouth;
its supported player height isY144. The raised mouth requires X2436–2444/Y64.

Once the required101/12 destination loads, cameraX is at least2241. The previous
usable mouth's entire entry interval is then left of the camera. Ordinary
left-screen clamping places Mario at the left edge rather than allowing a
return to that interval (`prg.asm:4216–4249`). The first transition has the same
obstruction: its earlier usable mouth requires X820–828, behind the required
camera1025. Thus normal turning back after destination loading does not provide
either earlier entrance from these room states.

## Entering before loading does not bypass the prerequisite

The destination is not frozen at the initial Down input. Vertical pipe entry
continues to call `ScrollHandler`, and enemy processing can still update the
pointer before the area changes (`prg.asm:4495–4527`, `4080–4100`). This possible
interaction must therefore be checked, rather than rejecting an earlier pipe
only because its pointer initially differs.

However, ordinary vertical entry leaves Mario's X stationary while reusing
saved horizontal scroll. `ScrollHandler` stops scrolling when the saved
relative player X is below80 (`4165–4190`), and `RenderPlayerSub` refreshes that
relative X each rendered frame (`13893–13896`). Platform scroll is cleared after
each call (`4241–4244`); no carrying platform or alternative scroll writer is
supplied by this proposal. As in the existing E033 audit, a stale relative-X
value is not retained for the whole48-frame animation.

Consequently, entering the lowerX2112 pipe before its required destination loads
cannot scroll the camera past that stationary pipe to2241. The analogousX816
entry cannot scroll to1025. The observation is consistent with this source
constraint: R000's first entry has X276.0625/camera164 at15747 and the sameX with
camera197 at15795; its raised entry has X2436.25/camera2315 at16184 and the sameX
with camera2357 at16232. Both ending samples have integer separation79,
consistent with the scroll cutoff. These rows demonstrate the ordinary route, not
every conceivable abnormal rendering or displacement state.

## First-room loopback coordinates

The first required pipe's physical source coordinates1296–1327 should not be
confused with an earlier decorative pipe. R000's known castle loopback at15741
subtracts1024 from player and camera together (`ExecGameLoopback`,
`prg.asm:6762–6789`). It changes X1282.5625/camera1170 at15740 to
X261.0625/camera149 at15741, after that frame's ordinary2.5-pixel update.
The required pointer229/7 survives. The usable1296 pipe is then addressed at272;
R000 enters at15747, X276.0625/Y96. This known coordinate remapping does not
make the earlier816 pipe available with the required destination. A different
loop/object sequence remains outside this ordinary-entrance conclusion.

## Evidence and scope

The source and retained original-start trace files read here have these SHA256
hashes. Paths are repository-relative; `local/` artifacts remain local-only.

| Path | SHA256 |
| --- | --- |
| `local/experiments/E025/fresh-r000-001/trace.csv` | `558082d7de5a2e64159893bd3df96615c9a5f66593e85c964a45489f894a919c` |
| `local/experiments/E025/fresh-r000-001/columns.csv` | `4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477` |
| `external/smb1-disassembly/src/prg.asm` | `01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137` |
| `external/smb1-disassembly/src/levels/enemies.asm` | `6757f4541c62467555302e26135faad42ef2ecc4ae6a267b29ad20c52615efe2` |
| `external/smb1-disassembly/src/levels/objects.asm` | `b9fbea0d03404a66977e3f4f400db56e48ece23f104da5e5d383683573b3198b` |

Related coverage was read first: E033's position-writer/scroll audit, E028's
unchanged-water reconnaissance and E039's joint destination-loading/return
search. E039's required2/0 command atX3648 similarly needs camera3345; its
earlier generated load16507 did not produce an earlier water arrival. That is
prior third-room evidence, not a newly tested family here.

The scoped result is that ordinary earlier-pipe entry, turning back after
selection, or saved-scroll entry animation does not bypass the two inspected
destination prerequisites from the current route states. No broader route
optimality, complete parser-state coverage or faster finish is claimed. A new
actual position/scroll writer, different entrance state or distinct object
sequence would require its own source-backed prerequisite and finite definition.
