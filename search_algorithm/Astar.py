"""
Thuật toán A* (A-Star)
Kết hợp giữa UCS và Greedy Best-First Search
"""
from queue import PriorityQueue
import time
import psutil
import os
from .utils import h, reconstruct_path

def a_star_algorithm(draw, grid, start, end):
    start_time = time.time()
    process = psutil.Process(os.getpid())
    start_memory = process.memory_info().rss / 1024 / 1024

    count = 0
    nodes_explored = 0
    open_set = PriorityQueue()
    open_set.put((0, count, start))
    came_from = {}
    
    # g_score: chi phí từ start đến node hiện tại
    g_score = {spot: float("inf") for row in grid for spot in row}
    g_score[start] = 0
    
    # f_score: g_score + heuristic (ước lượng từ node đến end)
    f_score = {spot: float("inf") for row in grid for spot in row}
    f_score[start] = h(start.get_pos(), end.get_pos())
    
    open_set_hash = {start}

    while not open_set.empty():
        current = open_set.get()[2]
        open_set_hash.remove(current)
        nodes_explored += 1

        if current == end:
            path_length = reconstruct_path(came_from, end, draw)
            end.make_end()
            end_time = time.time()
            return True, {
                'thoi_gian': end_time - start_time,
                'so_nut': nodes_explored,
                'do_dai_duong_di': path_length,
                'chi_phi': g_score[end],
                'bo_nho': process.memory_info().rss / 1024 / 1024 - start_memory
            }

        for neighbor in current.neighbors:
            step_cost = 5 if neighbor.is_mud() else 1
            temp_g_score = g_score[current] + step_cost

            if temp_g_score < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = temp_g_score
                f_score[neighbor] = temp_g_score + h(neighbor.get_pos(), end.get_pos())
                if neighbor not in open_set_hash:
                    count += 1
                    open_set.put((f_score[neighbor], count, neighbor))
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
