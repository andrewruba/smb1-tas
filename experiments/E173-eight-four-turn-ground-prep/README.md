# E173 · Vary the last grounded inputs before the 8-4 turnaround hop

R000 latches the water pipe on 16549, reaches playable water on 16719,
and finishes at the displayed axe on 17868. The earlier local gate is
a real latch by 16548 with destination 2/0. Success requires earlier
water control followed by the calibrated, earlier displayed axe from
power-on in pinned FCEUX.

## Setup and hypothesis

E140 and E141 vary every modeled in-air horizontal input on four- and
five-update hops, but use only six named grounded preparations. The
closest four-update pose is 1.375 pixels short of the relaxed return and
the closest five-update pose is 15/16 pixel short. `X_Physics` uses the
old facing and running timer to choose force;
the grounded routine can then change facing for the next jump. A B
input aligned with movement may preserve the running timer, and a
different grounded direction order can carry a new force or cache into
the same landing frame. These changes affect the outbound camera
threshold and the first leftward running opportunity together.

Use the 128 measured outbound E139 prefixes through 16501. Each is an
exact original-start controller history in the fish room on the Y128
floor. The archive includes all 32 documented approach force phases and
four initial brake times. It supplies actual game observations rather
than edited starting states. Preserve controller 2 and original commands.

## Bounds and score

Independently choose every combination of Left, Right and B for one or
two updates after 16501, then launch A. Hold A for four or five updates
in separate comparisons. These choices define at most 9,216 grounded
prefixes for each hold. Skip a launch pose already present in that
hold's E140 or E141 search with at least as much camera progress. Use
E139's checked movement and landing-age model for the same turn terrain:
all four horizontal masks during the jump, and all eight Left, Right
and B masks on the floor until 16532. Preserve the corresponding input
history. Limit each launch and landing group to one million retained
states per update and 30 million modeled updates, reporting a group
that reaches a limit as incomplete. The known water-load threshold is
camera X3345. The relaxed final return needs X3404.9375 or less on
16548, even granting two more raw units of leftward speed on each
remaining update up to the normal running cap. The model ranks
potential poses. Actual grounding, camera and destination require
emulator playback.

Replay up to eight strongest distinct terminal poses per completed
group in the native input harness. Verify the leading new history of
each hold from power-on in pinned FCEUX. An actual loaded pose at the
relaxed gate earns a separately defined return-jump and Down test
through the water transition. Earlier camera progress or ground
alone yields no timing claim. Run from the repository root and retain
bulk output under ignored `local/experiments/E173/`.

```sh
python3 experiments/E173-eight-four-turn-ground-prep/turn.py --check
python3 experiments/E173-eight-four-turn-ground-prep/turn.py 4 screen
python3 experiments/E173-eight-four-turn-ground-prep/turn.py 5 screen
python3 experiments/E173-eight-four-turn-ground-prep/turn.py 4 replay
python3 experiments/E173-eight-four-turn-ground-prep/turn.py 5 replay
```

## Verified outcome

The four-update and five-update comparisons each retain 2,242 new launch
poses. All eight groups complete, covering 15,071,516 modeled updates.
The 16 selected native controller histories match the predicted ground
update, X, raw speed, facing and force. Each loads the actual water
destination. The two leading original-start FCEUX replays match all 64
overlapping observations of the full 2 KiB of game RAM.

The [leading four-update hop](candidates/four-update-frontier.fm2) uses
Left+Right on 16502 and neutral on 16503. It jumps on 16504, loads water
on 16515, and lands on 16531 at X3444.875/Y128 with raw speed −24.
Left+B on 16532 reaches X3443.25 and raw speed −26. The relaxed return
reaches X3405.875 on 16548, 7/16 pixel farther west than E140's best
four-update projection. This ties E141's best five-update projection
and remains 15/16 pixel east of the pipe mouth. The new [five-update
hop](candidates/five-update-frontier.fm2) lands on 16532 at X3443.375
with raw speed −24 and projects X3406.875 at the gate.

No terminal pose qualifies for the return test. The comparison measures
the changed floor preparation and hop through 16532. It establishes no
new pipe latch, playable water arrival, or displayed finish. A different
outbound starting state or contact remains outside the comparison.

```sh
for spec in 4:four 5:five; do
  QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
    python3 experiments/E105-eight-four-nearer-fish/verify.py \
    --movie "experiments/E173-eight-four-turn-ground-prep/candidates/${spec#*:}-update-frontier.fm2" \
    --out "local/experiments/E173/hold-${spec%:*}/fceux-leading-001" --start 16501 --end 16532
done
python3 experiments/E173-eight-four-turn-ground-prep/catalog.py
```

[Compact evidence](evidence.json) records the model, batch and replay hashes.
