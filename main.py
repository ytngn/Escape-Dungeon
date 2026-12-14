#ゲーム全体の流れ（このファイルを実行するとゲームが始まる）

import os
import data
import art
from generate import create_floor                                    # マップを作る
from display import show_rules, show_map, show_status, input_direction, input_wall_direction  # 画面表示・入力
from player import player_move, placeable_directions, place_wall, wrap                                 # プレイヤーの移動
from enemy import move_enemies, check_enemies                        # 敵の移動・発見判定

# このファイルが置かれているフォルダの場所を求めている
os.path.dirname(os.path.abspath(__file__))

def  init_game():
    """ゲームの状態を初期化して1階を生成"""
    data.turn = 0
    data.is_game_over = False
    data.is_game_clear = False

    #1階はスタート位置ランダム
    data.floor, start = create_floor(1, None)
    data.player = data.Player(start[0], start[1])
    data.floor.cells[start[1]][start[0]].visited = True

def check_goal():
    """鍵を持ってゴールにいるか判定"""
    return (data.player.x, data.player.y) == data.floor.goal and data.player.has_key > 0

def next_floor():
    """現在のゴールを次の階のスタートにして、プレイヤーを初期化"""
    start = data.floor.goal
    level = data.floor.level + 1  # 階層を1つ進める

    # 次の階を作り、プレイヤーを新しく作り直す（鍵・壁ストックは0に戻る）
    data.floor, start = create_floor(level, start)
    data.player = data.Player(start[0], start[1])
    data.floor.cells[start[1]][start[0]].visited = True  # スタート地点は歩いたマスにする

def can_move():
    """上下左右のいずれかに移動できるか判定"""
    # 戻り値：どこかへ動けるなら True、どこにも動けなければ False
    # DIRECTIONS.values() で (0, -1) などの「動く量」を1つずつ取り出す
    for dx, dy in data.DIRECTIONS.values():
        # 移動先の座標を求める（マップの端を越えたら反対側へ回り込む）
        x, y = wrap(data.player.x + dx, data.player.y + dy)
        cell = data.floor.cells[y][x]

        if cell.is_wall:        #ハンマーで壊せる
            return True
        if(x, y) == data.floor.goal:     #ゴールは何回でも踏める
            return True
        if not cell.visited:            #まだ踏んでない床
            return True
        if data.player.wall_stock > 0:  # 壁ストックがあれば、歩いたマスでも通れるようにできるので動ける
            return True

    return False

def main():
    print(art.TITLE)
    input("Enter で説明に進む")
    show_rules()  # 最初にルールを表示
    input("Enter でゲーム開始")
    init_game()   # ゲームを初期化して1階を作る
    print(art.FLOOR_ART[1])
    input("Enter で続ける")

    while True:
        # 動けるマスがなくなったらゲームオーバー
        if not can_move():
            show_map()
            print("移動できるマスがありません・・・ゲームオーバー")
            print(art.GAME_OVER)
            data.is_game_over = True
            break
        print("\n" * 2 + art.turn_header(data.turn, data.floor.level))
        show_map()
        show_status()

        direction = input_direction()
        if direction == "q":
            print("ゲームを終了します")
            break

        #rが入力されたらルール表示
        if direction == "r":
            show_rules()
            continue

        if direction == "c":
            #壁ストックがなければ、ターンを使わずに入力し直す
            if data.player.wall_stock <= 0:
                print("壁ストックがありません。壁を置くには、先に壁を壊してください。")
                input("Enter で続ける")
                continue

            #四方に置けるマスがなければ、ターンを使わずに入力し直す
            choices = placeable_directions()
            if not choices:
                print("周りに壁を置けるマスがありません。")
                input("Enter で続ける")
                continue

            #置ける方向の中から選んで壁を置く
            key = input_wall_direction(choices)
            place_wall(*choices[key])
            print("壁を設置しました。")

        #移動できなかったらターンを使わずに入力し直す
        elif not player_move(direction):
            continue
        data.turn += 1

        #プレイヤーが動いたあとに見つかったか判定
        if check_enemies():
            show_map()
            print(art.GAME_OVER)
            print("敵に見つかった！ゲームオーバー")
            data.is_game_over = True
            break

        #鍵を持ってゴールに着いたか
        if check_goal():
            if data.floor.level == data.MAX_FLOOR:
                show_map()
                print(art.GAME_CLEAR)

                print(f"脱出成功！ {data.turn}ターンでクリアしました")
                data.is_game_clear = True
                break
            next_floor()
            print(art.FLOOR_ART[data.floor.level])
            input("Enter で続ける")
            continue

         #敵が動いたあとに見つかったか判定
        if move_enemies():
            show_map()
            print(art.GAME_OVER)
            print("敵に見つかった！ゲームオーバー")
            data.is_game_over = True
            break

if __name__ == "__main__":
    main()
    