# Pathfinding Visualizer

一个用 Python `tkinter` 编写的寻路算法可视化工具。

## 支持算法

- A*
- Dijkstra
- Greedy Best-First Search
- BFS 广度优先搜索
- DFS 深度优先搜索

说明：

- A*、Dijkstra、BFS 在当前无权网格中可以找到最短路径。
- Greedy Best-First Search 通常搜索速度快，但不保证最短路径。
- DFS 会优先向深处探索，也不保证最短路径。

## 功能

- 在界面上切换寻路算法
- 设置起点和终点
- 点击或拖动绘制障碍
- 随机生成障碍
- 单步执行搜索
- 连续播放搜索过程
- 用颜色显示 Open、Closed 和最终路径

## 环境要求

- Python 3.10 或更高版本
- 无第三方依赖

Windows 自带的 Python 通常已经包含 `tkinter`。如果在 Linux 上运行，可能需要安装 `python3-tk`。

## 一键运行

Windows 双击：

```text
run.bat
```

或在 PowerShell 中运行：

```powershell
.\run.ps1
```

也可以直接运行：

```bash
python astar_visualizer.py
```

## 自测

```bash
python astar_visualizer.py --self-test
```

Windows 双击：

```text
test.bat
```

看到每种算法都输出 `self-test passed`，即表示自测通过。

## 文件说明

```text
astar_visualizer.py  主程序，包含界面和寻路算法
run.bat              Windows 一键运行脚本
run.ps1              PowerShell 运行脚本
test.bat             Windows 自测脚本
requirements.txt     依赖说明，本项目无需第三方依赖
.gitignore           Git 忽略规则
```

## Git 上传建议

上传前可以检查：

```bash
python astar_visualizer.py --self-test
git status
```

如果 Git 提示 `dubious ownership`，可以在当前机器执行一次：

```bash
git config --global --add safe.directory D:/codex
```

