import heapq
import random
import sys
import tkinter as tk
from tkinter import ttk


ALGORITHMS = {
    "astar": "A*",
    "dijkstra": "Dijkstra",
    "greedy": "Greedy Best-First",
    "bfs": "BFS 广度优先",
    "dfs": "DFS 深度优先",
}

ALGORITHM_NOTES = {
    "astar": "A*：g + h，通常又快又能找到最短路径。",
    "dijkstra": "Dijkstra：只看已走成本 g，能找到最短路径。",
    "greedy": "Greedy：只看启发式 h，速度快，但不保证最短。",
    "bfs": "BFS：逐层扩散，在无权网格中能找到最短路径。",
    "dfs": "DFS：一路向深处搜索，不保证最短路径。",
}


class PathfindingVisualizer:
    def __init__(self, root):
        self.root = root
        self.root.title("寻路算法可视化")
        self.root.minsize(1040, 700)

        self.size = tk.IntVar(value=24)
        self.speed = tk.IntVar(value=80)
        self.mode = tk.StringVar(value="wall")
        self.algorithm = tk.StringVar(value="astar")

        self.rows = self.size.get()
        self.cols = self.size.get()
        self.cell_size = 24
        self.start = (3, 3)
        self.end = (self.rows - 4, self.cols - 4)

        self.walls = set()
        self.open_set = set()
        self.closed_set = set()
        self.path = set()
        self.search = None
        self.running = False
        self.drag_value = None

        self.colors = {
            "empty": "#1d2b4a",
            "wall": "#0f1629",
            "start": "#41d18a",
            "end": "#ff667a",
            "open": "#2f74ff",
            "closed": "#53628f",
            "path": "#f4d35e",
            "grid": "#0b1020",
            "panel": "#121a2f",
            "text": "#e8eefc",
            "muted": "#98a5c7",
        }

        self.build_ui()
        self.draw_grid()

    def build_ui(self):
        self.root.configure(bg=self.colors["grid"])
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        main = tk.Frame(self.root, bg=self.colors["grid"])
        main.grid(row=0, column=0, sticky="nsew")
        main.columnconfigure(0, weight=1)
        main.rowconfigure(1, weight=1)

        header = tk.Frame(main, bg=self.colors["grid"])
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(18, 8))
        header.columnconfigure(0, weight=1)

        tk.Label(
            header,
            text="寻路算法可视化",
            bg=self.colors["grid"],
            fg=self.colors["text"],
            font=("Microsoft YaHei UI", 22, "bold"),
        ).grid(row=0, column=0, sticky="w")

        tk.Label(
            header,
            text="支持 A*、Dijkstra、Greedy、BFS、DFS；点击或拖动网格设置障碍。",
            bg=self.colors["grid"],
            fg=self.colors["muted"],
            font=("Microsoft YaHei UI", 10),
        ).grid(row=1, column=0, sticky="w", pady=(6, 0))

        body = tk.Frame(main, bg=self.colors["grid"])
        body.grid(row=1, column=0, sticky="nsew", padx=20, pady=14)
        body.columnconfigure(0, weight=1)
        body.rowconfigure(0, weight=1)

        self.canvas = tk.Canvas(
            body,
            width=self.rows * self.cell_size,
            height=self.cols * self.cell_size,
            bg="#0b1020",
            highlightthickness=0,
        )
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.canvas.bind("<Button-1>", self.on_cell_click)
        self.canvas.bind("<B1-Motion>", self.on_cell_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_up)

        panel = tk.Frame(body, bg=self.colors["panel"], padx=16, pady=16)
        panel.grid(row=0, column=1, sticky="ns", padx=(18, 0))

        self.make_algorithm_selector(panel)
        self.make_buttons(panel)
        self.make_mode_selector(panel)
        self.make_sliders(panel)
        self.make_stats(panel)
        self.make_legend(panel)

    def make_algorithm_selector(self, parent):
        section = self.section(parent, "算法")
        self.algorithm_combo = ttk.Combobox(
            section,
            state="readonly",
            values=list(ALGORITHMS.values()),
            width=24,
        )
        self.algorithm_combo.set(ALGORITHMS[self.algorithm.get()])
        self.algorithm_combo.pack(fill="x")
        self.algorithm_combo.bind("<<ComboboxSelected>>", self.on_algorithm_change)

        self.algorithm_note = tk.Label(
            section,
            text=ALGORITHM_NOTES[self.algorithm.get()],
            wraplength=260,
            justify="left",
            bg=self.colors["panel"],
            fg=self.colors["muted"],
            font=("Microsoft YaHei UI", 9),
        )
        self.algorithm_note.pack(anchor="w", pady=(8, 0))

    def make_buttons(self, parent):
        section = self.section(parent, "操作")

        ttk.Button(section, text="开始", command=self.start_search).grid(row=0, column=0, sticky="ew", padx=(0, 8), pady=4)
        ttk.Button(section, text="单步", command=self.step_once).grid(row=0, column=1, sticky="ew", pady=4)
        ttk.Button(section, text="暂停", command=self.pause_search).grid(row=1, column=0, sticky="ew", padx=(0, 8), pady=4)
        ttk.Button(section, text="清除路径", command=self.clear_path).grid(row=1, column=1, sticky="ew", pady=4)
        ttk.Button(section, text="随机障碍", command=self.random_walls).grid(row=2, column=0, sticky="ew", padx=(0, 8), pady=4)
        ttk.Button(section, text="清除障碍", command=self.clear_walls).grid(row=2, column=1, sticky="ew", pady=4)

        section.columnconfigure(0, weight=1)
        section.columnconfigure(1, weight=1)

    def make_mode_selector(self, parent):
        section = self.section(parent, "编辑模式")

        options = [
            ("画墙", "wall"),
            ("擦除", "erase"),
            ("设置起点", "start"),
            ("设置终点", "end"),
        ]

        for index, (text, value) in enumerate(options):
            button = ttk.Radiobutton(section, text=text, value=value, variable=self.mode)
            button.grid(row=index // 2, column=index % 2, sticky="w", padx=(0, 14), pady=5)

    def make_sliders(self, parent):
        section = self.section(parent, "参数")

        tk.Label(section, text="网格大小", bg=self.colors["panel"], fg=self.colors["text"]).pack(anchor="w")
        ttk.Scale(section, from_=12, to=36, orient="horizontal", variable=self.size, command=self.on_size_change).pack(fill="x", pady=(5, 12))

        tk.Label(section, text="速度", bg=self.colors["panel"], fg=self.colors["text"]).pack(anchor="w")
        ttk.Scale(section, from_=20, to=350, orient="horizontal", variable=self.speed).pack(fill="x", pady=(5, 0))

    def make_stats(self, parent):
        section = self.section(parent, "状态")

        self.open_label = self.stat(section, "Open", 0, 0)
        self.closed_label = self.stat(section, "Closed", 0, 1)
        self.priority_label = self.stat(section, "当前优先级", 1, 0)
        self.path_label = self.stat(section, "路径长度", 1, 1)

        self.status_label = tk.Label(
            section,
            text="等待开始。",
            wraplength=260,
            justify="left",
            bg=self.colors["panel"],
            fg=self.colors["muted"],
            font=("Microsoft YaHei UI", 10),
        )
        self.status_label.grid(row=2, column=0, columnspan=2, sticky="w", pady=(12, 0))

    def make_legend(self, parent):
        section = self.section(parent, "颜色")

        items = [
            ("起点", "start"),
            ("终点", "end"),
            ("Open 待检查", "open"),
            ("Closed 已检查", "closed"),
            ("最终路径", "path"),
            ("障碍", "wall"),
        ]

        for index, (label, color_key) in enumerate(items):
            row = tk.Frame(section, bg=self.colors["panel"])
            row.grid(row=index, column=0, sticky="w", pady=3)
            tk.Label(row, width=2, height=1, bg=self.colors[color_key]).pack(side="left")
            tk.Label(row, text=label, bg=self.colors["panel"], fg=self.colors["text"]).pack(side="left", padx=8)

    def section(self, parent, title):
        frame = tk.Frame(parent, bg=self.colors["panel"])
        frame.pack(fill="x", pady=(0, 14))
        tk.Label(
            frame,
            text=title,
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Microsoft YaHei UI", 12, "bold"),
        ).pack(anchor="w", pady=(0, 8))
        content = tk.Frame(frame, bg=self.colors["panel"])
        content.pack(fill="x")
        return content

    def stat(self, parent, name, row, col):
        frame = tk.Frame(parent, bg="#17213c", padx=10, pady=8)
        frame.grid(row=row, column=col, sticky="ew", padx=(0 if col == 0 else 8, 0), pady=4)
        parent.columnconfigure(col, weight=1)

        tk.Label(frame, text=name, bg="#17213c", fg=self.colors["muted"], font=("Microsoft YaHei UI", 9)).pack(anchor="w")
        value = tk.Label(frame, text="0", bg="#17213c", fg=self.colors["text"], font=("Microsoft YaHei UI", 16, "bold"))
        value.pack(anchor="w")
        return value

    def draw_grid(self):
        self.canvas.delete("all")
        self.canvas.configure(width=self.cols * self.cell_size, height=self.rows * self.cell_size)

        for row in range(self.rows):
            for col in range(self.cols):
                x1 = col * self.cell_size
                y1 = row * self.cell_size
                x2 = x1 + self.cell_size - 2
                y2 = y1 + self.cell_size - 2
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=self.cell_color(row, col), outline="")

        self.update_stats()

    def cell_color(self, row, col):
        cell = (row, col)
        if cell == self.start:
            return self.colors["start"]
        if cell == self.end:
            return self.colors["end"]
        if cell in self.path:
            return self.colors["path"]
        if cell in self.walls:
            return self.colors["wall"]
        if cell in self.closed_set:
            return self.colors["closed"]
        if cell in self.open_set:
            return self.colors["open"]
        return self.colors["empty"]

    def canvas_to_cell(self, event):
        row = event.y // self.cell_size
        col = event.x // self.cell_size
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return row, col
        return None

    def on_cell_click(self, event):
        cell = self.canvas_to_cell(event)
        if cell is None or self.running:
            return

        self.drag_value = None
        self.edit_cell(cell)

    def on_cell_drag(self, event):
        cell = self.canvas_to_cell(event)
        if cell is None or self.running:
            return
        if self.mode.get() not in {"wall", "erase"}:
            return
        self.edit_cell(cell, dragging=True)

    def on_mouse_up(self, _event):
        self.drag_value = None

    def edit_cell(self, cell, dragging=False):
        mode = self.mode.get()

        if mode == "wall":
            if cell in {self.start, self.end}:
                return
            if self.drag_value is None:
                self.drag_value = cell not in self.walls
            if self.drag_value:
                self.walls.add(cell)
            else:
                self.walls.discard(cell)
        elif mode == "erase":
            self.walls.discard(cell)
        elif mode == "start" and not dragging:
            self.start = cell
            self.walls.discard(cell)
        elif mode == "end" and not dragging:
            self.end = cell
            self.walls.discard(cell)

        self.clear_path(redraw=False)
        self.draw_grid()

    def on_algorithm_change(self, _event):
        selected_name = self.algorithm_combo.get()
        for key, name in ALGORITHMS.items():
            if name == selected_name:
                self.algorithm.set(key)
                break
        self.clear_path(redraw=False)
        self.algorithm_note.config(text=ALGORITHM_NOTES[self.algorithm.get()])
        self.status_label.config(text=f"已选择 {ALGORITHMS[self.algorithm.get()]}。")
        self.draw_grid()

    def on_size_change(self, _value):
        new_size = int(round(self.size.get()))
        if new_size == self.rows:
            return

        self.pause_search()
        self.rows = new_size
        self.cols = new_size
        self.start = (min(3, self.rows - 1), min(3, self.cols - 1))
        self.end = (max(0, self.rows - 4), max(0, self.cols - 4))
        self.walls.clear()
        self.clear_path(redraw=False)
        self.draw_grid()

    def clear_path(self, redraw=True):
        self.open_set.clear()
        self.closed_set.clear()
        self.path.clear()
        self.search = None
        self.running = False
        self.status_label.config(text="路径已清除。")
        if redraw:
            self.draw_grid()

    def clear_walls(self):
        self.pause_search()
        self.walls.clear()
        self.clear_path()

    def random_walls(self):
        self.pause_search()
        self.walls.clear()
        for row in range(self.rows):
            for col in range(self.cols):
                cell = (row, col)
                if cell not in {self.start, self.end} and random.random() < 0.24:
                    self.walls.add(cell)
        self.clear_path()

    def heuristic(self, a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def get_neighbors(self, cell):
        row, col = cell
        for next_cell in ((row + 1, col), (row, col + 1), (row - 1, col), (row, col - 1)):
            next_row, next_col = next_cell
            if 0 <= next_row < self.rows and 0 <= next_col < self.cols and next_cell not in self.walls:
                yield next_cell

    def priority_for(self, algorithm, g_score, order, cell):
        h_score = self.heuristic(cell, self.end)
        if algorithm == "astar":
            return g_score + h_score
        if algorithm == "dijkstra":
            return g_score
        if algorithm == "greedy":
            return h_score
        if algorithm == "bfs":
            return g_score
        if algorithm == "dfs":
            return -order
        return g_score + h_score

    def create_search(self):
        algorithm = self.algorithm.get()
        first_priority = self.priority_for(algorithm, 0, 0, self.start)
        return {
            "algorithm": algorithm,
            "counter": 0,
            "heap": [(first_priority, 0, self.start)],
            "open": {self.start},
            "closed": set(),
            "came_from": {},
            "g": {self.start: 0},
            "current_priority": first_priority,
            "finished": False,
        }

    def step_search(self):
        if self.search is None:
            self.search = self.create_search()

        search = self.search
        if search["finished"]:
            return

        heap = search["heap"]
        while heap:
            current_priority, _counter, current = heapq.heappop(heap)
            if current not in search["closed"]:
                break
        else:
            search["finished"] = True
            self.running = False
            self.status_label.config(text=f"{ALGORITHMS[search['algorithm']]} 没有找到路径。")
            self.draw_grid()
            return

        search["open"].discard(current)
        search["closed"].add(current)
        search["current_priority"] = current_priority

        if current == self.end:
            search["finished"] = True
            self.running = False
            self.path = self.reconstruct_path(search["came_from"], current)
            self.status_label.config(text=f"{ALGORITHMS[search['algorithm']]} 已找到路径。")
            self.sync_visual_sets()
            self.draw_grid()
            return

        for neighbor in self.get_neighbors(current):
            if neighbor in search["closed"]:
                continue

            tentative_g = search["g"][current] + 1
            is_new = neighbor not in search["g"]
            is_better = tentative_g < search["g"].get(neighbor, float("inf"))

            if not (is_new or is_better):
                continue

            search["came_from"][neighbor] = current
            search["g"][neighbor] = tentative_g
            search["counter"] += 1
            priority = self.priority_for(search["algorithm"], tentative_g, search["counter"], neighbor)
            heapq.heappush(heap, (priority, search["counter"], neighbor))
            search["open"].add(neighbor)

        self.status_label.config(
            text=f"{ALGORITHMS[search['algorithm']]} 搜索中，当前优先级 = {search['current_priority']}"
        )
        self.sync_visual_sets()
        self.draw_grid()

    def sync_visual_sets(self):
        if not self.search:
            return
        self.open_set = set(self.search["open"])
        self.closed_set = set(self.search["closed"])

    def reconstruct_path(self, came_from, current):
        path = {current}
        while current in came_from:
            current = came_from[current]
            path.add(current)
        return path

    def start_search(self):
        if self.search and self.search["finished"]:
            self.clear_path(redraw=False)

        self.running = True
        self.status_label.config(text=f"{ALGORITHMS[self.algorithm.get()]} 正在搜索...")
        self.run_loop()

    def run_loop(self):
        if not self.running:
            return
        self.step_search()
        if self.running:
            self.root.after(int(self.speed.get()), self.run_loop)

    def step_once(self):
        self.pause_search()
        self.step_search()

    def pause_search(self):
        self.running = False

    def update_stats(self):
        current_priority = 0
        if self.search:
            current_priority = self.search["current_priority"]

        self.open_label.config(text=str(len(self.open_set)))
        self.closed_label.config(text=str(len(self.closed_set)))
        self.priority_label.config(text=str(current_priority))
        self.path_label.config(text=str(max(0, len(self.path) - 1)))


def find_path(rows, cols, start, end, walls, algorithm="astar"):
    def heuristic(cell):
        return abs(cell[0] - end[0]) + abs(cell[1] - end[1])

    def priority_for(g_score, order, cell):
        if algorithm == "astar":
            return g_score + heuristic(cell)
        if algorithm == "dijkstra":
            return g_score
        if algorithm == "greedy":
            return heuristic(cell)
        if algorithm == "bfs":
            return g_score
        if algorithm == "dfs":
            return -order
        raise ValueError(f"Unknown algorithm: {algorithm}")

    heap = [(priority_for(0, 0, start), 0, start)]
    came_from = {}
    g_score = {start: 0}
    closed = set()
    counter = 0

    while heap:
        _priority, _counter, current = heapq.heappop(heap)
        if current in closed:
            continue
        if current == end:
            path = [current]
            while current in came_from:
                current = came_from[current]
                path.append(current)
            return list(reversed(path))

        closed.add(current)
        row, col = current
        for neighbor in ((row + 1, col), (row, col + 1), (row - 1, col), (row, col - 1)):
            n_row, n_col = neighbor
            if not (0 <= n_row < rows and 0 <= n_col < cols):
                continue
            if neighbor in walls or neighbor in closed:
                continue

            tentative_g = g_score[current] + 1
            if tentative_g >= g_score.get(neighbor, float("inf")):
                continue

            came_from[neighbor] = current
            g_score[neighbor] = tentative_g
            counter += 1
            heapq.heappush(heap, (priority_for(tentative_g, counter, neighbor), counter, neighbor))

    return []


def run_self_test():
    rows = 8
    cols = 8
    start = (0, 0)
    end = (7, 7)
    walls = {(1, 0), (1, 1), (1, 2), (1, 3), (3, 4), (4, 4), (5, 4)}

    for algorithm in ALGORITHMS:
        path = find_path(rows, cols, start, end, walls, algorithm)
        if not path:
            raise AssertionError(f"{algorithm} did not find a path in the self-test map.")
        if path[0] != start or path[-1] != end:
            raise AssertionError(f"{algorithm} path endpoints are wrong.")
        if any(cell in walls for cell in path):
            raise AssertionError(f"{algorithm} path crosses a wall.")
        print(f"{ALGORITHMS[algorithm]} self-test passed: path length = {len(path) - 1}")


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        run_self_test()
    else:
        app_root = tk.Tk()
        PathfindingVisualizer(app_root)
        app_root.mainloop()
