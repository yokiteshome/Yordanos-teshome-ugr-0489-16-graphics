# Maze Generator and Solver

This project implements a dynamic maze generator and solver using Python, Pygame, and OpenGL.

## How it Works

### Maze Generation

The generator uses a **stack-based Depth First Search (DFS)** algorithm, often referred to as the "mouse" logic.

1. The "mouse" starts at a random cell in the grid.
2. It looks for adjacent cells that have not been visited yet.
3. If it finds any, it chooses one at random, "eats" through the wall to the new cell, and moves there, pushing the current cell onto a stack.
4. If it reaches a point where all adjacent cells have been visited (a dead end), it pops a cell from the stack to backtrack and continue the process.
5. This continues until every cell has been visited, resulting in a perfect maze.

### Data Structures

The maze's state is stored in two primary 2D arrays:

- `northWall[i][j]`: Represents the presence of a wall at the top of cell `(i, j)`.
- `eastWall[i][j]`: Represents the presence of a wall to the right of cell `(i, j)`.

These arrays are indexed from `(1..R, 1..C)` to match the assignment requirements.

## Requirements

- Python 3.x
- Pygame
- PyOpenGL

## Usage

Run the script using:

```bash
python maze.py
```
