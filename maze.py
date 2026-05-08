import OpenGL
OpenGL.ERROR_CHECKING = False

import pygame
import random
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *

# Constants
MAZE_ROWS = 20
MAZE_COLS = 20
WINDOW_SIZE = (700, 700)
FPS = 60

class Maze:
    def __init__(self, rows, cols):
        self.rows = rows
        self.cols = cols
        
        # Core data structures as required:
        # northWall[i][j] is the top wall of cell (i, j)
        # eastWall[i][j] is the right wall of cell (i, j)
        self.northWall = [[1 for _ in range(cols + 1)] for _ in range(rows + 1)]
        self.eastWall = [[1 for _ in range(cols + 1)] for _ in range(rows + 1)]
        
        self.visited = [[False for _ in range(cols + 1)] for _ in range(rows + 1)]
        
        self.start_cell = (1, 1)
        self.end_cell = (rows, cols)
        self.path = []
        self.dead_ends = set()
        self.current_pos = None

    def draw(self):
        """Draws the maze walls using OpenGL."""
        glLineWidth(2.0)
        glBegin(GL_LINES)
        glColor3f(0.1, 0.1, 0.1)
        
        # Draw north walls
        for r in range(self.rows + 1):
            for c in range(1, self.cols + 1):
                if self.northWall[r][c]:
                    glVertex2f(c - 1, r)
                    glVertex2f(c, r)
                    
        # Draw east walls
        for r in range(1, self.rows + 1):
            for c in range(self.cols + 1):
                if self.eastWall[r][c]:
                    glVertex2f(c, r - 1)
                    glVertex2f(c, r)
        glEnd()

    def draw_cell_marker(self, r, c, color, size=12.0):
        """Draws a point marker in a cell."""
        glPointSize(size)
        glBegin(GL_POINTS)
        glColor3f(*color)
        glVertex2f(c - 0.5, r - 0.5)
        glEnd()

    def generate_generator(self):
        """Generator for dynamic maze creation with the 'Bonus' cycle logic."""
        stack = []
        curr_r, curr_c = random.randint(1, self.rows), random.randint(1, self.cols)
        self.visited[curr_r][curr_c] = True
        total_cells = self.rows * self.cols
        visited_count = 1
        
        while visited_count < total_cells:
            neighbors = []
            if curr_r < self.rows and not self.visited[curr_r + 1][curr_c]: neighbors.append(('U', curr_r + 1, curr_c))
            if curr_r > 1 and not self.visited[curr_r - 1][curr_c]: neighbors.append(('D', curr_r - 1, curr_c))
            if curr_c > 1 and not self.visited[curr_r][curr_c - 1]: neighbors.append(('L', curr_r, curr_c - 1))
            if curr_c < self.cols and not self.visited[curr_r][curr_c + 1]: neighbors.append(('R', curr_r, curr_c + 1))
                
            if neighbors:
                direction, next_r, next_c = random.choice(neighbors)
                stack.append((curr_r, curr_c))
                
                # Bonus: 1 in 20 chance to eat an EXTRA wall to create a cycle
                if random.random() < 0.05:
                    self._eat_extra_wall(curr_r, curr_c)
                
                if direction == 'U': self.northWall[curr_r][curr_c] = 0
                elif direction == 'D': self.northWall[curr_r - 1][curr_c] = 0
                elif direction == 'L': self.eastWall[curr_r][curr_c - 1] = 0
                elif direction == 'R': self.eastWall[curr_r][curr_c] = 0
                
                curr_r, curr_c = next_r, next_c
                self.visited[curr_r][curr_c] = True
                visited_count += 1
                yield
            elif stack:
                curr_r, curr_c = stack.pop()
                yield


    def _eat_extra_wall(self, r, c):
        """Randomly removes a wall of the current cell to create a cycle (Bonus Feature)."""
        walls = []
        if r < self.rows: walls.append(('N', r, c))
        if r > 1: walls.append(('N', r-1, c))
        if c < self.cols: walls.append(('E', r, c))
        if c > 1: walls.append(('E', r, c-1))
        
        if walls:
            type, wr, wc = random.choice(walls)
            if type == 'N': self.northWall[wr][wc] = 0
            else: self.eastWall[wr][wc] = 0

    def pick_interior_start_end(self):
        """Bonus Feature: Picks start and end cells from the interior of the maze."""
        self.start_cell = (random.randint(2, self.rows-1), random.randint(2, self.cols-1))
        self.end_cell = (random.randint(2, self.rows-1), random.randint(2, self.cols-1))
        while self.end_cell == self.start_cell:
            self.end_cell = (random.randint(2, self.rows-1), random.randint(2, self.cols-1))

    def solve_generator(self):
        """Backtracking solver with red/blue dots as requested."""
        stack = [(self.start_cell[0], self.start_cell[1], [])]
        visited_solve = set()
        self.dead_ends = set()
        
        while stack:
            r, c, path = stack[-1]
            visited_solve.add((r, c))
            self.current_pos = (r, c)
            self.path = path + [(r, c)]
            
            if (r, c) == self.end_cell:
                yield
                return

            # Find valid neighbors (no wall, not visited)
            neighbors = []
            if r < self.rows and self.northWall[r][c] == 0 and (r + 1, c) not in visited_solve:
                neighbors.append((r + 1, c))
            if r > 1 and self.northWall[r - 1][c] == 0 and (r - 1, c) not in visited_solve:
                neighbors.append((r - 1, c))
            if c > 1 and self.eastWall[r][c - 1] == 0 and (r, c - 1) not in visited_solve:
                neighbors.append((r, c - 1))
            if c < self.cols and self.eastWall[r][c] == 0 and (r, c + 1) not in visited_solve:
                neighbors.append((r, c + 1))
                
            if neighbors:
                next_r, next_c = random.choice(neighbors)
                stack.append((next_r, next_c, self.path))
            else:
                self.dead_ends.add((r, c)) # Blue dot marking
                stack.pop()
            yield

def main():
    pygame.init()
    pygame.display.set_mode(WINDOW_SIZE, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Maze Generator and Solver (Bonus Version)")
    
    glClearColor(1.0, 1.0, 1.0, 1.0)
    gluOrtho2D(0.0, MAZE_COLS, 0.0, MAZE_ROWS)
    
    maze = Maze(MAZE_ROWS, MAZE_COLS)
    gen_iterator = maze.generate_generator()
    solve_iterator = None
    state = "GENERATING"
    clock = pygame.time.Clock()
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return

        if state == "GENERATING":
            try: next(gen_iterator)
            except StopIteration:
                maze.pick_interior_start_end()
                solve_iterator = maze.solve_generator()
                state = "SOLVING"
        elif state == "SOLVING":
            try: next(solve_iterator)
            except StopIteration: state = "DONE"

        glClear(GL_COLOR_BUFFER_BIT)
        maze.draw()
        
        # Dead ends (Blue dots)
        for de in maze.dead_ends:
            maze.draw_cell_marker(de[0], de[1], (0, 0, 1), 8.0)
            
        # Path (Red dots)
        for p in maze.path:
            maze.draw_cell_marker(p[0], p[1], (1, 0, 0), 10.0)
            
        # Start/End labels
        maze.draw_cell_marker(maze.start_cell[0], maze.start_cell[1], (0, 1, 0), 16.0) # Green Start
        maze.draw_cell_marker(maze.end_cell[0], maze.end_cell[1], (1, 0, 1), 16.0) # Purple End

        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()
