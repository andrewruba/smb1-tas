# Normal flag endings and the next area's frame-counter phase

Read-only source/evidence audit, 2026-11-26. This adds **zero controller histories
and zero emulator runs**. It concerns ordinary flag-to-castle endings and their
normal next-level loading path. It is distinct from E048's warp-entry question:
a pipe's transition can begin initialization on different frames inside a later
loading bucket, without a preceding star-flag interval timer fixing that entry.

## Measured transition timings

R000's saved E025 executed hooks identify each `InitializeArea` call. E025's
after-frame trace and E017's physics trace supply the surrounding mode, timer
and control states. The one held interval update is the initialization overrun;
it is not an inferred missing gameplay update.

| Destination | Star task 5 | New level/task 0 | InitializeArea hook | Held interval sample/task 1 | ScreenTimer loads 7 | First decrement to 6 | Seventh decrement/task 8 | Control ready |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8-2 | 10812 | 10813 | 10814 | 10815 | 10821 | 10834 | 10960 | 10979 |
| 8-3 | 12955 | 12956 | 12957 | 12958 | 12964 | 12977 | 13103 | 13122 |
| 8-4 | 15056 | 15057 | 15058 | 15059 | 15065 | 15078 | 15204 | 15223 |

At each initialization hook, interval control is 18; it remains 18 in the held
sample. The screen timer loads at interval 12. Each control-ready sample has
interval 1. The task-8 sample contains ScreenTimer=7 again because
`ResetSpritesAndScreenTimer` immediately reloads that timer after observing its
seventh decrement to zero.

Across five saved E028 observers, **50 observations** tie the correct 8-4 control
frame 15223. This count includes repeated baseline/no-op controls across batches;
it is not 50 distinct movies. Every one has Star5=15056, next-level task0=15057,
task1=15059, and clock244 at Star2:

| Observer directory | Tied observations |
| --- | ---: |
| `flag-observed-001` | 18 |
| `flag-clip-observed-001` | 14 |
| `flag-fraction-observed-001` | 14 |
| `flag-force-observed-001` | 2 |
| `flag-clock-observed-001` | 2 |

These observers did not directly log `FrameCounter`. Equal counter phase is the
source inference below, supported by identical initialization and subsequent
loading schedules; it is not a new counter measurement.

## Why ordinary tied endings reset the incoming phase

`InitializeArea` calls `InitializeMemory` with Y=$4b (`prg.asm`2135–2145).
The clearing loop at 2254–2273 clears $0009 (`FrameCounter`) while preserving
$077f (`IntervalTimerControl`). Its separate timer clear covers $0780–$07a1,
also leaving $077f intact. `SecondaryGameSetup` does not reset the frame counter
again. NMI increments it at line141 on each unpaused update.

Consequently the incoming 8-1 counter phase is erased at the observed 8-2
initialization, then again at the 8-3 and 8-4 initializations. A tied control
frame alone does not prove equal counter phase; the equal last-initialization
frame and equal intervening update schedule are the necessary evidence here.

For an ordinary ending, `DrawFlagSetTimer` writes six interval ticks and
`DelayToAreaEnd` waits for both that timer and event music (`prg.asm`9695–9712).
When music has already ended, Star5 is fixed to the timer's expiry update.
`PlayerEndLevel` then changes the level on the next update, and `GameMode` calls
`InitializeArea` on the following one (4654–4699,4070–4077). Moving an earlier
flag or castle event within the same expiry bucket therefore does not move the
last counter reset.

Normal loading nevertheless has real slack. From the measured 8-4 schedule,
initialization delayed by 1–12 ordinary updates would load ScreenTimer7 no later
than15077, still before the same first decrement15078. It could then regain
control at15223 with a correspondingly different counter. A 13-update delay
loads the timer after that decrement and misses the bucket. The same offsets
apply to the measured 8-2 schedule. This is a **conditional source calculation**,
not a tested delayed initialization. It assumes the same initialization,
overrun, screen tasks, unpaused interval phase and entrance path.

## The music gate does not supply that delay in the checked ordinary endings

