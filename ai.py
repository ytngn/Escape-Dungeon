#幅優先探索AI
from collections import deque
import random
import data
from player import wrap, placeable_directions

MODE_KEY = 1    #鍵をとる
MODE_GOAL = 2   #ゴールへ向かう
MODE_WAIT = 3   #時間を稼ぐ
MODE_WALL = 4   #壁を置く

class RandomAI:
    """ランダムに1マス選んで移動"""
    def __init__(self):
        self.mode = 0   #目的を持たないので 0
    def choose_action(self):
        keys = []
        for key, (dx, dy) in data.DIRECTIONS.items():
            x, y = wrap(data.player.x + dx, data.player.y + dy)
            cell = data.floor.cells[y][x]
            #player_move が受け付ける方向だけ候補にする
            if (cell.is_wall or not cell.visited or (x, y) == data.floor.goal
                    or data.player.wall_stock > 0):
                keys.append(key)
        return random.choice(keys), None

class SearchState:
    """探索の1マス分の状態（仮の盤面）"""
    def __init__(self, px, py, enemy_indices, enemy_steps, walls, crumbled, wall_stock, turn=0, prev=None, move=None):
        self.px = px
        self.py = py
        self.enemy_indices = enemy_indices  #仮の敵のレーン番号
        self.enemy_steps = enemy_steps      #回る向き
        self.walls = walls                  #壁のマス
        self.crumbled = crumbled            #崩れた床
        self.wall_stock = wall_stock
        self.turn = turn
        self.prev = prev                    #どの状態から来たか
        self.move = move                    #ここに来たときの入力キー

    def key(self):
        """seen_statsに入れるための値"""
        return (self.px, self.py, tuple(self.enemy_indices), self.wall_stock, self.walls, self.crumbled)

