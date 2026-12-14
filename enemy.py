#敵の動きと「見つかったかどうか」の判定

import data

def is_seen(enemy):
    """敵と同じ行・列にいて、間に壁がなければ True（ワープ方向は見ない）"""
    ex, ey = enemy.x, enemy.y
    px, py = data.player.x, data.player.y

    if ex == px:  # 同じ列
        # 敵の隣のマスからプレイヤーの手前まで、壁があるか調べる
        step = 1 if ey < py else -1
        for y in range(ey + step, py, step):
            if data.floor.cells[y][ex].is_wall:
                return False
        return True

    elif ey == py:  # 同じ行
        step = 1 if ex < px else -1
        for x in range(ex + step, px, step):
            if data.floor.cells[ey][x].is_wall:
                return False
        return True

    return False

def check_enemies():
    """1体にでも見つかったら True"""
    for enemy in data.floor.enemies:
        if is_seen(enemy):
            return True
    return False

def next_lane_index(enemy):
    """敵が次に止まるレーン番号を返す（壁のマスは飛ばす）"""
    next_index = (enemy.lane_index + enemy.step) % len(data.LANE)

    # 壁でないマスまで進める。レーンが全部壁でも止まるよう、最大1周で打ち切る
    for _ in range(len(data.LANE)):
        x, y = data.LANE[next_index]
        if not data.floor.cells[y][x].is_wall:
            break
        next_index = (next_index + enemy.step) % len(data.LANE)
    return next_index

def next_positions():
    """すべての敵が次に止まるマスの座標（画面表示用）"""
    return [data.LANE[next_lane_index(e)] for e in data.floor.enemies]

def move_enemies():
    """敵を1体ずつ進め、その都度判定する。見つかったら True"""
    for enemy in data.floor.enemies:
        enemy.lane_index = next_lane_index(enemy)
        enemy.x, enemy.y = data.LANE[enemy.lane_index]

        # 1体動かすたびに判定する（すれ違いを防ぐため）
        if check_enemies():
            return True

    return False
