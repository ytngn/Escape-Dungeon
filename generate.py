#マップの生成
import random
import data

def create_floor(level, start=None):
    """階層を生成し、floorとスタート座標を返す"""

    #マスを並べてベースのマップを作る
    cells = []
    for y in range(data.MAP_SIZE):
        row = []
        for x in range(data.MAP_SIZE):
            cell = data.Cell()
            row.append(cell)

        cells.append(row)

    #階層データを作成
    floor = data.Floor(level, cells, None, [])

    #1階はプレイヤーの初期位置がランダム
    if start is None:
        start = place_player(floor)

    #各要素を配置
    place_goal(floor, start)
    place_key(floor)
    create_enemies(floor, level, start)
    place_walls(floor, start)

    #作成した階層データと開始位置を返す
    return floor, start

def place_player(floor):
    """レーンの外側からプレイヤーの開始位置を選ぶ"""
    size = data.MAP_SIZE

    #マップの外周を開始位置の候補にする
    positions = []
    for y in range(size):
        for x in range(size):
            if x == 0 or y == 0 or x == size - 1 or y == size - 1:
                positions.append((x, y))

    #候補の中からランダムに1マス選んで返す
    return random.choice(positions)

def place_goal(floor, start):
    """プレイヤー以外のレーン外側にゴールを置く"""
    size = data.MAP_SIZE

    #外周のうち、プレイヤーの開始位置以外を候補にする
    positions = []
    for y in range(size):
        for x in range(size):
            if (x == 0 or y == 0 or x == size - 1 or y == size - 1) and (x, y) != start:
                positions.append((x, y))

    #候補の中からランダムに1マス選んで、ゴールとして記録する
    floor.goal = random.choice(positions)

def place_key(floor):
    """レーンの内側4×4マスにカギを配置"""
    size = data.MAP_SIZE
    inner_start = 2
    inner_end = size - 2

    x = random.randrange(inner_start, inner_end)
    y = random.randrange(inner_start, inner_end)

    #選んだマスにカギがあることを記録
    floor.cells[y][x].has_key = True

def create_enemies(floor, level, start):
    """プレイヤーと同じ行・列にならない位置に敵を配置"""
    # 同じ行・列に置くと、ゲーム開始直後にいきなり見つかってしまうため

    #敵の出現候補を調べ、プレイヤーと同じ行・列の候補を除く
    spawn_indices = []
    for lane_index in data.ENEMY_SPAWNS:
        x, y = data.LANE[lane_index]          # レーン番号 → 座標
        if x != start[0] and y != start[1]:   # x も y もプレイヤーと違えばOK
            spawn_indices.append(lane_index)

    #階層の番号と同じ数だけ、出現位置を重複なしで選ぶ（1階なら1体、3階なら3体）
    if level <= 2:
        selected_indices = random.sample(spawn_indices, level)
    else:
        selected_indices = random.sample(spawn_indices, 2)  # 3階は敵2体（1体は逆回り）

    #選んだレーン番号から座標を取り出して敵を配置
    floor.enemies = []
    for lane_index in selected_indices:
        x, y = data.LANE[lane_index]
        floor.enemies.append(data.Enemy(lane_index, x, y))

    #3階は一体逆回り
    if level == 3:
        floor.enemies[0].step = -1

def place_walls(floor, start):
    """全行・全列に1個以上の壁を置き、残りをランダム配置"""
    size = data.MAP_SIZE

    #鍵のあるマスを探し、壁を置かない位置として記録
    key_position = None
    for y in range(size):
        for x in range(size):
            if floor.cells[y][x].has_key:
                key_position = (x, y)

    #プレイヤー・ゴール・鍵のマスは壁の候補から除外
    excluded = {start, floor.goal, key_position}
    excluded |= {(e.x, e.y) for e in floor.enemies}

    #列を重複なく割り当て、各行・列に壁を一個ずつ置く
    #除外したいマスに重なってしまったら、やり直す（重ならなくなるまでくり返す）
    while True:
        columns = list(range(size))
        random.shuffle(columns)
        wall_positions = []
        for y in range(size):
            wall_positions.append((columns[y], y))

        if all(position not in excluded for position in wall_positions):
            break

    #すでに置いた壁と除外対象を避け、追加の壁を置ける場所を集める
    candidates = []
    for y in range(2, 7):
        for x in range(2, 7):
            if (x, y) not in excluded and (x, y) not in wall_positions:
                candidates.append((x, y))

    #各行・列に置いた壁に加え、規定数になるまで候補から選ぶ
    extra_count = data.WALL_COUNT - len(wall_positions)
    wall_positions.extend(random.sample(candidates, extra_count))

    #選んだ座標に壁を配置
    for x, y in wall_positions:
        floor.cells[y][x].is_wall = True