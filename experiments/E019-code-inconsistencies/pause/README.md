# E019 pause and random-number clock

The initial4-entry pilot and257-entry grid confirm gameplay freezes while RNG
advances. Best accepted lower rightward shot is game-relative12223 (2 earlier)
but the selected52-frame pause fires at real12275 (50 later). A normalized
coordinate is a diagnostic, never a free timing credit.

## Defined boundary test before execution

The source recurrence, checked against original-start FCEUX, is a seven-byte
right shift with incoming carry from XOR of bit1 in bytes0 and1. A finite source
model from the observed state returns to all seven original bytes after32767
steps. This is a model result until the following actual-input test.

One full-cycle variant plus noop, branch12189/end44960. Pause row12190, wait
32767 frozen gameplay frames, unpause44957 and consume original row12190 onward.
The parent is R000 padded with neutral rows to44960 (original17868 input rows
preserved). The long variant uses the same generator, only its new cycle family.
Use unchanged harness with this padded parent. This costs2 additional explicit
entries under the512 arm cap. Prediction: after44956, all RNG bytes match12189,
Mario/game-clock/interval/enemy state never advanced; after unpause normal
execution resumes. Read-only FCEUX verification uses only the final window to
avoid recording32767 redundant frozen frames. No arbitrary-memory or speed
claim follows from RNG phase control, and elapsed pause time always counts.
