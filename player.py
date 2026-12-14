#プレイヤーの行動（移動・壁を壊す・壁を置く・鍵を拾う）
import data
import display
import art

def player_move(direction):
    """プレイヤーを1マス移動し、移動できたらTrueを返す"""

    #入力された方向から移動先の座標を求める
    dx, dy = data.DIRECTIONS[direction]
    old = (data.player.x, data.player.y)
    nx, ny = wrap(data.player.x + dx, data.player.y + dy)
    target = data.floor.cells[ny][nx]

    #進む先が壁なら、壊して進むか確認する
    if target.is_wall:
        # if not display.ask_yes_no("壁を壊して進みますか？"):
        #     return False いらないのでコメントアウト
        break_wall(nx, ny)

    #進む先が踏んだマスなら、壁ストックを使って戻す
    elif target.visited and (nx, ny) != data.floor.goal:
        if data.player.wall_stock <= 0:
            print("そのマスは踏んだことがあるため進めません。")
            input("Enter で続ける")
            return False
        data.player.wall_stock -= 1
        target.visited = False

    #移動元を踏んだマスにして、プレイヤーを移動先へ動かす
    data.floor.cells[old[1]][old[0]].visited = True
    data.player.x, data.player.y = nx, ny

    #移動先に鍵があれば拾う
    pick_key()
    return True

def placeable_directions():
    """自分の四方のうち、壁を置ける方向のキーと座標を辞書で返す"""

    enemies = [(e.x, e.y) for e in data.floor.enemies]
    directions = {}
    for key, (dx, dy) in data.DIRECTIONS.items():
        nx, ny = wrap(data.player.x + dx, data.player.y + dy)
        cell = data.floor.cells[ny][nx]

        #壁・ゴール・鍵・敵のマスには置けない
        if cell.is_wall or cell.has_key or (nx, ny) == data.floor.goal or (nx, ny) in enemies:
            continue
        directions[key] = (nx, ny)
    return directions

def wrap(x, y):
    """マップの外に出た座標を反対側の端に戻す"""

    #マップサイズで割った余りにすると、端を越えた座標が反対側に戻る
    return x % data.MAP_SIZE, y % data.MAP_SIZE

def break_wall(x, y):
    """壁を壊して床にし、壁ストックを1増やす"""

    #壁をなくして、壊したがれきをストックに加える
    data.floor.cells[y][x].is_wall = False
    data.player.wall_stock += 1

def place_wall(x, y):
    """指定したマスに壁を立て、壁ストックを1減らす"""

    #指定したマスを壁にして、踏んだ記録を消す
    cell = data.floor.cells[y][x]
    cell.is_wall = True
    cell.visited = False

    #使った分だけストックを減らす
    data.player.wall_stock -= 1

def pick_key():
    """今いるマスに鍵があれば拾う"""

    #プレイヤーのいるマスに鍵があれば、マスから取ってプレイヤーに持たせる
    cell = data.floor.cells[data.player.y][data.player.x]
    if cell.has_key:
        cell.has_key = False
        data.player.has_key = True
        print("\n鍵を手に入れました！")
        print(art.KEY_GET)
        input("Enter で続ける")