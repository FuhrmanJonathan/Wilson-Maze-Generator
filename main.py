import random
import time
import tkinter as tk

# CONSTANTS
ADJACENT_OFFSETS = [(0, -1), (1, 0), (0, 1), (-1, 0)]
WALL_OFFSETS = {(1, 0): [1, 6], (-1, 0): [6, 1], (0, 1): [3, 4], (0, -1): [4, 3]}

# GENERATION DATA
CELL_SIZE = 10
WALL_SIZE = CELL_SIZE // 3
SCREEN_X_SIZE, SCREEN_Y_SIZE = 500, 500
ROWS, COLUMNS = SCREEN_X_SIZE // CELL_SIZE, SCREEN_Y_SIZE // CELL_SIZE
DELAY = 0.1
BODY_COLOR = "black"
SOLUTION_COLOR = "green2"
SEED = random.randint(0,1000000000000)
START_TIME = time.time()

# CANVAS
window = tk.Tk()
canvas = tk.Canvas(window, width=SCREEN_X_SIZE, height=SCREEN_Y_SIZE)
canvas.pack()

random.seed(SEED)


class Cell:
    def __init__(self, column, row):
        self.grid = []
        self.is_path = 0
        self.color = "white"
        self.center_row = (row + 0.5) * CELL_SIZE
        self.center_column = (column + 0.5) * CELL_SIZE

        for i in range(-1, 2):
            for j in range(-1, 2):
                if not (i == 0 and j == 0):
                    self.create_wall(i, j)

    def fill_center(self, color):
        if color != "":
            wall_x1 = self.center_row + WALL_SIZE / 2
            wall_y1 = self.center_column + WALL_SIZE / 2
            wall_x2 = self.center_row - WALL_SIZE / 2
            wall_y2 = self.center_column - WALL_SIZE / 2

            canvas.create_rectangle(wall_x1, wall_y1, wall_x2, wall_y2, fill=color, outline=color)

    def create_wall(self, i, j):
        wall_x1 = self.center_row + (i - 0.5) * WALL_SIZE
        wall_y1 = self.center_column + (j - 0.5) * WALL_SIZE
        wall_x2 = self.center_row + (i + 0.5) * WALL_SIZE
        wall_y2 = self.center_column + (j + 0.5) * WALL_SIZE

        rectangle = canvas.create_rectangle(wall_x1, wall_y1, wall_x2, wall_y2, fill=self.color, outline=self.color)
        wall = [(wall_x1, wall_y1, wall_x2, wall_y2), True, rectangle]
        self.grid.append(wall)

    def del_wall(self, i):
        canvas.delete(self.grid[i][2])
        self.grid[i][1] = False

    def update_color(self, color):
        self.color = color
        for wall in self.grid:
            if wall[1]:
                canvas.delete(wall[2])
                wall[2] = canvas.create_rectangle(*wall[0], fill=color, outline=color)

    def reset(self):
        for wall in self.grid:
            wall[1] = True
        self.is_path = 0
        self.update_color("white")


def check_wall_in_direction(row, column, n_row, n_column):
    offset = (row - n_row, column - n_column)
    if offset in WALL_OFFSETS:
        direction = WALL_OFFSETS[offset]
        if body[row][column].grid[direction[0]][1] == False and body[n_row][n_column].grid[direction[1]][1] == False:
            return True


def del_wall_in_direction(row, column, n_row, n_column):
    offset = (row - n_row, column - n_column)
    if offset in WALL_OFFSETS:
        direction = WALL_OFFSETS[offset]
        body[row][column].del_wall(direction[0])
        body[n_row][n_column].del_wall(direction[1])


def check_neighbors(row, column):
    neighbors = []
    for offset in ADJACENT_OFFSETS:
        n_row, n_column = row + offset[0], column + offset[1]
        if 0 <= n_row < ROWS and 0 <= n_column < COLUMNS:
            neighbors.append((n_row, n_column))
    return neighbors


def apply_to_path(path, func):
    for k in path:
        func(body[k[0]][k[1]])


def random_off_path():
    return off_path if len(off_path) > 0 else False

def refresh_path():
    if len(path) > 1:
        k = path[-1]
        del_wall_in_direction(path[-2][0], path[-2][1], k[0], k[1])
        body[k[0]][k[1]].update_color(BODY_COLOR)
        if body[k[0]][k[1]].is_path == 0:
            off_remove((k[0], k[1]))
        body[k[0]][k[1]].is_path = 2
        if len(path) > 1:
            body[path[-2][0]][path[-2][1]].update_color(BODY_COLOR)

