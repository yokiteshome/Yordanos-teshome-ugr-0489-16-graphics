import pygame
import random
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *

# Maze dimensions
R = 20
C = 20

# Data structures as requested
# Cells are indexed from (1..R, 1..C)
# northWall[i][j] is the top wall of cell (i, j). If 1, the wall exists; if 0, it is removed.
# eastWall[i][j] is the right wall of cell (i, j). If 1, the wall exists; if 0, it is removed.
# These arrays maintain the state of the maze grid as per the assignment's data structure requirements.
northWall = [[1 for _ in range(C + 1)] for _ in range(R + 1)]
eastWall = [[1 for _ in range(C + 1)] for _ in range(R + 1)]

# Visited tracking for generation
visited = [[False for _ in range(C + 1)] for _ in range(R + 1)]

def draw_maze():
    glBegin(GL_LINES)
    # Draw north walls
    for i in range(R + 1):
        for j in range(1, C + 1):
            if northWall[i][j]:
                glVertex2f(j - 1, i)
                glVertex2f(j, i)
    # Draw east walls
    for i in range(1, R + 1):
        for j in range(C + 1):
            if eastWall[i][j]:
                glVertex2f(j, i - 1)
                glVertex2f(j, i)
    glEnd()

def generate_maze():
    stack = []
    # Start at arbitrary cell
    curr_r, curr_c = random.randint(1, R), random.randint(1, C)
    visited[curr_r][curr_c] = True
    total_visited = 1
    
    while total_visited < R * C:
        neighbors = []
        # Up
        if curr_r < R and not visited[curr_r + 1][curr_c]:
            neighbors.append(('U', curr_r + 1, curr_c))
        # Down
        if curr_r > 1 and not visited[curr_r - 1][curr_c]:
            neighbors.append(('D', curr_r - 1, curr_c))
        # Left
        if curr_c > 1 and not visited[curr_r][curr_c - 1]:
            neighbors.append(('L', curr_r, curr_c - 1))
        # Right
        if curr_c < C and not visited[curr_r][curr_c + 1]:
            neighbors.append(('R', curr_r, curr_c + 1))
            
        if neighbors:
            direction, next_r, next_c = random.choice(neighbors)
            stack.append((curr_r, curr_c))
            
            # Eat through wall
            if direction == 'U': northWall[curr_r][curr_c] = 0
            elif direction == 'D': northWall[curr_r - 1][curr_c] = 0
            elif direction == 'L': eastWall[curr_r][curr_c - 1] = 0
            elif direction == 'R': eastWall[curr_r][curr_c] = 0
            
            curr_r, curr_c = next_r, next_c
            visited[curr_r][curr_c] = True
            total_visited += 1
            yield # For dynamic display
        elif stack:
            curr_r, curr_c = stack.pop()
            yield

def solve_maze(start, end):
    stack = [(start[0], start[1], [])]
    visited_solve = set()
    dead_ends = set()
    
    while stack:
        r, c, path = stack[-1]
        visited_solve.add((r, c))
        
        if (r, c) == end:
            yield path + [(r, c)], dead_ends, (r, c)
            return

        # Find neighbors without walls
        neighbors = []
        # Up
        if r < R and northWall[r][c] == 0 and (r + 1, c) not in visited_solve:
            neighbors.append((r + 1, c))
        # Down
        if r > 1 and northWall[r - 1][c] == 0 and (r - 1, c) not in visited_solve:
            neighbors.append((r - 1, c))
        # Left
        if c > 1 and eastWall[r][c - 1] == 0 and (r, c - 1) not in visited_solve:
            neighbors.append((r, c - 1))
        # Right
        if c < C and eastWall[r][c] == 0 and (r, c + 1) not in visited_solve:
            neighbors.append((r, c + 1))
            
        if neighbors:
            next_r, next_c = random.choice(neighbors)
            stack.append((next_r, next_c, path + [(r, c)]))
        else:
            dead_ends.add((r, c))
            stack.pop()
            
        yield path + [(r, c)], dead_ends, (r, c)

def draw_dot(r, c, color):
    glColor3f(*color)
    glPointSize(10.0)
    glBegin(GL_POINTS)
    glVertex2f(c - 0.5, r - 0.5)
    glEnd()
    glColor3f(0, 0, 0) # Reset to black

def main():
    pygame.init()
    display = (400, 680)
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Maze Generator and Solver")
    
    glClearColor(1.0, 1.0, 1.0, 0.0)
    gluOrtho2D(0.0, C, 0.0, R)
    
    gen = generate_maze()
    generating = True
    solving = False
    solved = False
    
    start_cell = (1, 1)
    end_cell = (R, C)
    solver = None
    
    current_path = []
    dead_ends = set()
    current_pos = None

    clock = pygame.time.Clock()
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return

        glClear(GL_COLOR_BUFFER_BIT)
        glColor3f(0, 0, 0)
        draw_maze()
        
        if generating:
            try:
                next(gen)
            except StopIteration:
                generating = False
                # Pick random start/end on edges
                edges = []
                for j in range(1, C + 1):
                    edges.append((1, j))
                    edges.append((R, j))
                for i in range(1, R + 1):
                    edges.append((i, 1))
                    edges.append((i, C))
                start_cell = random.choice(edges)
                end_cell = random.choice(edges)
                while end_cell == start_cell:
                    end_cell = random.choice(edges)
                
                # Open start/end walls
                if start_cell[0] == 1: northWall[0][start_cell[1]] = 0
                elif start_cell[0] == R: northWall[R][start_cell[1]] = 0
                elif start_cell[1] == 1: eastWall[start_cell[0]][0] = 0
                elif start_cell[1] == C: eastWall[start_cell[0]][C] = 0

                if end_cell[0] == 1: northWall[0][end_cell[1]] = 0
                elif end_cell[0] == R: northWall[R][end_cell[1]] = 0
                elif end_cell[1] == 1: eastWall[end_cell[0]][0] = 0
                elif end_cell[1] == C: eastWall[end_cell[0]][C] = 0
                
                solver = solve_maze(start_cell, end_cell)
                solving = True
        
        elif solving:
            try:
                current_path, dead_ends, current_pos = next(solver)
            except StopIteration:
                solving = False
                solved = True
        
        # Draw dead ends
        for de in dead_ends:
            draw_dot(de[0], de[1], (0, 0, 1)) # Blue
            
        # Draw path
        for p in current_path:
            draw_dot(p[0], p[1], (1, 0, 0)) # Red
            
        if current_pos:
            draw_dot(current_pos[0], current_pos[1], (1, 0, 0))

        pygame.display.flip()
        clock.tick(30)

if __name__ == "__main__":
    main()
