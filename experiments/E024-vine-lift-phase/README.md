# E024 — Wait for the lift before repeating the vine camera step

## Question and starting evidence

What stops a third positive camera correction, and can waiting on the vine for
the lift's next pass make the return repeatable? R000 remains the baseline record
at17868 displayed frames. The immediate parent is E023's
`candidates/second-step-lift.fm2`, SHA256
`7fedceafb037e480d9cf5eca9852718223fcfadc7f130e7f135064c108cc298f`.
E023's third-step search began after the second correction at7738; it did not
retime that correction. Its unsuccessful bounded beam is not a repetition lockout.

Branch after7736 consumed frames: Mario X1017.0625/Y38, climbing, facing1,
speed0, climb-side timer0, saved horizontal scroll1, camera978. The descending
lift is slot3, ID39, X940/Y65, fractional remainder192. A neutral wait is expected
to preserve the attachment and saved scroll while the lift cycles. This must be
confirmed by emulator observations, not assumed from source alone.

Verified disassembly facts (`external/smb1-disassembly/src/prg.asm`): neutral
`ClimbingSub` clears the side timer and does not refresh saved horizontal scroll;
neutral climb physics stops vertical movement. `ScrollHandler` ignores the
ordinary relative position39 here. `MoveLiftPlatforms` adds240/256 pixels per
active frame and wraps the Y byte: a screen pass takes273/274 frames, while the
exact Y/fraction period is4096 active frames. A real fresh jump requires grounded
state. `PutPlayerOnVine` computes absolute placement from the screen's right page,
not from the previous large position. Source placement/scroll order still causes
the next-frame camera-left correction.

Potential later geometric constraint: this lift ends at world988, while small
Mario's left box edge is integerX+3. Camera-left clamping may eventually prevent
overlap beyond camera985. This is a hypothesis about direct lift recovery,
not a claim that all routes or camera tricks are impossible.

## Initial waiting family, committed before execution

Use the original ROM SHA256
`f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de`.
Branch7736, common end8408 (672 further frames). One inherited noop plus549
modified entries: wait neutrally for each integer0..548 frames inclusive, hold
Left+Right for one frame, then neutral through the common horizon. Exactly550
explicit entries and two automatic direct/restored controls. Opposite directions
are intentional; controller2 and original movie/reset prefix remain intact.

Observe attachment, height, facing, camera and saved scroll throughout each wait;
actual large placement and next-frame camera delta; lift identity, phase and
bounding box; first true grounded lift landing after correction; survival and
area/engine changes. Ordinary camera movement is measured separately. A useful
landing is not by itself a third camera step or level/run timing gain.

Reuse E023's unchanged experiment-local native observer: it supplies lift identity,
phase, collision boxes and jump/input fields absent from the shared bounded
harness. It changes controller inputs only and restores complete emulator states.
Selected mechanisms will be replayed from original start in pinned FCEUX2.8.0,
NTSC/original PPU, with read-only instruction hooks. No ROM or gameplay memory
writes. Native and FCEUX hashes and exact candidate prefixes must match.

```sh
python3 experiments/E024-vine-lift-phase/generate.py wait --out local/experiments/E024/wait.json
python3 experiments/E023-vine-camera-recovery/native/run.py --config local/experiments/E024/wait.json --movie experiments/E023-vine-camera-recovery/candidates/second-step-lift.fm2 --out local/experiments/E024/wait-001
```

Adaptive return families require a committed exact parent hash, branch, input
choices and horizon before execution. Initially reserve up to4096 explicit
return entries and up to8 recurrence rounds, with each round's deterministic
selection/action policy defined before trials. A heuristic search, if needed,
requires its own declared bounds and is counted separately. Retain selected
movies and compact evidence here; full traces and other bulk artifacts stay in
ignored `local/experiments/E024/`. No record promotion without full original-start
timing verification against R000 and the calibrated displayed finish event.
