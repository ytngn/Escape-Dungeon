#マップの生成
import random
import data

def create_floor(level, start=None):
    """階層を生成し、floorとスタート座標を返す（start が None ならランダムに決める）"""
    cells = []
    for y in range(data.MAP_SIZE):
        row = []
        for x in range(data.MAP_SIZE):
            row.append(data.Cell())
        cells.append(row)

    floor = data.Floor(level, cells, None, [])

    if start is None:
        start = place_player(floor)

    place_goal(floor, start)
    place_key(floor)
    create_enemies(floor, level, start)
    place_walls(floor, start)

    return floor, start

def place_player(floor):
    """レーンの外側（外周）からプレイヤーの開始位置を選ぶ"""
    size = data.MAP_SIZE
    positions = []
    for y in range(size):
        for x in range(size):
            if x == 0 or y == 0 or x == size - 1 or y == size - 1:
                positions.append((x, y))
    return random.choice(positions)

def place_goal(floor, start):
    """外周のスタート以外のマスにゴールを置く"""
    size = data.MAP_SIZE
    positions = []
    for y in range(size):
        for x in range(size):
            if (x == 0 or y == 0 or x == size - 1 or y == size - 1) and (x, y) != start:
                positions.append((x, y))
    floor.goal = random.choice(positions)

def place_key(floor):
    """レーンの内側4×4マスに鍵を置く"""
    size = data.MAP_SIZE
    inner_start = 2
    inner_end = size - 2

    x = random.randrange(inner_start, inner_end)
    y = random.randrange(inner_start, inner_end)
    floor.cells[y][x].has_key = True

def create_enemies(floor, level, start):
    """プレイヤーと同じ行・列にならない出現位置に敵を置く"""
    # 同じ行・列だと、開始直後に見つかってしまうため
    spawn_indices = []
    for lane_index in data.ENEMY_SPAWNS:
        x, y = data.LANE[lane_index]
        if x != start[0] and y != start[1]:
            spawn_indices.append(lane_index)

    #1階は1体、2階と3階は2体
    if level <= 2:
        selected_indices = random.sample(spawn_indices, level)
    else:
        selected_indices = random.sample(spawn_indices, 2)

    floor.enemies = []
    for lane_index in selected_indices:
        x, y = data.LANE[lane_index]
        floor.enemies.append(data.Enemy(lane_index, x, y))

    #3階は1体だけ逆回り
    if level == 3:
        floor.enemies[0].step = -1

def place_walls(floor, start):
    """全行・全列に1個以上の壁を置き、残りをランダムに置く"""
    size = data.MAP_SIZE

    key_position = None
    for y in range(size):
        for x in range(size):
            if floor.cells[y][x].has_key:
                key_position = (x, y)

    #プレイヤー・ゴール・鍵・敵のマスには置かない
    excluded = {start, floor.goal, key_position}
    excluded |= {(e.x, e.y) for e in floor.enemies}

    #列をシャッフルして各行に1個ずつ置く（全行・全列に1個ずつになる）
    #置けないマスに重なったらやり直す
    while True:
        columns = list(range(size))
        random.shuffle(columns)
        wall_positions = []
        for y in range(size):
            wall_positions.append((columns[y], y))

        if all(position not in excluded for position in wall_positions):
            break

    #残りの壁は x, y が 2〜6 のマスから選ぶ
    candidates = []
    for y in range(2, 7):
        for x in range(2, 7):
            if (x, y) not in excluded and (x, y) not in wall_positions:
                candidates.append((x, y))

    extra_count = data.WALL_COUNT - len(wall_positions)
    wall_positions.extend(random.sample(candidates, extra_count))

    for x, y in wall_positions:
        floor.cells[y][x].is_wall = True
