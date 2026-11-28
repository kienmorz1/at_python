# Max Area of Island

Program file: [max_area_of_island.py](max_area_of_island.py)

---

## 1. Problem

You get a 2D grid. Each cell is `1` (land) or `0` (water).

An **island** is a group of land cells. Two land cells are in the same island if they touch in **4 directions**: up, down, left, and right. Diagonal cells do not touch.

The **area** of an island is the number of land cells in it.

Return the area of the **largest** island. If the grid has no land, return 0.

### Example

```
        col: 0 1 2 3 4
row 0:       1 1 0 0 0
row 1:       1 0 0 1 1
row 2:       0 0 0 1 0
row 3:       1 0 1 1 0
```

| Island | Cells (row, col) | Area |
|--------|------------------|------|
| A | (0,0), (0,1), (1,0) | 3 |
| B | (1,3), (1,4), (2,3), (3,3), (3,2) | 5 |
| C | (3,0) | 1 |

**Output: 5** (island B)

---

## 2. Intuition

This problem is the same as [count_islands.md](count_islands.md). There, the program counted the islands. Here, the program must measure each island and keep the largest.

The idea:

1. Scan the grid for a land cell.
2. From this cell, use DFS to visit and sink each land cell of the island.
3. While the DFS runs, count the cells. The DFS **returns** this count.
4. Compare the count with the best count so far.

Each DFS call answers this question: "How many land cells are in the part of the island that I find from this cell?"

The answer for one cell is:

```
area(cell) = 1  +  area(up) + area(down) + area(left) + area(right)
```

- The `1` is the cell itself.
- Each neighbor adds the cells that it finds.
- Water, a cell outside the grid, or a cell that is already sunk adds 0.

Sinking the cell before the recursive calls makes sure that the program counts each cell only one time.

### Visual: Measure Each Island

The grid has three islands. The letter shows the island. The number below the grid shows the area.

```
     0 1 2 3 4
  0  A A . . .          A = 3 cells
  1  A . . B B          B = 5 cells   <-- the largest
  2  . . . B .          C = 1 cell
  3  C . B B .          .  = water
```

### Visual: How the Area Builds Up

The DFS from (1,3) is a tree of calls. Each call returns `1 + (the areas from its neighbors)`. The numbers go **up** the tree, from the leaves to the root.

```
dfs(1,3) = 1 + 3 + 1 = 5          <-- area of island B
 |
 +-- down:  dfs(2,3) = 1 + 2 = 3
 |            |
 |            +-- down:  dfs(3,3) = 1 + 1 = 2
 |                         |
 |                         +-- left:  dfs(3,2) = 1   (a leaf)
 |
 +-- right: dfs(1,4) = 1                                (a leaf)
```

The same data on the grid. The number in a cell is the order that DFS sinks it (island B only). The island is full when the root call returns.

```
     0 1 2 3 4
  0  . . . . .
  1  . . . 1 5
  2  . . . 2 .
  3  . . 4 3 .
```

The best area so far is kept in `ans`:

```
Scan finds A: area 3   -->  ans = max(0, 3) = 3
Scan finds B: area 5   -->  ans = max(3, 5) = 5
Scan finds C: area 1   -->  ans = max(5, 1) = 5     Answer = 5
```

---

## 3. High-Level Steps

1. Set `ans = 0`.
2. Scan each cell in row order.
3. If the cell is `1`:
   1. Call `dfs` on the cell. It returns the area of the island.
   2. Set `ans = max(ans, area)`.
4. Return `ans`.

`dfs(i, j)`:

1. If the cell is outside the grid, or is `0`, return 0.
2. Set the cell to `0`.
3. Call `dfs` on the 4 neighbors.
4. Return the sum of the 4 results, plus 1.

---

## 4. Detailed Explanation

### 4.1 The stop condition

```python
if i < 0 or j < 0 or i >= len(grid) or j >= len(grid[0]) or grid[i][j] == 0:
    return 0
```

- The first four checks make sure that the cell is inside the grid. They come **before** `grid[i][j]`, to prevent an `IndexError`.
- `grid[i][j] == 0` is true for water. It is also true for a land cell that was already sunk. So the grid works as the `visited` list.
- The function returns **0**, because this cell adds no land.

### 4.2 Sink the cell

```python
grid[i][j] = 0
```

This line must come **before** the four recursive calls. If not, two neighbor cells call each other without end. Also, the program counts the same cell more than one time.

### 4.3 Add the results

```python
up    = self.dfs(i - 1, j, grid)
down  = self.dfs(i + 1, j, grid)
left  = self.dfs(i, j - 1, grid)
right = self.dfs(i, j + 1, grid)
return up + down + left + right + 1
```

- Each call returns the number of new cells that it found in that direction.
- The sum plus 1 is the area of all the land that this call sinks.

> The original code names the four results `ls`, `rs`, `us`, `ds`. These names do not match the directions. For example, `ls` is the result for the cell above. The result is correct, because the code adds all four values. The names in the program file match the directions.

### 4.4 The main function

```python
ans = 0
for i in range(len(grid)):
    for j in range(len(grid[0])):
        if grid[i][j] == 1:
            size = self.dfs(i, j, grid)
            ans = max(ans, size)
return ans
```

- When the scan finds a `1`, this cell is in an island that no earlier DFS sank.
- One `dfs` call from this cell sinks the full island. It returns the area of the full island.
- `ans` keeps the largest area.
- If the grid has no land, `ans` stays 0.

