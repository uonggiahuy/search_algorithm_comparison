"""
Thuật toán UCS (Uniform Cost Search)
Tìm kiếm theo chi phí đồng nhất
"""
from queue import PriorityQueue
import time
import psutil
import os
from .utils import reconstruct_path


def ucs_algorithm(draw, grid, start, end):
    start_time = time.time()
    process = psutil.Process(os.getpid())
    start_memory = process.memory_info().rss / 1024 / 1024

    count = 0
    nodes_explored = 0
    open_set = PriorityQueue()
    open_set.put((0, count, start))
    came_from = {}
    cost = {spot: float("inf") for row in grid for spot in row}
    cost[start] = 0
    open_set_hash = {start}

    while not open_set.empty():
        current = open_set.get()[2]
        open_set_hash.remove(current)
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
            step_cost = 5 if neighbor.is_mud() else 1
            temp_cost = cost[current] + step_cost
            if temp_cost < cost[neighbor]:
                came_from[neighbor] = current
                cost[neighbor] = temp_cost
                if neighbor not in open_set_hash:
                    count += 1
                    open_set.put((cost[neighbor], count, neighbor))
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
