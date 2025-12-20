import pygame
import os
from multiprocessing import Process, Queue as MPQueue

from search_algorithm import (
    Spot, a_star_algorithm, bfs_algorithm, dfs_algorithm, 
    ucs_algorithm, greedy_algorithm, WHITE, BLACK, GREY, BROWN
)
WINDOW_WIDTH = 400
WINDOW_HEIGHT = 450

def make_grid_from_data(grid_data, rows):
    grid = []
    gap = WINDOW_WIDTH // rows
    
    for i in range(rows):
        grid.append([])
        for j in range(rows):
            spot = Spot(i, j, gap, rows)
            color_code = grid_data[i][j]
            if color_code == 1:  
                spot.make_barrier()
            elif color_code == 2:  
                spot.make_start()
            elif color_code == 3:  
                spot.make_end()
            elif color_code == 4:  
                spot.make_mud()
            grid[i].append(spot)
    
    return grid


def draw_grid_lines(win, rows, width):
    gap = width // rows
    for i in range(rows):
        pygame.draw.line(win, GREY, (0, i * gap), (width, i * gap))
        for j in range(rows):
            pygame.draw.line(win, GREY, (j * gap, 0), (j * gap, width))

def draw(win, grid, rows, width, title, metrics=None):
    win.fill(WHITE)
    for row in grid:
        for spot in row:
            spot.draw(win)
    
    draw_grid_lines(win, rows, width)
    
    font = pygame.font.SysFont('arial', 16, bold=True)
    title_surface = font.render(title, True, BLACK)
    title_rect = title_surface.get_rect(center=(width // 2, width + 10))
    win.blit(title_surface, title_rect)
    
    if metrics:
        small_font = pygame.font.SysFont('arial', 11)
        y_offset = width + 30
        info_texts = [
            f"Thoi gian: {metrics['thoi_gian']:.3f}s | Nut: {metrics['so_nut']}",
            f"Duong di: {metrics['do_dai_duong_di']} | Chi phi: {metrics['chi_phi']}",
            f"Bo nho: {metrics['bo_nho']:.1f}MB"
        ]
        
        for text in info_texts:
            text_surface = small_font.render(text, True, BLACK)
            text_rect = text_surface.get_rect(center=(width // 2, y_offset))
            win.blit(text_surface, text_rect)
            y_offset += 15
    
    pygame.display.update()


def run_algorithm_process(algorithm_name, algorithm_func, grid_data, start_pos, end_pos, rows, position, result_queue):
    os.environ['SDL_VIDEO_WINDOW_POS'] = f"{position[0]},{position[1]}"
    
    pygame.init()
    win = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption(f"{algorithm_name}")
    
    grid = make_grid_from_data(grid_data, rows)
    
    start = None
    end = None
    for row in grid:
        for spot in row:
            spot.update_neighbors(grid)
            if spot.get_pos() == start_pos:
                start = spot
            if spot.get_pos() == end_pos:
                end = spot
    
    def draw_func():
        draw(win, grid, rows, WINDOW_WIDTH, algorithm_name)
    
    success, metrics = algorithm_func(draw_func, grid, start, end)
    
    draw(win, grid, rows, WINDOW_WIDTH, f"{algorithm_name} - DONE", metrics)
    
    result_queue.put((algorithm_name, success, metrics))
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        pygame.time.delay(50)
    
    pygame.quit()


def setup_phase():
    pygame.init()
    
    ROWS = 40
    width = 600
    win = pygame.display.set_mode((width, width))
    pygame.display.set_caption("THIET LAP - Ve ban do")
    
    grid = []
    gap = width // ROWS
    for i in range(ROWS):
        grid.append([])
        for j in range(ROWS):
            spot = Spot(i, j, gap, ROWS)
            grid[i].append(spot)
    
    start = None
    end = None
    
    font = pygame.font.SysFont('arial', 16)
    
    run = True
    while run:
        win.fill(WHITE)
        
        for row in grid:
            for spot in row:
                spot.draw(win)
        
        draw_grid_lines(win, ROWS, width)
        
        # Huong dan
        instructions = [
            "Chuot trai: Ve diem bat dau/ket thuc/chuong ngai vat",
            "Chuot giua/Phim M: Ve bun (cost x5) | Chuot phai: Xoa",
            "Phim C: Xoa toan bo | Phim SPACE: Bat dau so sanh"
        ]
        
        for i, text in enumerate(instructions):
            text_surface = font.render(text, True, BLACK)
            pygame.draw.rect(win, WHITE, (5, 5 + i*20, 400, 18))
            win.blit(text_surface, (10, 5 + i*20))
        
        pygame.display.update()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
                return None

            if pygame.mouse.get_pressed()[0]:  
                pos = pygame.mouse.get_pos()
                col = pos[0] // gap  
                row = pos[1] // gap  
                if 0 <= row < ROWS and 0 <= col < ROWS:
                    spot = grid[row][col]
                    if not start and spot != end:
                        start = spot
                        start.make_start()
                    elif not end and spot != start:
                        end = spot
                        end.make_end()
                    elif spot != end and spot != start:
                        spot.make_barrier()

            elif pygame.mouse.get_pressed()[1]:  # Chuột giữa - vẽ bùn
                pos = pygame.mouse.get_pos()
                col = pos[0] // gap  
                row = pos[1] // gap  
                if 0 <= row < ROWS and 0 <= col < ROWS:
                    spot = grid[row][col]
                    if spot != start and spot != end:
                        spot.make_mud()

            elif pygame.mouse.get_pressed()[2]:  
                pos = pygame.mouse.get_pos()
                col = pos[0] // gap  
                row = pos[1] // gap  
                if 0 <= row < ROWS and 0 <= col < ROWS:
                    spot = grid[row][col]
                    spot.reset()
                    if spot == start:
                        start = None
                    elif spot == end:
                        end = None

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_m:  # Phím M - vẽ bùn
                    pos = pygame.mouse.get_pos()
                    col = pos[0] // gap  
                    row = pos[1] // gap  
                    if 0 <= row < ROWS and 0 <= col < ROWS:
                        spot = grid[row][col]
                        if spot != start and spot != end:
                            spot.make_mud()
                
                if event.key == pygame.K_SPACE and start and end:
                    pygame.quit()
                    return grid, start.get_pos(), end.get_pos(), ROWS
                
                if event.key == pygame.K_c:
                    start = None
                    end = None
                    grid = []
                    for i in range(ROWS):
                        grid.append([])
                        for j in range(ROWS):
                            spot = Spot(i, j, gap, ROWS)
                            grid[i].append(spot)
    
    pygame.quit()
    return None


def main():
    result = setup_phase()
    if result is None:
        return
    grid, start_pos, end_pos, rows = result
    grid_data = []
    for row in grid:
        grid_row = []
        for spot in row:
            if spot.is_barrier():
                grid_row.append(1)
            elif spot.is_start():
                grid_row.append(2)
            elif spot.is_end():
                grid_row.append(3)
            elif spot.is_mud():
                grid_row.append(4)
            else:
                grid_row.append(0)
        grid_data.append(grid_row)
    algorithms = [
        ("BFS", bfs_algorithm, (50, 50)),
        ("DFS", dfs_algorithm, (500, 50)),
        ("UCS", ucs_algorithm, (950, 50)),
        ("Greedy", greedy_algorithm, (50, 550)),
        ("A*", a_star_algorithm, (500, 550))
    ]
    
    result_queue = MPQueue()
    
    processes = []
    print("\n" + "="*60)
    print("BAT DAU SO SANH CAC THUAT TOAN SONG SONG")
    print("="*60)
    
    for name, func, pos in algorithms:
        p = Process(target=run_algorithm_process, 
                   args=(name, func, grid_data, start_pos, end_pos, rows, pos, result_queue))
        p.start()
        processes.append(p)
        print(f"Dang chay: {name}")
    
    results = []
    for _ in range(len(algorithms)):
        result = result_queue.get()
        results.append(result)
    
    print("\n" + "="*90)
    print("KET QUA SO SANH CAC THUAT TOAN")
    print("="*90)
    print(f"{'Thuat toan':<15} {'Thoi gian(s)':<13} {'So nut':<10} {'Duong di':<10} {'Chi phi':<10} {'Bo nho(MB)':<12}")
    print("-"*90)
    
    for name, success, metrics in sorted(results, key=lambda x: x[2]['thoi_gian']):
        if success:
            print(f"{name:<15} {metrics['thoi_gian']:<13.4f} {metrics['so_nut']:<10} "
                  f"{metrics['do_dai_duong_di']:<10} {metrics['chi_phi']:<10} {metrics['bo_nho']:<12.2f}")
        else:
            print(f"{name:<15} {'THAT BAI':<13} {metrics['so_nut']:<10} {'-':<10} {'-':<10} {'-':<12}")
    
    print("="*90)
    print("\nDong bat ky cua so nao de thoat tat ca")
    
    for p in processes:
        p.join()

if __name__ == "__main__":
    main()
