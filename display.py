#表示と入力

import data
import enemy  # 敵が次に動くマスを求めるために使う

#ルール表示関数（引数：なし　戻り値：なし）
def show_rules():
        print("================ Back Room Dungeon ================")
        print("【目的】")
        print("  鍵(🗝)を拾ってゴール(⛩)にたどり着くと、次の階へ進めます。")
        print("  3階のゴールにたどり着けば脱出成功です。")
        print()

        input("Enter で次へ")

        print()
        print("【ルール】")
        print("  ・1ターンに、あなた(𖠋) → 敵(ᗣ)の順で1マスずつ動きます。")
        print("  ・一度歩いた床は崩れて(X)、もう通れません。")
        print("    ただし、ゴールのマスは何度でも踏めます。")
        print("  ・敵(ᗣ)は決まったレーンを時計回りに回ります（3階では一体逆回り）。")
        print("    壁のマスは飛ばして、その先まで進みます。")
        print("    敵は既に崩れたマスの上を歩くことができます。")
        print("  ・敵と同じ行か列にいて、間に壁がないと見つかります。")
        print("  ・マップの端は、反対側の端につながっています。")
        print("    （敵の視線は反対側までは届きません）")
        print()

        input("Enter で次へ")

        print()
        print("【ハンマーと壁ストック】")
        print("  ・壁(■)に向かって進むと、ハンマーで壊して進めます。")
        print("    壊すたびに、壁ストックが1つ増えます。")
        print("  ・壁ストックを1つ使うと、次のどちらかができます。")
        print("    - c を入力し、上下左右の置けるマスを選んで壁を立てる（1ターン使う）")
        print("    - 崩れた床(x)を、もう一度通れるようにする")
        print("  ・壁ストックは、次の階へ進むとなくなります。")
        print()

        input("Enter で次へ")

        print()
        print("【ゲームオーバー】")
        print("  ・敵に見つかる、または敵とぶつかる")
        print("  ・どこにも動けなくなる")
        print()

        input("Enter で次へ")
        print()
        print("【操作】")
        print("  w:上  a:左  s:下  d:右 r:ルール表示 c:壁・床の設置 q:やめる")
        print("  確認の質問には y(はい) か n(いいえ) で答えます。")
        print()
        print("【記号】")
        print("  \033[1;96m𖠋\033[0m:あなた  \033[1;91mᗣ\033[0m:敵  \033[33m🗝\033[0m:鍵  \033[92m⛩\033[0m:ゴール  ■:壁  \033[90mX\033[0m:崩れた床  .:床")
        print("  赤い \033[1;91m.\033[0m は、敵が回るレーンです。")
        print("  黄色い \033[1;93m!\033[0m は、敵が次のターンに動くマスです。")
        print("===================================================")



#マップ表示関数（引数：なし　戻り値：なし）
def show_map():
    #敵の座標をまとめておく
    enemies = [(e.x, e.y) for e in data.floor.enemies]
    #敵が次のターンに止まるマス
    next_moves = enemy.next_positions()

    #1マスずつ、何があるかで記号を決めて表示する
    for y in range(data.MAP_SIZE):
        for x in range(data.MAP_SIZE):
            cell = data.floor.cells[y][x]
            if (x, y) == (data.player.x, data.player.y):
                if (x, y) in next_moves:
                    mark = "\033[1;96;41m" + "𖠋" + "\033[0m"   # 敵が次に来るマスにいる：赤い背景で警告
                else:
                    mark = "\033[1;96m" + "𖠋" + "\033[0m"   # あなた：太字の明るい水色
            elif (x, y) in enemies:
                mark = "\033[1;91m" + "ᗣ" + "\033[0m"   # 敵：太字の明るい赤
            elif cell.is_wall:
                mark = "■"
            elif cell.has_key:
                mark = "\033[33m" + "🗝" + "\033[0m"
            elif (x, y) == data.floor.goal:
                mark = "\033[92m" + "⛩" + "\033[0m"     # ゴール：明るい緑
            elif cell.visited:
                mark = "\033[90m" + "X" + "\033[0m"     # 崩れた床：灰色
            else:
                mark = "."
            # 敵が次に動くマス（床と崩れた床）は黄色い ! にする
            if (x, y) in next_moves and (mark == "." or cell.visited) and not cell.is_wall and (x, y) not in enemies and (x, y) != (data.player.x, data.player.y):
                mark = "\033[1;93m" + "!" + "\033[0m"
            # 敵のレーン上の床（.）だけ赤くする（崩れた床 X は灰色のまま）
            elif mark == "." and (x, y) in data.LANE:
                mark = "\033[31m" + mark + "\033[0m"
            print(mark + " ", end="")
        print()
    #print(f"debug|  {data.floor.cells}")

    #for i in data.floor.cells:
    #    for j in i:
    #        print(f"{j} ", end="")
    #    print()


#ステータス表示関数（引数：なし　戻り値：なし）
def show_status():
    key = "あり" if data.player.has_key else "なし"
    print(f"現在の階層: {data.floor.level}")
    print(f"現在のターン数: {data.turn}")
    print(f"鍵: {key}")
    print(f"壁ストックの数: {data.player.wall_stock}")


#プレイヤーの方向入力を受け付ける関数（引数：なし　戻り値：str値(プレイヤーの入力）)
def input_direction():
    while(True):
        direction = str(input("方向を入力(w/a/s/d , cで壁設置, qで終了 , rでルール表示): "))
        if (direction == "a") or (direction == "s") or (direction == "d") or (direction == "w") or (direction == "q") or (direction == "r") or (direction == "c"):
            return direction
        else:
            print("無効な入力です。再度入力してください。")

#壁を設置する方向の入力を受け付ける関数（引数：dict(置ける方向)　戻り値：str値(選んだキー)）
def input_wall_direction(choices):
    names = {"w": "上", "a": "左", "s": "下", "d": "右"}

    #置ける方向だけを表示する
    print("壁を置ける方向: " + " ".join(f"{k}({names[k]})" for k in choices))

    while(True):
        direction = input(f"壁を置く方向を入力({'/'.join(choices)}): ")
        if direction in choices:
            return direction
        else:
            print("その方向には置けません。再度入力してください。")


#質問文に対する回答を受け付ける関数（引数：str値(質問文)　戻り値：bool値）
# def ask_yes_no(message):
#      while(True):
#         answer = input(f"{message} (y/n): ")
#         #answer = str(input("y or n): "))
#         if (answer == "y"):
#             return True
#         elif(answer == "n"):
#             return False
#         else:
#             print("無効な入力です。再度入力してください。")
# いらないのでコメントアウト
