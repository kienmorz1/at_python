# DFS Traversal of a Graph

Program file: [dfs_traversal.py](dfs_traversal.py)

---

## 1. Problem

You get an undirected graph as an adjacency list `adj`. The list `adj[i]` holds the neighbors of vertex `i`.

Return the vertices in the order that **depth-first search (DFS)** visits them.

- Visit each vertex one time.
- At each vertex, go to the neighbors in the order that they appear in `adj[i]`.
- The graph can have more than one component. Visit all of them. Start each new search at the lowest unvisited vertex.

### Example

```
adj = [
  [1, 2],      # 0
  [0, 3],      # 1
  [0, 3],      # 2
  [1, 2, 4],   # 3
  [3],         # 4
  [6],         # 5
  [5],         # 6
]
```

```
      0 ------- 1                5 ------- 6
      |         |
      |         |
      2 ------- 3 ------- 4
     Component 1                Component 2
```

**Output: `[0, 1, 3, 2, 4, 5, 6]`**

---

## 2. Intuition

Think of a maze. You walk down one path as far as you can. At a dead end, you go back to the last junction. Then you take the next unused path.

DFS does the same:

- **Go deep first.** Take the first unvisited neighbor. Do not look at the other neighbors yet.
- **Backtrack at a dead end.** When all neighbors are visited, the function returns. The program goes back to the previous vertex. This vertex looks at its next neighbor.
- **Mark each vertex.** A `vis` list tells the program which vertices it already saw. This stops loops in cycles.

One DFS call reaches only one component. So the program needs an outer loop. The loop starts a new DFS at each vertex that no earlier DFS reached.

### Visual: The Walk Through the Maze

The numbers on the arrows show the order of the moves. `[x]` is a visited vertex. A `<--` arrow with `back` means that the walk returns to the previous vertex.

```
          Component 1                         Component 2

   [0] ---1---> [1]                          [5] ---9---> [6]
    |            |                                          |
    |            2                                          |
    |            v                                       dead end
   [2] <---3--- [3] ---5---> [4]                          back (10)
    |                          |
 dead end                   dead end
 back (4)                   back (6)
```

After move 6, the walk is at vertex 3. Vertex 3 has no new neighbor. The walk goes back to 1 (move 7), and back to 0 (move 8). Vertex 0 has no new neighbor, so the first DFS ends.

The step-by-step view:

```
Move  Action                          Stack (top on the right)   Visit order
----  ------------------------------  -------------------------  ---------------
 -    Start DFS at 0                  0                          0
 1    0 -> 1 (new)                    0 1                        0 1
 2    1 -> 3 (new)                    0 1 3                      0 1 3
 3    3 -> 2 (new)                    0 1 3 2                    0 1 3 2
 4    2 has no new neighbor. Back.    0 1 3                      0 1 3 2
 5    3 -> 4 (new)                    0 1 3 4                    0 1 3 2 4
 6    4 has no new neighbor. Back.    0 1 3                      0 1 3 2 4
 7    3 is done. Back.                0 1                        0 1 3 2 4
 8    1 is done. Back. 0 is done.     (empty)                    0 1 3 2 4
 -    Outer loop finds 5. Start DFS.  5                          0 1 3 2 4 5
 9    5 -> 6 (new)                    5 6                        0 1 3 2 4 5 6
10    6 is done. Back. 5 is done.     (empty)                    0 1 3 2 4 5 6
```

The walk goes **deep** (0 → 1 → 3 → 2) before it comes back to try other paths. This is why vertex 2 comes after vertex 3 in the answer.

---

## 3. High-Level Steps

1. Make a `vis` list of size V. Set each value to `False`.
2. Make an empty answer list `ans`.
3. Go through the vertices from 0 to V − 1.
4. If the vertex is not visited, call `helper` on it.
5. In `helper(src)`:
   1. Mark `src` as visited.
   2. Add `src` to `ans`.
   3. For each neighbor of `src`: if it is not visited, call `helper` on it.
6. Return `ans`.

---

## 4. Detailed Explanation

### 4.1 The answer list

```python
def __init__(self):
    self.ans = []
```

The list `ans` belongs to the object. The recursive `helper` can add to it without a parameter.

> **Warning.** If you call `dfs` two times on the same `Solution` object, the second answer starts with the first answer. Make a new `Solution()` for each call.

### 4.2 The helper function

```python
def helper(self, src, graph, vis):
    vis[src] = True
    self.ans.append(src)
    for nbr in graph[src]:
        if not vis[nbr]:
            self.helper(nbr, graph, vis)
```

