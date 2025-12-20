"""
Thuật toán BFS (Breadth-First Search)
Tìm kiếm theo chiều rộng
"""
from queue import Queue
import time
import psutil
import os
from .utils import reconstruct_path


def bfs_algorithm(draw, grid, start, end):
    start_time = time.time()
    process = psutil.Process(os.getpid())
    start_memory = process.memory_info().rss / 1024 / 1024

    nodes_explored = 0
    queue = Queue()
    queue.put(start)
    came_from = {}
    visited = {start}
    cost = {start: 0}

    while not queue.empty():
        current = queue.get()
        nodes_explored += 1

        if current == end:
            path_length = reconstruct_path(came_from, end, draw)
            end.make_end()
            return True, {
                'thoi_gian': time.time() - start_time,
                'so_nut': nodes_explored,
                'do_dai_duong_di': path_length,
                'chi_phi': cost[end],
                'bo_nho': process.memory_info().rss / 1024 / 1024 - start_memory
            }

        for neighbor in current.neighbors:
            if neighbor not in visited:
                came_from[neighbor] = current
                visited.add(neighbor)
                step_cost = 5 if neighbor.is_mud() else 1
                cost[neighbor] = cost[current] + step_cost
                queue.put(neighbor)
                neighbor.make_open()

        draw()
        if current != start:
            current.make_closed()

    return False, {
        'thoi_gian': time.time() - start_time,
        'so_nut': nodes_explored,
        'do_dai_duong_di': 0,
        'chi_phi': 0,
        'bo_nho': 0
    }