The end-level music's square-2 stream has25 notes totaling324 SoundEngine
updates: the header uses length offset $20, and the note lengths in
`WinLevelMusData` sum to324. `HandleSquare2Music` advances the note counter even
when another square-2 sound suppresses register writes, and its terminator clears
`EventMusicBuffer` (`music-engine.asm`692–746; `music-data.asm`45–46,272–277,
377–383). Independently, the existing E028 `verify-clip243-001` full-RAM trace
records music buffer32 beginning14563 and clearing14887, exactly324 frames later.

Let C be ordinary castle/Star2 entry and D its displayed clock. For the usual
castle contact, Mario has already reached Y>=174, so `PlayerEndLevel` has queued
music by C; it starts no later than C+1. With unchanged unpaused music progression
it ends by C+325. With no fireworks, Star4 occurs at C+D+33, and six interval
ticks require at least106 further updates. Thus timer expiry is no earlier than
C+D+139. For **D>=186**, music must be finished by expiry. Fireworks can add delay,
not create an earlier timer expiry.

R000 uses D=200 after 8-1 and D=244 after 8-3; all50 tied E028 observations use244.
As an additional source check using observed Y/ScrollLock transitions, R000 queues
music at10409 and14588, predicting completion10734 and14913, respectively—78
and143 frames before the measured Star5 updates. These completion dates are
source predictions; the R000 traces used here do not directly log the music buffer.

Therefore an ordinary flag-height/timing adjustment in these measured buckets
does not expose a free late-initialization phase. A concrete reopening condition
would be **Star2 before the Y174 music trigger**, or an affordable ending below
clock186 whose music actually outlasts the interval timer. Neither prerequisite
is established by this audit. A different entrance path, timer-suppression state,
powerup/injury route, or changed initialization sequence remains outside its scope.

Pause is not a free substitute: NMI skips both timer updates and `FrameCounter`
while paused, so paused real frames do not advance their relative phase. The
pause handler is unavailable during loading tasks0–2 (`prg.asm`119–141,199–236).
This statement does not claim equality of RNG, sound, or complete emulator state.

## Evidence identities

Paths are repository-relative; `local/` files remain ignored. All hashes were
recomputed for this audit.

| File | SHA256 |
| --- | --- |
| `external/smb1-disassembly/src/prg.asm` | `01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137` |
| `external/smb1-disassembly/src/ram.asm` | `c1a7eb70dc551df7a92c03daaad9f0177368a802e34823de39c0f1d3af0ca164` |
| `external/smb1-disassembly/src/music-engine.asm` | `088719007d2de968910a1031c61732423539a7ebf355fd57b729abe9900e5ecf` |
| `external/smb1-disassembly/src/music-data.asm` | `312d1a6dfe4d48657022aa305f84aef677e8c8c63868d97de550dad79c4d0404` |
| `local/experiments/E017/physics-baseline-001/trace.csv` | `551204508b9b531f15a69e2222653daab85caa1a2b6a32d34d6af648e37aced1` |
| `local/experiments/E025/fresh-r000-001/trace.csv` | `558082d7de5a2e64159893bd3df96615c9a5f66593e85c964a45489f894a919c` |
| `local/experiments/E025/fresh-r000-001/events.csv` | `ac01cb8ef1df044df6dfb0d7936d60a2d4f9af6092e65875693303885aba44a2` |
| `local/experiments/E028/verify-clip243-001/trace.csv` | `cfe78f66fedde396ead114d72bbf70c196f52a7d0a9a95f61c0b7d4577419466` |
| `local/experiments/E028/flag-observed-001/checkpoints.csv` | `6521f3bea66f44b0790b2cde5ff6c2cee21ca2f295cc17fa701895e5dcc73525` |
| `local/experiments/E028/flag-clip-observed-001/checkpoints.csv` | `317fbdd7b180b7adfc4029454af964d50eb653f917331e4830728aba3d22a15a` |
| `local/experiments/E028/flag-fraction-observed-001/checkpoints.csv` | `0dc97d72257a6d55a3b0216f4db5335f867879893858611e63cf015f5d35ffb1` |
| `local/experiments/E028/flag-force-observed-001/checkpoints.csv` | `8f930c633917cde440558f4526670d6b5152d28e2cbcbbb752b9b790014ee42a` |
| `local/experiments/E028/flag-clock-observed-001/checkpoints.csv` | `621db0005f50c593d65145046dcb1bf56ec9e1f3d7ad895aba91f790c93b0dfd` |
