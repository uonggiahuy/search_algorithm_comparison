"""
Thuật toán Greedy Best-First Search
Tìm kiếm tham lam dựa trên heuristic
"""
from queue import PriorityQueue
import time
import psutil
import os
from .utils import h, reconstruct_path


def greedy_algorithm(draw, grid, start, end):
    start_time = time.time()
    process = psutil.Process(os.getpid())
    start_memory = process.memory_info().rss / 1024 / 1024

    count = 0
    nodes_explored = 0
    open_set = PriorityQueue()
    open_set.put((0, count, start))
    came_from = {}
    open_set_hash = {start}
    visited = set()  # Thêm visited set để tránh lặp vô hạn
    cost = {start: 0}

    while not open_set.empty():
        current = open_set.get()[2]
        open_set_hash.remove(current)
        
        # Bỏ qua nếu đã thăm
        if current in visited:
            continue
            
        visited.add(current)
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
            if neighbor not in visited and neighbor not in came_from:
                came_from[neighbor] = current
                step_cost = 5 if neighbor.is_mud() else 1
                cost[neighbor] = cost[current] + step_cost
                h_score = h(neighbor.get_pos(), end.get_pos())
                count += 1
                open_set.put((h_score, count, neighbor))
                open_set_hash.add(neighbor)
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
