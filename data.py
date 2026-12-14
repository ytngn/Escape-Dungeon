#クラス・定数・グローバル変数

#グローバル変数（ゲーム中に値が変わるもの）
floor = None            #現在の階層データ（Floor クラス）。None は「まだ何も入っていない」という意味
player = None           #プレイヤーのデータ（Player クラス）
turn = 0                #経過ターン数
is_game_over = False    #敗北条件を満たしたらTrue
is_game_clear = False   #最下層(B3F)のゴールに着いたらTrue

#定数（ゲーム中に値が変わらないもの。慣習として大文字で書く）
MAP_SIZE = 8            #マップのサイズ(一辺)　→ 8×8マス。座標は 0〜7
WALL_COUNT = 12         #壁の数
MAX_FLOOR = 3           #最下層
LANE = [                #敵の移動レーンの座標 (x, y)。この順番に1マスずつ進み、最後まで行くと先頭に戻る
    (1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (6, 1),
    (6, 2), (6, 3), (6, 4), (6, 5), (6, 6),
    (5, 6), (4, 6), (3, 6), (2, 6), (1, 6),
    (1, 5), (1, 4), (1, 3), (1, 2),
]
ENEMY_SPAWNS = [2, 7, 12, 17]       #敵の初期座標（座標そのものではなく、LANE の何番目かを表す番号）
DIRECTIONS = {                      #移動キー → (xの変化量, yの変化量)
    "w": (0, -1),
    "a": (-1, 0),
    "s": (0, 1),
    "d": (1, 0),
}

#クラス（データをひとまとめにする「設計図」）
##各層のマップ
class Floor:
    def __init__(self, level, cells, goal, enemies):
        self.level = level
        self.cells = cells
        self.goal = goal
        self.enemies = enemies

##1マスの状態
class Cell:
    def __init__(self, is_wall=False, visited=False, has_key=False):
        self.is_wall = is_wall
        self.visited = visited
        self.has_key = has_key

##プレイヤーの位置と所持品（鍵と壁の所持数は0で初期化する）
class Player:
    def __init__(self, x, y, has_key=0, wall_stock=0):
        self.x = x
        self.y = y
        self.has_key = has_key
        self.wall_stock = wall_stock

##敵のレーン上の位置
class Enemy:
    def __init__(self, lane_index, x, y, step=1):
        self.lane_index = lane_index
        self.x = x
        self.y = y
        self.step = step #回る向き