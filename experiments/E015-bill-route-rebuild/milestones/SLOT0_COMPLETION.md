# Verified slot-0 route through the Bullet Bill flagpole glitch

The canonical movie is `../double-stomp/candidates/slot0-completed.fm2`.
Its final paratroopa occupies slot0; the lower cannon allocates into slot1 at
12274 and starts rightward flight at12275,50 frames later than R000. Rebuilding
paratroopa contact, the tiny landing, four walljumps, the ground restart and the
final approach produces an actual Bill-assisted ending, not just a useful slot.

Independent pinned FCEUX confirms Bill defeat at12521, pole engine5 at12525,
and the skipped castle walk: Mario remains near X3442 until the transition.
Correct8-3 readiness is **13332**,210 frames later than R00013122. No death state is observed in the changed segment; there is no level-time
improvement. This movie has not been validated through the
remaining game; its next-level input suffix was shifted during the local repair.

The apparent extra ending cost is **six fireworks**. R000 touches the pole with
time338 and sets fireworks255 (none) at12476. This route touches with336 and
sets fireworks6 at12526. The gameplay timer would next decrement to335 at12539;
that is14 frames after this route's pole trigger, and requires staying in active
gameplay until that tick. Because flag handling precedes the gameplay timer
update, a335 pole may require12540; that boundary needs actual input replay.
The335 value recorded at12527 is already the ending score countdown, not this
hypothetical gameplay tick. Merely removing the fireworks
in a hypothetical state is not a legal-input solution or a measured time save.
The completed input-only refinements are cataloged in the double-stomp arm.

`slot0-completion-validation.json` records the original-start commands, pinned
toolchain and hashes for ordinary all-slot replay plus independent timer-watch
replays of both R000 and the candidate. The historical provisional movie name
in raw commands was corrected after the glitch was confirmed; canonical bytes
and hash are unchanged. `slot0-completion-checkpoints.csv` preserves decisive
states and fireworks decrements. `timer_watch.py/.lua` are read-only,
experiment-local derivatives of the E013 inspector; shared harness unchanged.

Reproduce from the repository root with a fresh output path:

```sh
python3 experiments/E015-bill-route-rebuild/milestones/timer_watch.py --movie experiments/E015-bill-route-rebuild/double-stomp/candidates/slot0-completed.fm2 --out local/experiments/E015/slot0-timer-repro --start 12400 --end 13400
```

Use the original R000 movie for the baseline control.

## Independent ascending-stomp check

The alternative `../double-stomp/candidates/slot0-ascending-ordinary.fm2` also
replays from the original start in FCEUX. Mario rises fromY172 at12524 toY168
at12525 as the Bill becomes defeated. The clock is335 by the ordinary pole
entry (engine4) at12543. Flag lowering continues until engine5 at12604; Mario
then walks toward the castle. Correct8-3 readiness is13353,231 frames later
than R000 and21 later than the completed Bill-glitch route. No death occurs.
This is a real ascending Bill stomp and fireworks avoidance, but it loses the
castle-walk skip. `ascending-validation.json` and `ascending-checkpoints.csv`
record the independent evidence. All inputs through12421 match the verified
completed slot-0 movie, preserving the same earlier slot/cannon setup.
