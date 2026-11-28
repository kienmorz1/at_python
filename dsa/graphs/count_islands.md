# Count Islands in a Grid (8 Directions)

Program file: [count_islands.py](count_islands.py)

---

## 1. Problem

You get a 2D grid. Each cell is `'L'` (land) or `'W'` (water).

An **island** is a group of land cells that touch each other. Two cells touch if they are neighbors in **any of 8 directions**: up, down, left, right, and the four diagonals.

Count the islands.

### Example

```
        col: 0   1   2   3   4
row 0:       L   L   W   W   W
row 1:       W   L   W   W   L
row 2:       W   W   W   L   L
row 3:       L   W   L   W   W
```

| Island | Cells (row, col) | Note |
|--------|------------------|------|
| A | (0,0), (0,1), (1,1) | (0,0)-(0,1) side by side. (0,1)-(1,1) one above the other. |
| B | (1,4), (2,4), (2,3), (3,2) | (3,2) joins (2,3) by a **diagonal**. |
| C | (3,0) | Alone. All 8 neighbors are water or outside the grid. |

**Output: 3**

If the problem used only 4 directions, (3,2) would be a separate island, and the answer would be 4.

---

## 2. Intuition

Walk on the grid from top-left to bottom-right. Look for a land cell.

When you find a land cell that you did not see before, you found a **new island**. Count it. Then **sink the full island**. Turn each land cell of this island into water. After this, the scan cannot find the island again.

To sink the island, use DFS. From one land cell, go to the 8 neighbors. Sink each land neighbor. Repeat from each of them.

The grid is a graph in disguise:

| Graph idea | Grid meaning |
|-----------|--------------|
| Vertex | One cell |
| Edge | Two land cells that touch (8 directions) |
| Connected component | Island |
| `vis` list | The grid itself. `'W'` means "water or already visited". |

So "count islands" is "count connected components". It is the same idea as in [count_connected_components.md](count_connected_components.md).

### Visual: Find, Count, Sink

`L` is land. `W` is water. `*` is the cell where the scan finds new land.

```
Stage 0: the scan starts at the top-left.                    count = 0

     0 1 2 3 4
  0  L L W W W
  1  W L W W L
  2  W W W L L
  3  L W L W W


Stage 1: the scan finds L at (0,0).                          count = 1
         DFS sinks 3 cells (island A).

     0 1 2 3 4          0 1 2 3 4
  0  * L W W W       0  W W W W W
  1  W L W W L  ==>  1  W W W W L
  2  W W W L L       2  W W W L L
  3  L W L W W       3  L W L W W


Stage 2: the scan finds L at (1,4).                          count = 2
         DFS sinks 4 cells (island B).
         (3,2) is reached by a diagonal from (2,3).

     0 1 2 3 4          0 1 2 3 4
  0  W W W W W       0  W W W W W
  1  W W W W *  ==>  1  W W W W W
  2  W W W L L       2  W W W W W
  3  L W L W W       3  L W W W W


Stage 3: the scan finds L at (3,0).                          count = 3
         DFS sinks 1 cell (island C).

     0 1 2 3 4          0 1 2 3 4
  0  W W W W W       0  W W W W W
  1  W W W W W  ==>  1  W W W W W
  2  W W W W W       2  W W W W W
  3  * W W W W       3  W W W W W

The scan ends. The grid is all water. Answer = 3 islands.
```

The 8 directions around one cell (the arrows show where DFS looks):

```
      \  |  /
       \ | /
     ---(i,j)---
       / | \
      /  |  \
```

Because a sunk cell becomes `W`, the scan cannot count the same island two times.

---

## 3. High-Level Steps

1. Set `count = 0`.
2. Scan each cell in row order.
3. If the cell is `'L'`:
   1. Add 1 to `count`.
   2. Call `helper` on this cell to sink the full island.
4. Return `count`.

`helper(i, j)`:

1. If the cell is outside the grid, or is `'W'`, return.
2. Set the cell to `'W'`.
3. Call `helper` on each of the 8 neighbors.

---

## 4. Detailed Explanation

### 4.1 The stop condition

```python
if i < 0 or j < 0 or i >= len(grid) or j >= len(grid[0]) or grid[i][j] == 'W':
    return
```

- The first four checks make sure that the cell is inside the grid.
- The order is important. The program must check the limits **before** it reads `grid[i][j]`. If not, it can raise an `IndexError`.
- `grid[i][j] == 'W'` stops the search at water. It also stops the search at a land cell that we already sank. So this check replaces a `vis` list.

### 4.2 Sink the cell

```python
grid[i][j] = 'W'
```

The program does this **before** it calls the neighbors. If it did this after, two neighbor cells could call each other forever.

### 4.3 The 8 directions

```python
self.helper(i - 1, j,     grid)  # up
self.helper(i - 1, j + 1, grid)  # up-right
self.helper(i,     j + 1, grid)  # right
self.helper(i + 1, j + 1, grid)  # down-right
self.helper(i + 1, j,     grid)  # down
self.helper(i + 1, j - 1, grid)  # down-left
self.helper(i,     j - 1, grid)  # left
self.helper(i - 1, j - 1, grid)  # up-left
```

```
   (i-1,j-1) (i-1,j) (i-1,j+1)
   (i,  j-1)  (i,j)  (i,  j+1)
   (i+1,j-1) (i+1,j) (i+1,j+1)
```