- `vis[src] = True` and `ans.append(src)` happen **before** the neighbor loop. This is the **pre-order** of DFS. It gives the visit order.
- The neighbor loop goes through `graph[src]` from left to right.
- The check `if not vis[nbr]` stops the program from visiting a vertex two times. It also stops infinite loops in a cycle.

### 4.3 The main function

```python
def dfs(self, adj):
    vis = [False] * len(adj)
    for i in range(len(adj)):
        if not vis[i]:
            self.helper(i, adj, vis)
    return self.ans
```

- `len(adj)` is the number of vertices V.
- The loop handles a graph that is not connected. After the first DFS finishes, some vertices can still be unvisited. The loop finds them and starts a new DFS.

### 4.4 Complexity

| Item | Value | Reason |
|------|-------|--------|
| Time | O(V + E) | Each vertex is visited one time. Each edge is checked two times. |
| Space | O(V) | `vis`, `ans`, and the recursion stack each use up to O(V). |

### 4.5 Python note

The default recursion limit is about 1000. A long line of more than 1000 vertices causes a `RecursionError`. For large graphs, use a stack in a loop, or call `sys.setrecursionlimit`.

---

## 5. Trace of the Example

Start state: `vis = [F,F,F,F,F,F,F]`, `ans = []`.

### Main loop i = 0

`vis[0]` is `False`. Call `helper(0)`.

| Call | Action | `ans` after | Next step |
|------|--------|-------------|-----------|
| `helper(0)` | Mark 0. Neighbors `[1, 2]`. | `[0]` | 1 is new. Go to 1. |
| `helper(1)` | Mark 1. Neighbors `[0, 3]`. | `[0, 1]` | 0 is visited. 3 is new. Go to 3. |
| `helper(3)` | Mark 3. Neighbors `[1, 2, 4]`. | `[0, 1, 3]` | 1 is visited. 2 is new. Go to 2. |
| `helper(2)` | Mark 2. Neighbors `[0, 3]`. | `[0, 1, 3, 2]` | 0 and 3 are visited. Return to 3. |
| back in `helper(3)` | Next neighbor is 4. It is new. Go to 4. | | |
| `helper(4)` | Mark 4. Neighbors `[3]`. | `[0, 1, 3, 2, 4]` | 3 is visited. Return to 3. |
| back in `helper(3)` | No more neighbors. Return to 1. | | |
| back in `helper(1)` | No more neighbors. Return to 0. | | |
| back in `helper(0)` | Next neighbor is 2. It is visited. Skip. Return. | | |

The call stack at the deepest point:

```
helper(0)
  helper(1)
    helper(3)
      helper(2)     <- returns, then helper(4) runs here
```

State: `vis = [T,T,T,T,T,F,F]`, `ans = [0, 1, 3, 2, 4]`.

### Main loop i = 1, 2, 3, 4

Each vertex is visited. Skip.

### Main loop i = 5

`vis[5]` is `False`. A new component starts.

| Call | Action | `ans` after |
|------|--------|-------------|
| `helper(5)` | Mark 5. Neighbors `[6]`. 6 is new. | `[0, 1, 3, 2, 4, 5]` |
| `helper(6)` | Mark 6. Neighbors `[5]`. 5 is visited. Return. | `[0, 1, 3, 2, 4, 5, 6]` |

### Main loop i = 6

`vis[6]` is `True`. Skip.

### Result

```
[0, 1, 3, 2, 4, 5, 6]
```

Note: the order is not `[0, 1, 2, 3, ...]`. DFS goes **deep** from 1 to 3 before it goes back to 2.

---

## 6. Other Test Cases

| `adj` | Output | Reason |
|-------|--------|--------|
| `[[1],[0,2],[1,3],[2]]` | `[0,1,2,3]` | A line. DFS follows it. |
| `[[],[],[]]` | `[0,1,2]` | No edges. The outer loop visits each vertex. |
| `[]` | `[]` | No vertices. |

---

## 7. Key Points

- DFS visits a vertex, then goes to its first unvisited neighbor, and so on. It backtracks at a dead end.
- The visit order depends on the order of the neighbors in `adj`.
- The outer loop is necessary for graphs with more than one component.
- The same code structure also counts components (see [count_connected_components.md](count_connected_components.md)). There, the program counts the DFS starts instead of recording the order.
- BFS uses a queue and visits level by level. DFS uses recursion (a stack) and goes deep first.
