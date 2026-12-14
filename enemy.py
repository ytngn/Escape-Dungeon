#敵の動きと「見つかったかどうか」の判定

import data  # 共通のデータ（マップ・プレイヤー・定数など）を使うために読み込む
"""
data.floor.enemies	#敵のリスト。1体ずつ lane_index・x・y を持っている
data.LANE	#レーン20マスの座標リスト（0から数えた座標）
data.player.x, data.player.y	#プレイヤーの位置
data.floor.cells[y][x].is_wall	#そのマスが壁かどうか（y が先なので注意）
"""

def is_seen(enemy):
    """プレイヤーと敵が同じ行・列にいて、間に壁がないか判定する関数"""
    # 引数：enemy（調べたい敵1体）
    # 戻り値：見つかったら True、見つかっていなければ False
    ex, ey = enemy.x, enemy.y #敵の座標
    px, py = data.player.x, data.player.y #プレイヤーの座標

    if ex == px:  # 同じ列にいる場合（x座標が同じ ＝ 縦に並んでいる）
        # step は「敵からプレイヤーへ向かう向き」
        #   プレイヤーが下にいれば +1、上にいれば -1
        step = 1 if ey < py else -1
        # 敵の1つ隣のマスから、プレイヤーの1つ手前のマスまで順に調べる
        # （range の終わりの値 py は含まれない）
        for y in range(ey + step, py, step):
            if data.floor.cells[y][ex].is_wall:
                return False  # 間に壁が1つでもあれば、視線がさえぎられて見つからない
        return True  # 壁が無かった ＝ 見つかった

    elif ey == py:  # 同じ行にいる場合（y座標が同じ ＝ 横に並んでいる）
        # 考え方は上の「同じ列」と同じで、今度は横方向に調べる
        step = 1 if ex < px else -1
        for x in range(ex + step, px, step):
            if data.floor.cells[ey][x].is_wall:
                return False  # 間に壁があれば見つからない
        return True  # 壁が無ければ見つかった

    return False  # 同じ行にも同じ列にもいなければ、見つからない

def check_enemies():
    """敵に見つかったか判定する関数"""
    # 戻り値：どれか1体にでも見つかったら True、全員に見つかっていなければ False
    for enemy in data.floor.enemies:  # 敵を1体ずつ順番に調べる
        if is_seen(enemy):
            return True  # 1体でも見つけたら、その時点で True を返して終了
    return False  # 最後まで誰にも見つからなかった

def next_lane_index(enemy):
    """敵が次に止まるレーン番号を求める関数（壁のマスは飛ばす）"""
    # 引数：enemy（調べたい敵1体）　戻り値：次に止まるレーン番号
    # 表示用（show_map）と移動用（move_enemies）の両方で使う
    # 「% len(data.LANE)」で、最後の番号の次は 0 番に戻る（ぐるぐる周回する）
    next_index = (enemy.lane_index + enemy.step) % len(data.LANE)

    # 次のマスが壁なら、壁でないマスが見つかるまで1つずつ進める
    # （最大でもレーン1周分だけ調べる。全部壁でも無限ループにならないように）
    for _ in range(len(data.LANE)):
        x, y = data.LANE[next_index]  # レーン番号を座標 (x, y) に変換
        if not data.floor.cells[y][x].is_wall:
            break  # 壁でないマスが見つかったので、探すのをやめる
        next_index = (next_index + enemy.step) % len(data.LANE)  # 壁だったのでさらに1つ先へ
    return next_index

def next_positions():
    """すべての敵が次に止まるマスの座標をまとめて返す（画面表示用）"""
    return [data.LANE[next_lane_index(e)] for e in data.floor.enemies]

def move_enemies():
    """敵を移動させる関数（壁のマスは飛ばして、その先のマスまで進む）"""
    # 戻り値：移動の途中で見つかったら True、見つからなければ False
    for enemy in data.floor.enemies:  # 敵を1体ずつ動かす
        next_index = next_lane_index(enemy)  # 次に止まるレーン番号

        # 敵の位置を、見つけたマスに更新する
        enemy.lane_index = next_index
        enemy.x, enemy.y = data.LANE[next_index]

        # 1体動かすたびに、見つかっていないか確認する
        if check_enemies():
            return True  # 敵に見つかった場合はTrueを返す

    return False  # 全員動かしても見つからなかった
