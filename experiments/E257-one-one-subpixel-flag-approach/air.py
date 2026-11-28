"""Enumerate six controller updates in the empty 1-1 flag approach."""

from dataclasses import replace
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E167-one-one-early-stair-input-screen"))
import screen_contact as contact  # noqa: E402


physics = contact.physics
COLUMNS = ROOT / "local/experiments/E025/fresh-r000-001/columns.csv"
COLUMNS_SHA = "4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477"
START, END = 1272, 1278
END_X16 = 50385
FIRST_X16 = END_X16 - (END - START) * 40
MAX_LOSS = 20
EPISODES = {f"{arc}-{phase:02d}" for arc in "abcd" for phase in range(32)}
HEIGHTS = {"a": 151, "b": 152, "c": 150, "d": 149}


def loaded_columns():
    assert physics.digest(COLUMNS) == COLUMNS_SHA
    wanted = {195, 196, 197}
    columns = {
        int(row["world_column"]): bytes.fromhex(row["tiles_hex"])
        for row in physics.rows(COLUMNS)
        if row["visit"] == "4" and int(row["world_column"]) in wanted
    }
    assert set(columns) == wanted
    return columns


def advance(pose, direction):
    assert pose.movement.state != 0 and not pose.previous_a
    assert (pose.y_speed, pose.y_force, pose.gravity, pose.fall_force) == (4, 0, 144, 144)
    movement = contact.motion(pose.movement, 64 | direction)
    y, speed, force, fraction = physics.move_y(
        pose.y, pose.y_speed, pose.y_force, pose.y_fraction, pose.fall_force)
    return replace(pose, movement=movement, y=y, y_speed=speed,
                   y_force=force, y_fraction=fraction)


def check_probes(pose, columns, sampled):
    position = pose.movement.x16 // 16, pose.y
    if position in sampled:
        return
    x, y = position
    for dx, dy in ((8, 18), (3, 32), (12, 32), (2, 24), (13, 24)):
        sample_x, sample_y = x + dx, y + dy
        assert sample_x // 16 in columns and 32 <= sample_y < 208, (sample_x, sample_y)
        tile = columns[sample_x // 16][(sample_y - 32) // 16]
        assert tile == physics.tile(sample_x, sample_y) == 0, (sample_x, sample_y, tile)
    sampled.add(position)


def running(pose):
    move = pose.movement
    return (move.speed, move.cache, move.facing, move.moving, move.collision) == (40, 40, 2, 1, 255)


def enumerate_air(start_ram_by_episode, stock_finish_ram_by_episode):
    """Return new cap-restored poses and a JSON-safe arithmetic summary."""
    assert set(start_ram_by_episode) == set(stock_finish_ram_by_episode) == EPISODES
    columns = loaded_columns()
    sampled = set()
    inherited = set()
    frontier = {}
    for episode in sorted(EPISODES):
        start_ram = start_ram_by_episode[episode]
        finish_ram = stock_finish_ram_by_episode[episode]
        assert len(start_ram) == len(finish_ram) == 2048
        assert start_ram[0x0e] == finish_ram[0x0e] == 8
        pose = physics.pose(start_ram)
        finish = physics.pose(finish_ram)
        assert running(pose) and running(finish)
        assert pose.movement.x16 == FIRST_X16 and finish.movement.x16 == END_X16
        assert finish.y == HEIGHTS[episode[0]] and pose.y == finish.y - 4 * (END - START)
        check_probes(pose, columns, sampled)
        frontier.setdefault(pose, (episode, ()))
        for _ in range(START, END):
            pose = advance(pose, 1)
            check_probes(pose, columns, sampled)
        assert pose == finish, episode
        inherited.add(finish)

    initial_poses = len(frontier)
    assert initial_poses == len(EPISODES)
    moves, layers = 0, []
    for frame in range(START + 1, END + 1):
        following = {}
        for pose, (episode, prefix) in frontier.items():
            for direction in range(4):
                after = advance(pose, direction)
                check_probes(after, columns, sampled)
                following.setdefault(after, (episode, prefix + (direction,)))
                moves += 1
        frontier = following
        layers.append(dict(frame=frame, poses=len(frontier), moves=moves))

    leaders = {height: [] for height in sorted(HEIGHTS.values())}
    by_loss = {}
    reused = 0
    for pose, (episode, directions) in frontier.items():
        loss = END_X16 - pose.movement.x16
        if not 0 <= loss <= MAX_LOSS or not running(pose):
            continue
        if pose in inherited:
            reused += 1
            continue
        assert pose.y == HEIGHTS[episode[0]] and len(directions) == END - START
        leaders[pose.y].append(dict(episode=episode, directions=list(directions), pose=pose))
        by_loss[loss] = by_loss.get(loss, 0) + 1

    assert reused == len(inherited) == len(EPISODES)
    for rows in leaders.values():
        rows.sort(key=lambda row: (-row["pose"].movement.x16, row["pose"].movement.force,
                                   row["episode"], row["directions"]))
    return leaders, dict(
        inherited_matches=len(EPISODES), inherited_endpoints_reproduced=reused,
        initial_poses=initial_poses, terrain_sha256=COLUMNS_SHA,
        checked_player_coordinates=len(sampled),
        checked_player_x=[min(x for x, _ in sampled), max(x for x, _ in sampled)],
        checked_player_y=[min(y for _, y in sampled), max(y for _, y in sampled)],
        moves=moves, layers=layers, novel_poses=sum(map(len, leaders.values())),
        by_height={str(height): len(rows) for height, rows in leaders.items()},
        by_loss_ticks={str(loss): count for loss, count in sorted(by_loss.items())})