def solve():
    def get_solution(direction_increment):
        solution = [(0,0)]
        direction = 1
        while solution[-1] != (ROWS - 1, COLUMNS - 1):
            row, column = solution[-1][0], solution[-1][1]

            next_direction = (direction + direction_increment * 3) % 4
            n_row, n_column = row + ADJACENT_OFFSETS[next_direction][0], column + ADJACENT_OFFSETS[next_direction][1]
            if 0 <= n_row < ROWS and 0 <= n_column < COLUMNS and check_wall_in_direction(row, column, n_row, n_column):
                solution.append((n_row, n_column))
                direction = next_direction
            else:
                n_row, n_column = row + ADJACENT_OFFSETS[direction][0], column + ADJACENT_OFFSETS[direction][1]
                if 0 <= n_row < ROWS and 0 <= n_column < COLUMNS and check_wall_in_direction(row, column, n_row, n_column):
                    solution.append((n_row, n_column))
                else:
                    direction = (direction + direction_increment) % 4
        return solution

    solution_right = get_solution(1)
    solution_left = get_solution(-1)
    return list(filter(lambda x: x in solution_left, solution_right))

def off_init():
    off_path.clear()
    off_pos.clear()
    for r in range(ROWS):
        for c in range(COLUMNS):
            off_pos[(r, c)] = len(off_path)
            off_path.append((r, c))

def off_remove(rc):
    i = off_pos.get(rc)
    if i is None:
        return
    j = len(off_path) - 1
    if i != j:
        last = off_path[j]
        off_path[i] = last
        off_pos[last] = i
    off_path.pop()
    del off_pos[rc]

def off_add(rc):
    if rc in off_pos:
        return
    off_pos[rc] = len(off_path)
    off_path.append(rc)

def generate():
    global body
    global path

    body = [[Cell(column, row) for column in range(COLUMNS)] for row in range(ROWS)]
    off_init()
    rand_cell = body[random.randint(ROWS//5, ROWS - ROWS//5)][random.randint(COLUMNS//5, COLUMNS - COLUMNS//5)]
    rand_cell.is_path = 1
    rand_cell.update_color(BODY_COLOR)
    off_remove((int(rand_cell.center_row // CELL_SIZE), int(rand_cell.center_column // CELL_SIZE)))
    start_candidates = random_off_path()
    path = [random.choice(start_candidates)] if start_candidates else []

    steps = 0
    while len(path) > 0 and random_off_path() != False:
        refresh_path()
        steps += 1
        if steps % 200 == 0:
            canvas.update()
        row, column = path[-1]
        neighbors = check_neighbors(row, column)
        if neighbors:
            if len(path) >= 2 and path[-2] in neighbors: neighbors.remove(path[-2])
            if len(path) >= 2 and path[0] in neighbors: neighbors.remove(path[0])

            if len(neighbors) == 0:
                apply_to_path(path, lambda cell: cell.reset())
                for r, c in path:
                    off_add((r, c))
                start_candidates = random_off_path()
                path = [random.choice(start_candidates)] if start_candidates else []
                continue
            n_row, n_column = random.choice(neighbors)
            cell = body[n_row][n_column]
            path.append((n_row, n_column))

            if cell.is_path == 2:
                for i in range(1, len(path)):
                    k = path[i]
                    if n_row == k[0] and n_column == k[1]:
                        apply_to_path(path[i:], lambda cell: cell.reset())
                        for r, c in path[i:]:
                            off_add((r, c))
                        path = path[:i]
                        body[path[-1][0]][path[-1][1]].reset()
                        off_add((path[-1][0], path[-1][1]))
                        break
            elif cell.is_path == 1:
                refresh_path()
                def update(cell):
                    cell.is_path = 1
                apply_to_path(path, update)
                for r, c in path:
                    off_remove((r, c))
                start_candidates = random_off_path()
                if start_candidates:
                    path = [random.choice(start_candidates)]
    for row in range(ROWS):
        for column in range(COLUMNS):
            cell = body[row][column]
            is_hole = len(list(i for i in [1, 3, 4, 6] if cell.grid[i][1] == False)) == 0
            if is_hole:
                n_row, n_column = random.choice(check_neighbors(row, column))
                del_wall_in_direction(row, column, n_row, n_column)

    canvas.update()

    solution = solve()
    print(solution)
    apply_to_path(solution, lambda cell: cell.fill_center(SOLUTION_COLOR))
    print("Finished generating in " + str((time.time() - START_TIME) * 100 // 1 / 100) + " seconds!")
    print("Total cells generated: " + str(ROWS * COLUMNS))
    print("Generation Seed: " + str(SEED))
    print("Dimensions:")
    print("  Screen Size (X, Y): " + str(SCREEN_X_SIZE) + ", " + str(SCREEN_Y_SIZE))
    print("  Cell Size:: " + str(CELL_SIZE))


off_path = []
off_pos = {}

generate()

window.mainloop()
