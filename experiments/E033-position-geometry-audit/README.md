# E033 — Remaining position writers and 4-2 geometry

## Scope and result

This is a completed read-only audit with **zero new input trials and zero new
emulator replays**. It checks the pinned game source and already recorded E025
and E031 evidence for an affordable controller-only position or camera mechanism.
It does not reserve a speculative input grid or claim an optimal route.

R000 remains the baseline, with displayed finish 17868. A useful pre-final result
must advance the correct next playable section; a final 8-4 result must improve
the calibrated finish. E017's retained 4-2 route reaches the warp area at 7238,
enters its final pipe at 7714 and reaches 8-1 at 7933. Under its observed loading
path and phase, the conditional earlier gate is pipe entry by 7710 / 8-1 at 7912.
This audit found no distinct setup that justifies a new family against that gate.

Required workflow, timing, source, toolchain, acceleration and E006 references
were reread. Root owns git, generated progress and FCEUX. No gameplay state,
shared tool, earlier experiment or record was changed.

## Source facts

All source anchors refer to `external/smb1-disassembly/src/prg.asm`, pinned by
the byte-identical local build. Comments are interpreted against instructions.

| Update | Source lines | Audited limitation |
| --- | --- | --- |
| Horizontal displacement / screen clamp | 6487–6537; 4165–4243 | Ordinary displacement is already covered by E017/E018. The jumpspring early return is confirmed in E031. No other early return supplies a new movement value here. |
| Vine placement | 4810–4850; 11427–11457 | E019–E024 cover the retained placement/correction mechanisms. No nearby vine supplies a new 8-4 or warp-zone setup. |
| Moving-platform carry | 10020–10185; 11035–11082 | E027 covers ordinary carry. The audited 4-2 roof/pipe has no moving support to provide an extra displacement. |
| Whirlpool / castle loopback | 5367–5457; 6759–6792 | E028 found no whirlpool records on R000's final water route. Loopback moves player and camera backward together. Neither yields a newly demonstrated forward setup. |
| Vertical pipe scroll | 4495–4508; 4165–4243; 13893–13896 | Saved scroll is reused, but platform scroll clears after each call and rendering refreshes saved relative X. No new retained platform force or stale-position bypass follows from this path. |
| Side and foot impediment | 11180–11220; 11547–11589 | Existing clips exploit one-pixel ejection and delayed camera movement. The audited roof wall has solid tiles without a nearby coin, climb tile or pipe-entry tile to supply a distinct early-exit branch. |
| Fall state | 4858–4875; 4932–4973; 11221–11229 | Jump initialization chooses bounded gravity tables. Landing clears vertical speed and force but retains vertical position fraction. The existing roof trace already uses maximum listed ordinary downward force144 and fraction248/256. |

This list is an audit of explicit player/camera writers and their relevant call
paths, not a proof that indirect object interactions or every reachable route
have been exhausted.

## Existing geometry and evidence

E025's [roof map](../E025-next-route-tests/roof/README.md) independently matched
140 full-RAM native/FCEUX frames and actual collision samples. It establishes:

- Solid roof X768–959 / Y64–79, joined to a solid left wall down through Y207.
- The open drop shaft X960–991 and a right wall beginning at X992.
- Pipe mouths X800–831, 864–895 and 928–959 at Y160. The left pipe is required.

The E017 retimed parent lands on the roof at 7562. Existing full RAM shows
vertical position fraction `$0416=248`, downward force `$070A=144`, vertical
force `$0433=0`, grounded state0 and Y32. Those values persist while grounded.
Changing the retained fractional position alone has less than one pixel of
vertical range; it does not establish recovery of the measured four-frame
pipe-entry deficit. Changing an earlier jump can also change contact or geometry,
which would need separate evidence rather than this fraction-only argument.

E025's `lastground-lr7628-g2` falls at 7629 and lands on the right pipe at
7657 / X956.1875, with speed−23 and facing3. Its earlier fall is real, but the
optimistic ordinary continuation bound is:

`956.1875 - 2.5 * (7710 - 7657) = 823.6875`

The required alignment is at most X812.9375, leaving **10.75 pixels** even with
instantaneous capped leftward movement. This rejects ordinary continuation from
that particular landing; it does not reject a different prelanding trajectory.
The preceding grounded LR capped speed at24, and the first falling frame has
speed23. Facing3 alone does not preserve a running-air cap in this state.

The original R000 trace has five occupied ordinary enemy slots near frame7140,
but only four at the wrong-warp pipe entry7172; slot5 is empty at both samples.
This is not a destination lock: row-$0E commands explicitly bypass the sixth-slot
restriction (6865–6877). Retaining one ordinary enemy would still leave slot5
available. No affordable simultaneous six-slot setup was established, so this
audit does not turn the observation into an allocation search.

## Reproduction and reopening conditions

`audit.py` reads existing files only and checks/rebuilds compact pinned evidence:

```sh
python3 experiments/E033-position-geometry-audit/audit.py
```

The [evidence manifest](evidence.json) pins the parent, source, prior traces and
selected states. Those trace files remain ignored local evidence; no new movie,
savestate, terminal comparison or FCEUX verification is implied. `--write`
rebuilds the manifest from the same archived observations and never emulates.

Reopen this arm for a specific controller-reachable displacement outside these
paths; a different roof/under-roof contact with a passing complete route bound;
or an affordable actual loading interaction that preserves the correct warp
through its full entry animation. Such evidence earns a separately defined and
committed finite family. More phase or input breadth without a changed measured
constraint is not justified by this audit.
