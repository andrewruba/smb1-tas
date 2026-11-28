"""Enumerate the six late steering updates from right-facing 1-1 descents."""

from collections import Counter
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E257-one-one-subpixel-flag-approach"))
import air  # noqa: E402


HEIGHT = 149
PHASES = 64
MIN_X16 = 50376
UPDATES = air.END - air.START


def running_right(pose, min_speed=40):
    motion = pose.movement
    return (min_speed <= motion.speed == motion.cache <= 40
            and (motion.facing, motion.moving, motion.collision) == (1, 1, 255))


def enumerate_approaches(first, last, *, height=HEIGHT, min_x16=MIN_X16, min_speed=40):
    """Verify straight terminal-flight controls and retain unique rightward approaches."""
    assert len(first) == PHASES and first.keys() == last.keys()
    assert 0 <= min_x16 <= air.END_X16 and 0 <= min_speed <= 40
    columns = air.loaded_columns()
    sampled, start_phases = set(), set()
    frontier, inherited = {}, {}
    straight = (1,) * UPDATES

    for episode in sorted(first):
        start_ram, finish_ram = first[episode], last[episode]
        assert len(start_ram) == len(finish_ram) == 2048
        assert start_ram[0x0E] == finish_ram[0x0E] == 8
        start, finish = air.physics.pose(start_ram), air.physics.pose(finish_ram)
        assert running_right(start) and running_right(finish)
        assert (start.movement.x16, start.y) == (air.FIRST_X16, height - 4 * UPDATES)
        assert (finish.movement.x16, finish.y) == (air.END_X16, height)

        start_phases.add(start.movement.force)
        frontier[start] = episode, ()
        after = start
        air.check_probes(after, columns, sampled)
        for direction in straight:
            after = air.advance(after, direction)
            air.check_probes(after, columns, sampled)
        assert after == finish, episode
        inherited[finish] = episode, straight

    assert len(frontier) == len(inherited) == len(start_phases) == PHASES
    assert sorted(start_phases) == list(range(min(start_phases), 256, 4))

    layers, moves = [], 0
    for frame in range(air.START + 1, air.END + 1):
        following = {}
        for pose, (episode, prefix) in frontier.items():
            for direction in range(4):
                after = air.advance(pose, direction)
                air.check_probes(after, columns, sampled)
                following.setdefault(after, (episode, prefix + (direction,)))
                moves += 1
        frontier = following
        layers.append(dict(frame=frame, poses=len(frontier), moves=moves))

    assert inherited.keys() <= frontier.keys()
    leaders, by_loss = [], Counter()
    for pose, candidate in frontier.items():
        x16 = pose.movement.x16
        if not (min_x16 <= x16 <= air.END_X16 and running_right(pose, min_speed)):
            continue
        episode, directions = inherited.get(pose, candidate)
        assert pose.y == height and len(directions) == UPDATES
        leaders.append(dict(episode=episode, directions=list(directions), pose=pose))
        by_loss[air.END_X16 - x16] += 1

    leaders.sort(key=lambda row: (-row["pose"].movement.x16, row["pose"].movement.force,
                                  row["episode"], row["directions"]))
    return {height: leaders}, dict(
        inherited_matches=len(inherited), initial_poses=len(first),
        eligible_poses=len(leaders), novel_poses=len(leaders) - len(inherited),
        checked_player_coordinates=len(sampled),
        checked_player_x=[min(x for x, _ in sampled), max(x for x, _ in sampled)],
        checked_player_y=[min(y for _, y in sampled), max(y for _, y in sampled)],
        terrain_sha256=air.COLUMNS_SHA,
        moves=moves, layers=layers,
        by_loss_ticks={str(loss): count for loss, count in sorted(by_loss.items())})
