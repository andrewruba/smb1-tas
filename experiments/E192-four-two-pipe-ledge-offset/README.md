# E192 · Build camera separation on the ledge between the 4-2 pipes

R000 finishes in 17,868 displayed frames. E122 enters the 47/0 source
pipe on 7161 and the World 8 pipe on 7711. A candidate needs actual
source entry by 7160, destination 47/0 maintained throughout descent,
and playable 8-1 and full displayed timing from power-on. On the
observed normal path, the camera must stay at or west of 1216. A
screening result is the position and camera before the source mouth.

## Hypothesis

E183 and E187 approach the camera problem at X800. E136 crosses the
first near pipe on 7069 and retains approximately 21 frames of lead
at the far brick strip, with 112 integer camera pixels. E086 seeks a
hold at the taller X1248 pipe. E148 seeks a hold after that taller
pipe. There is a separate ledge at X1216–1247 and Y144 between the
two pipe tops. The running near-pipe support can reach that ledge
early enough to test a camera hold there.

The small-player right foot samples the ledge at integer X1204 or
farther east. The right side samples it from X1203 when player Y is
120 or lower on screen. A short jump can clear the side while rising.
During descent, the foot check normally snaps to Y112 if its returned
low nibble is below five. A deeper contact at Y117–127 instead calls
`ImpedePlayerMove`. A leftward input can change the direction of
that one-pixel correction and refresh the side timer. Entering below
the ledge could still leave Mario too low to clear the tall pipe. A
successful offset needs measured height, X and pace after the pipe
as well as a suitable camera.

## Bounded controller comparison

Use the exact E136 near-pipe starts after frame 7069. The left-facing
start is X1180.5/Y128 at raw 40. The right-facing start is X1180.5625
with the same height and speed. Both have camera 1068. Reconstruct
their original-start inputs from E136's tracked near-pipe generator
and verify the saved archive hashes. Jump on 7070. Hold A for one
through five updates. Independently start a Left+B interval on
7070–7076 for six through fourteen updates, followed by zero or two
B-only updates. Use Right+B otherwise and preserve the specified A
sequence, original commands and controller 2. Each start has at most
630 changed histories plus one restoration comparison through 7100.

Observe actual first support at Y112, descending low foot contacts
at X1204–1224/Y117–127, camera and relevant motion. For up to four
distinct useful low contacts, test Left+B or Left+Right+B on the next
one or two updates, use B through relative update 5, 7 or 9, and use
Right+B after the chosen restart. Compare continuous recovery or one
fresh Right+B+A on 7098, 7101, 7104, 7107 or 7110, held for 12 or 24
updates. End the 132-input recovery groups on 7152. Check whether the
low contact can take a tall-pipe support or survive its crossing with
enough camera separation and forward position. The ordinary target
on 7152 is X1336.625 with at least 132 integer camera pixels and
destination 47/0. A promising different state at the source merits
its own early Down and destination test before timing claims.

Replay selected movements from power-on in pinned FCEUX and compare
the overlapping native observations. Store bulk output under
ignored `local/experiments/E192/`.

```sh
python3 experiments/E192-four-two-pipe-ledge-offset/ledge.py check
python3 experiments/E192-four-two-pipe-ledge-offset/ledge.py scout --seed left
python3 experiments/E192-four-two-pipe-ledge-offset/ledge.py scout --seed right
python3 experiments/E192-four-two-pipe-ledge-offset/ledge.py recover
```
