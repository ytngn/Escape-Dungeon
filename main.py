#ゲーム全体の流れ（このファイルを実行するとゲームが始まる）

import data
import art
import time
from ai import RandomAI, BackRoomAI
from generate import create_floor
from display import show_rules, show_map, show_status, input_direction, input_wall_direction
from player import player_move, placeable_directions, place_wall, wrap
from enemy import move_enemies, check_enemies

def init_game():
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
    level = data.floor.level + 1

    # プレイヤーを作り直すので、鍵・壁ストックは0に戻る
    data.floor, start = create_floor(level, start)
    data.player = data.Player(start[0], start[1])
    data.floor.cells[start[1]][start[0]].visited = True

def can_move():
    """上下左右（ワープ先を含む）のどれかに進めるか判定"""
    for dx, dy in data.DIRECTIONS.values():
        x, y = wrap(data.player.x + dx, data.player.y + dy)
        cell = data.floor.cells[y][x]

        if cell.is_wall:                    #ハンマーで壊せる
            return True
        if (x, y) == data.floor.goal:       #ゴールは何回でも踏める
            return True
        if not cell.visited:
            return True
        if data.player.wall_stock > 0:      #ストックで踏んだマスを戻せる
            return True

    return False

def select_player():
    """誰がプレイするかを選ぶ。人なら None、AI ならその AI を返す"""
    print("【プレイ方法】")
    print("  1: 自分でプレイ")
    print("  2: ランダムAI")
    print("  3: 幅優先探索AI")
    while True:
        choice = input("番号を入力(1/2/3): ")
        if choice == "1":
            return None
        if choice == "2":
            return RandomAI()
        if choice == "3":
            return BackRoomAI()
        print("無効な入力です。再度入力してください。")

def main():
    print(art.TITLE)
    input("Enter で説明に進む")
    show_rules()
    ai = select_player()            #説明を見た後に選ぶ
    data.auto_play = ai is not None
    input("Enter でゲーム開始")
    init_game()
    print(art.FLOOR_ART[1])
    input("Enter で続ける")

    while True:
        if not can_move():
            show_map()
            print("移動できるマスがありません・・・ゲームオーバー")
            print(art.GAME_OVER)
            data.is_game_over = True
            break
        print("\n" * 2 + art.turn_header(data.turn, data.floor.level))
        show_map()
        show_status()

        wall_key = None
        if ai:
            direction, wall_key = ai.choose_action()
            print(f"AIの入力: {direction}{wall_key or ''} (目的{ai.mode}) ")
            time.sleep(0.2)
        else:
            direction = input_direction()
        if direction == "q":
            print("ゲームを終了します")
            break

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

            key = wall_key if ai else input_wall_direction(choices)
            place_wall(*choices[key])
            print("壁を設置しました。")

        #移動できなかったらターンを使わずに入力し直す
        elif not player_move(direction):
            continue
        data.turn += 1

        if check_enemies():
            show_map()
            print(art.GAME_OVER)
            print("敵に見つかった！ゲームオーバー")
            data.is_game_over = True
            break

        if check_goal():
            if data.floor.level == data.MAX_FLOOR:
                show_map()
                print(art.GAME_CLEAR)

                print(f"脱出成功！ {data.turn}ターンでクリアしました")
                data.is_game_clear = True
                break
            next_floor()
            print(art.FLOOR_ART[data.floor.level])
            if data.auto_play:
                time.sleep(1)       # 階の絵を少し見せる
            else:
                input("Enter で続ける")
            continue

        if move_enemies():
            show_map()
            print(art.GAME_OVER)
            print("敵に見つかった！ゲームオーバー")
            data.is_game_over = True
            break

if __name__ == "__main__":
    main()
    