class BackRoomAI:
    MAX_SEARCH_TURNS = 30   #探索するターン数の上限
    MAX_STATES = 20000      #調べる状態の数の上限
    WAIT_TURNS = 8          #何ターン時間稼ぎできるかを調べる上限

    def __init__(self):
        self.mode = MODE_KEY
        self.target = None
        self.path = []
        self.key_pos = None
        self.goal_pos = None
        self.current_level = 0

    # 画面の情報を読む ------------------------------
    def update_memory(self):
        if data.floor.level != self.current_level:
            self.current_level = data.floor.level
            self.path = []
            self.target = None
        self.goal_pos = data.floor.goal
        self.key_pos = None
        for y in range(data.MAP_SIZE):
            for x in range(data.MAP_SIZE):
                if data.floor.cells[y][x].has_key:
                    self.key_pos = (x, y)

    def choose_mode(self):
        if data.player.has_key:
            self.mode = MODE_GOAL
            self.target = self.goal_pos
        else:
            self.mode = MODE_KEY
            self.target = self.key_pos

    # 仮の盤面 -------------------------------------
    def initial_state(self):
        walls = set()
        crumbled = set()
        for y in range(data.MAP_SIZE):
            for x in range(data.MAP_SIZE):
                cell = data.floor.cells[y][x]
                if cell.is_wall:
                    walls.add((x, y))
                elif cell.visited and (x, y) != data.floor.goal:
                    crumbled.add((x, y))
        return SearchState(
            data.player.x, data.player.y,
            [e.lane_index for e in data.floor.enemies],
            [e.step for e in data.floor.enemies],
            frozenset(walls), frozenset(crumbled), data.player.wall_stock
        )

    def is_found(self, state):
        """仮の敵のどれかに見つかるなら True（enemy.is_seen と同じ判定）"""
        for index in state.enemy_indices:
            ex, ey = data.LANE[index]
            if ex == state.px:
                step = 1 if ey < state.py else -1
                if all((ex, y) not in state.walls for y in range(ey + step, state.py, step)):
                    return True
            elif ey == state.py:
                step = 1 if ex < state.px else -1
                if all((x, ey) not in state.walls for x in range(ex + step, state.px, step)):
                    return True
        return False

    def next_lane_index(self, index, step, walls):
        """enemy.next_lane_index と同じ計算を仮の盤面で行う"""
        n = len(data.LANE)
        nxt = (index + step) % n
        for _ in range(n):
            if data.LANE[nxt] not in walls:
                break
            nxt = (nxt + step) % n
        return nxt

    def move_virtual_enemies(self, state):
        """仮の敵を1体ずつ動かし、見つかったら True"""
        for i in range(len(state.enemy_indices)):
            state.enemy_indices[i] = self.next_lane_index(
                state.enemy_indices[i], state.enemy_steps[i], state.walls)
            if self.is_found(state):
                return True
        return False

    def next_state(self, state, key, target=None):
        """仮の盤面で1手進めた状態を返す（見つかる手・進めない手なら None）"""
        dx, dy = data.DIRECTIONS[key]
        nx, ny = wrap(state.px + dx, state.py + dy)
        walls, crumbled, stock = state.walls, state.crumbled, state.wall_stock

        if (nx, ny) in walls:           #壁：壊して進む
            walls = walls - {(nx, ny)}
            stock += 1
        elif (nx, ny) in crumbled:      #崩れた床：やめる
            return None

        old = (state.px, state.py)
        if old != data.floor.goal:      #歩いたマスは崩れる（ゴールは除く）
            crumbled = crumbled | {old}

        new = SearchState(nx, ny, list(state.enemy_indices), state.enemy_steps,
                          walls, crumbled, stock, state.turn + 1, state, key)

        if self.is_found(new):          #プレイヤーが動いた直後の判定
            return None
        #鍵を持ってゴールに着いたら、敵が動く前に次の階へ進む
        if self.mode == MODE_GOAL and (nx, ny) == target:
            return new
        if self.move_virtual_enemies(new):
            return None
        return new

    # 探索 ------------------------------------
    def bfs_search(self, target):
        """見つからずにtargetへ着く最短経路を返す。なければNone"""
        start = self.initial_state()
        queue = deque([start])
        seen_states = {start.key()}

        while queue and len(seen_states) < self.MAX_STATES:
            state = queue.popleft()
            if state.turn >= self.MAX_SEARCH_TURNS:
                continue
            for key in data.DIRECTIONS:
                new = self.next_state(state, key, target)
                if new is None:
                    continue
                if (new.px, new.py) == target:
                    return self.make_path(new)
                k = new.key()
                if k in seen_states:
                    continue
                seen_states.add(k)
                queue.append(new)
        return None

    def make_path(self, state):
        """prev をたどって入力キーのリストにする"""
        path = []
        while state.prev is not None:
            path.append(state.move)
            state = state.prev
        path.reverse()
        return path

    def survival_turns(self, key):
        """key の方向へ動いたあと、何ターン見つからずにいられるか（目的3）"""
        first = self.next_state(self.initial_state(), key)
        if first is None:
            return -1
        best = 1
        queue = deque([first])
        seen_states = {first.key()}
        while queue and len(seen_states) < self.MAX_STATES:
            state = queue.popleft()
            best = max(best, state.turn)
            if state.turn >= self.WAIT_TURNS:
                return state.turn
            for k in data.DIRECTIONS:
                new = self.next_state(state, k)
                if new is not None and new.key() not in seen_states:
                    seen_states.add(new.key())
                    queue.append(new)
        return best

    def choose_wall_direction(self):
        """仮に壁を置いて敵を動かし、見つからない向きを返す（目的4）"""
        if data.player.wall_stock <= 0:
            return None
        start = self.initial_state()
        for key, pos in placeable_directions().items():
            test = SearchState(start.px, start.py, list(start.enemy_indices),
                               start.enemy_steps, start.walls | {pos},
                               start.crumbled - {pos}, start.wall_stock - 1)
            if not self.is_found(test) and not self.move_virtual_enemies(test):
                return key
        return None

    def closest_direction(self):
        """実際に動ける方向のうち、目的地に一番近い方向（最後の手段）"""
        def distance(x, y):
            size = data.MAP_SIZE
            dx = abs(x - self.target[0])
            dy = abs(y - self.target[1])
            return min(dx, size - dx) + min(dy, size - dy)   #ワープ込みの距離

        best_key, best_dist = None, None
        for key, (dx, dy) in data.DIRECTIONS.items():
            x, y = wrap(data.player.x + dx, data.player.y + dy)
            cell = data.floor.cells[y][x]
            #player_move が受け付ける方向だけ選ぶ（受け付けないと同じ入力を繰り返す）
            ok = (cell.is_wall or not cell.visited or (x, y) == data.floor.goal
                  or data.player.wall_stock > 0)
            if ok and (best_dist is None or distance(x, y) < best_dist):
                best_key, best_dist = key, distance(x, y)
        return best_key

    # 最終的な入力 -------------------------------------
    def choose_action(self):
        """(移動キー, None) か ("c", 壁を置く方向) を返す"""
        self.update_memory()
        self.choose_mode()

        #目的1・2：見つからずに着ける経路があれば最初の1歩
        self.path = self.bfs_search(self.target)
        if self.path:
            return self.path[0], None

        #目的3：見つからずに動ける隣のマスがあれば、一番長く粘れる方向へ
        scores = {k: self.survival_turns(k) for k in data.DIRECTIONS}
        best = max(scores, key=scores.get)
        if scores[best] > 0:
            self.mode = MODE_WAIT
            return best, None

        #目的4：壁を置く。置けなければ目的地に一番近い方向へ
        self.mode = MODE_WALL
        wall_key = self.choose_wall_direction()
        if wall_key is not None:
            return "c", wall_key
        return self.closest_direction(), None