For the 4-direction version, keep only up, right, down, and left.

### 4.4 The main function

```python
for i in range(len(grid)):
    for j in range(len(grid[0])):
        if grid[i][j] == 'L':
            count += 1
            self.helper(i, j, grid)
```

When the scan finds an `'L'`, no earlier DFS sank this cell. So the cell is in a new island. After `helper` returns, the full island is `'W'`.

### 4.5 Complexity

| Item | Value | Reason |
|------|-------|--------|
| Time | O(R × C) | The scan visits each cell one time. Each land cell runs `helper` one time with 8 checks. |
| Space | O(R × C) | In the worst case (all land), the recursion is as deep as the number of cells. |

R is the number of rows. C is the number of columns.

### 4.6 Warnings

- **The function changes the input grid.** After the call, the grid is all `'W'`. Copy the grid first if you need it again. The program file does this.
- **Recursion depth.** A large island (more than about 1000 cells in one path) causes a `RecursionError`. Use an explicit stack or BFS for large grids.
- **Empty grid.** `grid[0]` fails for `[]`. Add `if not grid: return 0` if that input is possible.

---

## 5. Trace of the Example

```
Start:
     0 1 2 3 4
  0  L L W W W
  1  W L W W L
  2  W W W L L
  3  L W L W W
```

The scan goes through the cells in this order: row 0 left to right, then row 1, and so on. `W` cells are skipped. Only the `L` cells matter.

### Scan (0,0): 'L' → count = 1

`helper(0,0)` sinks (0,0). It checks the 8 neighbors in order:

| Neighbor | Result |
|----------|--------|
| up (-1,0) | Outside. Return. |
| up-right (-1,1) | Outside. Return. |
| right (0,1) | `'L'`. Sink it. Go deeper. |

`helper(0,1)`:

| Neighbor | Result |
|----------|--------|
| (-1,1), (-1,2) | Outside. |
| right (0,2) | `'W'`. |
| down-right (1,2) | `'W'`. |
| down (1,1) | `'L'`. Sink it. Go deeper. |

`helper(1,1)`: the 8 neighbors are (0,1) sunk, (0,2) W, (1,2) W, (2,2) W, (2,1) W, (2,0) W, (1,0) W, (0,0) sunk. All return. No new land.

Back in `helper(0,1)`: the other neighbors are (1,0) W and (0,0) sunk. Back in `helper(0,0)`: the remaining neighbors (1,1), (1,0), and (-1,-1) all return.

```
After island A:
     0 1 2 3 4
  0  W W W W W
  1  W W W W L
  2  W W W L L
  3  L W L W W
```

### Scan (0,1) to (1,3): all 'W'. Skip.

### Scan (1,4): 'L' → count = 2

`helper(1,4)` sinks (1,4):

| Neighbor | Result |
|----------|--------|
| up (0,4) | `'W'`. |
| up-right, right, down-right | Outside (column 5). |
| down (2,4) | `'L'`. Sink it. Go deeper. |

`helper(2,4)`:

| Neighbor | Result |
|----------|--------|
| up (1,4) | Sunk. |
| up-right, right, down-right | Outside. |
| down (3,4) | `'W'`. |
| down-left (3,3) | `'W'`. |
| left (2,3) | `'L'`. Sink it. Go deeper. |

`helper(2,3)`:

| Neighbor | Result |
|----------|--------|
| up (1,3), up-right (1,4) | `'W'` / sunk. |
| right (2,4) | Sunk. |
| down-right (3,4), down (3,3) | `'W'`. |
| down-left (3,2) | `'L'`. Sink it. **This is the diagonal link.** |

`helper(3,2)`: all neighbors are `'W'`, sunk, or outside. Return.

```
After island B:
     0 1 2 3 4
  0  W W W W W
  1  W W W W W
  2  W W W W W
  3  L W W W W
```

### Scan (3,0): 'L' → count = 3

`helper(3,0)` sinks (3,0). Its neighbors are (2,0) W, (2,1) W, (3,1) W, and outside cells. Nothing else is found.

```
End:
     0 1 2 3 4
  0  W W W W W
  1  W W W W W
  2  W W W W W
  3  W W W W W
```

### Summary

| Scan cell | Action | `count` | Cells sunk |
|-----------|--------|---------|------------|
| (0,0) | New island A | 1 | (0,0), (0,1), (1,1) |
| (1,4) | New island B | 2 | (1,4), (2,4), (2,3), (3,2) |
| (3,0) | New island C | 3 | (3,0) |

### Result

The function returns **3**.

---

## 6. Other Test Cases

| Grid | Output | Reason |
|------|--------|--------|
| `[[W,W],[W,W]]` | 0 | No land. |
| `[[L,L],[L,L]]` | 1 | All land cells touch. |
| `[[L,W],[W,L]]` | 1 | The two cells touch by a corner (diagonal). With 4 directions, the answer is 2. |

---

## 7. Key Points

- Count islands = count connected components in an implicit graph. The cells are the vertices.
- Sinking a cell (`'L'` → `'W'`) replaces the `vis` list. It saves memory, but it destroys the input.
- Check the grid limits before you read the cell.
- Use 8 directions when diagonal cells connect. Use 4 directions when they do not.
- Each cell is processed a constant number of times. The run time is linear in the grid size.
