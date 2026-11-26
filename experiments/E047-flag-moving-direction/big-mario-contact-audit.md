# Big Mario's upper probe does not produce the proposed early flag grab

This is a **source-only negative prerequisite check**. No mushroom collection,
changed movie, emulator run, or gameplay history was added. The proposed early
grab was rejected before trials; it is not an experimental result or a general
bound on powered routes.

The proposed local setup granted big Mario the existing approach state, added
Down to the one-frame A press at 1233, then released Down. Because that jump
starts grounded, `PlayerMovementSubs` would set `CrouchingFlag` to 4 before
jumping. Airborne updates retain the flag, preserving the small collision probes
through the low base landing. A fresh jump without Down at 1286 would clear
crouching while grounded before the jump, restoring big Mario's probes.

Those crouching and input-order facts are correct. The subsequent attachment
inference was not. At predicted Y172, big Mario's upper-right probe uses Y+8
and sees the shaft at Y180, while the lower-right probe uses Y+24 and sees the
solid base at Y196. `SideCheckLoop` explicitly skips climbable metatiles found
by the **upper** probe:

- `prg.asm` lines 11250–11257 read the upper tile and call
  `CheckForClimbMTiles`. Shaft $25 compares at or above the climbable threshold
  $24, setting carry; `BCC CheckSideMTiles` is therefore **not taken**.
- Execution falls into `BHalf`, which reads the lower tile at lines 11258–11267.
  Its nonempty base $61 is passed to `CheckSideMTiles`.
- Only that selected tile reaches the climbable test and `HandleClimbing`
  dispatch at lines 11273–11278. Here it is the base, so the ordinary blocking
  path is used instead.

Thus restoring big Mario's upper probe does not make the proposed Y172 shaft
attachment possible. Clearing the inherited Left/Right bits on the jump does
not repair this dispatch: it can change the base correction, but the upper
shaft still is not selected for attachment. The earlier hypothetical claims of
a grab at 1286 and star-task start at 1287 or 1288 are explicitly withdrawn.
The existing loaded star flag cannot help when this prerequisite fails.

Relevant source: `PlayerMovementSubs`/`OnGroundStateSub` at lines 4694–4743;
collision-probe tables around 12296–12308; and the side-probe dispatch above.
The verified source is `external/smb1-disassembly/src/prg.asm`, SHA256
`01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137`.
The measured shaft/base geometry comes from
`local/experiments/E025/fresh-r000-001/columns.csv`, SHA256
`4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477`,
visit 4, world column 198 (X3168): shaft $25 at Y176, base $61 at Y192.
