# E617 · Test six early west-bank ceiling rebounds

E379 tests fresh jumps beginning on 6759. E390's favorable
first-shelf projection needs a west-bank inward correction
by 6789. Check whether moving the ceiling rebound earlier
gives Mario time to land on the west bank and turn.

Use the pinned E128 upper-shelf movie and archived FCEUX
control. Save the native state once after FM2 row 6755.
Test only Right+B+A starting on rows 6756, 6757 or 6758,
holding A for 7 or 8 updates. Keep the original movie outside
the hold. Stop every initial trial at 6777. A landing needs
live 4-2, Y112, grounded state, X below 461, a solid foot
sample on the bank, and a preceding airborne state. Check the
brick-bounce timer independently. If a landing qualifies,
check a single turn per qualifying input through 6789. Use
one grounded Right-only update after the landing to select
the walking cap if the running timer expired, then Left+B
through the deadline. Watch position, signed speed, camera,
collision mask and side timer. A rightward one-pixel correction
sets the timer to 16 and clears the left-side collision bit.
Preserve both ports and commands. This test ends at the local
gate. Keep raw observations under ignored `local/experiments/E617/`.

## Results

The six inputs use one shared savestate after 6755. The native
control matches all 23 archived pinned FCEUX RAM samples.
Five inputs land before or on the cutoff and each gets one
conditional turn. The harness independently verifies each
turn from the shared savestate. It uses 7,165 total emulated
updates, including the original prefix and replay checks.

| Jump input | Ceiling bump | West-bank landing | Farthest turn X | X / raw speed on 6789 |
| --- | ---: | ---: | ---: | --- |
| 6756, A7 | 6763 | 6775 | 456.25 | 455.375 / −5 |
| 6756, A8 | 6763 | 6776 | 459.8125 | 459.5 / −3 |
| 6757, A7 | 6764 | 6776 | 459.8125 | 459.5 / −3 |
| 6757, A8 | 6764 | 6777 | 462.6875 | 462.6875 / +7 |
| 6758, A7 | 6765 | 6777 | 462.6875 | 462.6875 / +7 |
| 6758, A8 | 6765 | Still airborne on 6777 | | |

The first three turns stay west of X461. The last two enter
the gap but are still moving east on 6789. The side timer
remains zero throughout each turn. None produces an inward
correction by the deadline. The search stops at the requested
local cutoff.

[Compact native evidence](evidence.json)

```sh
experiment=experiments/E617-four-two-six-west-bank-rebounds
python3 -B "$experiment/rebounds.py" --play | diff -u "$experiment/evidence.json" -
```