### 4.5 Complexity

| Item | Value | Reason |
|------|-------|--------|
| Time | O(R × C) | The scan visits each cell one time. Each land cell is sunk one time. Each call does a constant amount of work. |
| Space | O(R × C) | In the worst case (all land), the recursion is as deep as the number of cells. |

R is the number of rows. C is the number of columns.

### 4.6 Warnings

- **The function changes the input grid.** After the call, the grid is all `0`. Copy the grid first if you need it again.
- **Recursion depth.** An island with a very long path (more than about 1000 cells) causes a `RecursionError`. Use an explicit stack or BFS for large grids.
- **Empty grid.** `grid[0]` fails for `[]`. Add `if not grid: return 0` if that input is possible.

---

## 5. Trace of the Example

```
Start:
     0 1 2 3 4
  0  1 1 0 0 0
  1  1 0 0 1 1
  2  0 0 0 1 0
  3  1 0 1 1 0
```

The `dfs` order is: up, down, left, right. Start state: `ans = 0`.

### Scan (0,0): 1 → island A

`dfs(0,0)` sinks (0,0).

| Direction | Cell | Result |
|-----------|------|--------|
| up | (-1,0) | Outside. Returns 0. |
| down | (1,0) | Land. Calls `dfs(1,0)`. See below. Returns 1. |
| left | (0,-1) | Outside. Returns 0. |
| right | (0,1) | Land. Calls `dfs(0,1)`. See below. Returns 1. |

`dfs(1,0)` sinks (1,0). Up (0,0) is sunk: 0. Down (2,0) is water: 0. Left is outside: 0. Right (1,1) is water: 0. It returns 0 + 0 + 0 + 0 + 1 = **1**.

`dfs(0,1)` sinks (0,1). Up is outside: 0. Down (1,1) is water: 0. Left (0,0) is sunk: 0. Right (0,2) is water: 0. It returns **1**.

`dfs(0,0)` returns 0 + 1 + 0 + 1 + 1 = **3**.

`ans = max(0, 3) = 3`.

```
After island A:
     0 1 2 3 4
  0  0 0 0 0 0
  1  0 0 0 1 1
  2  0 0 0 1 0
  3  1 0 1 1 0
```

### Scan (0,1) to (1,2): all 0. Skip.

### Scan (1,3): 1 → island B

`dfs(1,3)` sinks (1,3).

| Direction | Cell | Result |
|-----------|------|--------|
| up | (0,3) | Water. 0. |
| down | (2,3) | Land. Calls `dfs(2,3)`. |
| left | (1,2) | Water. 0. |
| right | (1,4) | Land. Calls `dfs(1,4)`. |

`dfs(2,3)` sinks (2,3).

| Direction | Cell | Result |
|-----------|------|--------|
| up | (1,3) | Sunk. 0. |
| down | (3,3) | Land. Calls `dfs(3,3)`. |
| left | (2,2) | Water. 0. |
| right | (2,4) | Water. 0. |

`dfs(3,3)` sinks (3,3).

| Direction | Cell | Result |
|-----------|------|--------|
| up | (2,3) | Sunk. 0. |
| down | (4,3) | Outside. 0. |
| left | (3,2) | Land. `dfs(3,2)` returns **1**. Its 4 neighbors are water, sunk, or outside. |
| right | (3,4) | Water. 0. |

`dfs(3,3)` returns 0 + 0 + 1 + 0 + 1 = **2**.

`dfs(2,3)` returns 0 + 2 + 0 + 0 + 1 = **3**.

`dfs(1,4)` sinks (1,4). Up (0,4) is water. Down (2,4) is water. Left (1,3) is sunk. Right is outside. It returns **1**.

`dfs(1,3)` returns 0 + 3 + 0 + 1 + 1 = **5**.

`ans = max(3, 5) = 5`.

```
After island B:
     0 1 2 3 4
  0  0 0 0 0 0
  1  0 0 0 0 0
  2  0 0 0 0 0
  3  1 0 0 0 0
```

### Scan (3,0): 1 → island C

`dfs(3,0)` sinks (3,0). Up (2,0) is water. Down is outside. Left is outside. Right (3,1) is water. It returns **1**.

`ans = max(5, 1) = 5`.

### Summary

| Scan cell | Island | Area | `ans` after |
|-----------|--------|------|-------------|
| (0,0) | A | 3 | 3 |
| (1,3) | B | 5 | 5 |
| (3,0) | C | 1 | 5 |

### Result

The function returns **5**.

---

## 6. Other Test Cases

| Grid | Output | Reason |
|------|--------|--------|
| `[[0,0],[0,0]]` | 0 | No land. |
| `[[1,1,1],[1,1,1]]` | 6 | One island with 6 cells. |
| `[[1,0],[0,1]]` | 1 | The cells touch only by a corner. They are two islands of area 1. |

---

## 7. Key Points

- The structure is the same as "count islands". The difference: `dfs` returns a number, and the main loop keeps the maximum instead of a count.
- A recursive function can return a value from the sub-problems: `area = 1 + sum of the neighbor areas`.
- Sink the cell **before** the recursive calls to count each cell one time.
- Check the grid limits **before** you read the cell.
- This version uses 4 directions. In [count_islands.md](count_islands.md), the version uses 8 directions.
