# Count Connected Components in an Undirected Graph

Program file: [count_connected_components.py](count_connected_components.py)

---

## 1. Problem

You get an undirected graph with `V` vertices. The vertices are numbered 0 to V − 1.
You also get a list of edges. Each edge is a pair `(u, v)`.

Find the number of **connected components**.

A connected component is a group of vertices. In this group, a path exists between each pair of vertices.
No edge connects a group to a vertex outside the group.

### Example

```
V = 8
edges = [(0,1), (1,2), (2,0), (3,4), (5,6)]
```

```
   0 --- 1        3 --- 4        5 --- 6        7
    \   /
      2
  Component 1   Component 2   Component 3   Component 4
```

| Component | Vertices |
|-----------|----------|
| 1 | 0, 1, 2 |
| 2 | 3, 4 |
| 3 | 5, 6 |
| 4 | 7 (no edges) |

**Output: 4**

A vertex with no edge is a component of its own.

---

## 2. Intuition

Imagine that you drop paint on one vertex. The paint flows along the edges. It colors each vertex that connects to the first vertex. The paint stops when no edge leads to a new vertex.

Those colored vertices are one component.

Now look for a vertex that has no paint. Drop new paint on it. A new component starts here, because the first paint did not reach it.

Repeat until each vertex has paint. **The number of paint drops is the number of components.**

In code:

- "Paint flows" = depth-first search (DFS).
- "Has paint" = the `vis` list is `True`.
- "Paint drop" = one call of `helper` from the main loop. Each call adds 1 to `count`.

### Visual: Paint Drops

`[x]` is a vertex with paint. `===` is an edge that the paint flowed along. `x` is a vertex with no paint.

```
Start: no paint.                                         count = 0

   0 --- 1       3 --- 4       5 --- 6       7
    \   /
      2


Drop 1 on vertex 0. The paint flows to 1 and 2.          count = 1

  [0]===[1]      3 --- 4       5 --- 6       7
     \\ //
      [2]


Drop 2 on vertex 3. The paint flows to 4.                count = 2

  [0]===[1]     [3]===[4]      5 --- 6       7
     \\ //
      [2]


Drop 3 on vertex 5. The paint flows to 6.                count = 3

  [0]===[1]     [3]===[4]     [5]===[6]      7
     \\ //
      [2]


Drop 4 on vertex 7. No edge, so no paint flows.          count = 4

  [0]===[1]     [3]===[4]     [5]===[6]     [7]
     \\ //
      [2]

All vertices have paint. Answer = 4 drops = 4 components.
```

The paint never jumps across a gap. So each drop colors exactly one component.

---

## 3. High-Level Steps

1. Build an adjacency list from the edge list. Add each edge in both directions.
2. Make a `vis` list of size V. Set each value to `False`.
3. Set `count` to 0.
4. Go through the vertices from 0 to V − 1.
5. If the vertex is not visited:
   1. Add 1 to `count`.
   2. Run DFS from this vertex. DFS marks all vertices in this component as visited.
6. Return `count`.

---

## 4. Detailed Explanation

### 4.1 Build the adjacency list

```python
graph = [[] for _ in range(V)]
for u, v in edges:
    graph[u].append(v)
    graph[v].append(u)
```

- `graph[i]` is the list of neighbors of vertex `i`.
- The graph is undirected. So each edge is added twice: `u → v` and `v → u`.
- The list comprehension makes V different empty lists. Do not write `[[]] * V`. That makes V references to one list.

### 4.2 Prepare the visited list and counter

```python
vis = [False] * V
count = 0
```

- `vis[i]` is `True` when vertex `i` belongs to a component that we already counted.
- `count` holds the number of components found so far.

### 4.3 The main loop

```python
for i in range(V):
    if not vis[i]:
        count += 1
        self.helper(i, graph, vis)
```

- The loop checks each vertex.
- If `vis[i]` is `False`, no earlier DFS reached vertex `i`. So `i` is in a new component.
- The program adds 1 to `count`. Then it calls `helper` to mark the full component.
- This loop is necessary. One DFS reaches only one component. The graph can have many.

### 4.4 The DFS helper

```python
def helper(self, src, graph, vis):
    vis[src] = True
    for nbr in graph[src]:
        if not vis[nbr]:
            self.helper(nbr, graph, vis)
```

- First, the function marks `src` as visited.
- Then it looks at each neighbor of `src`.
- If a neighbor is not visited, the function calls itself on that neighbor.
- The check `if not vis[nbr]` is important. It stops the program from going in a circle in a cycle, such as 0 → 1 → 2 → 0. Without it, the recursion never ends.
- When the function returns to the main loop, each vertex in that component has `vis = True`.

### 4.5 Complexity

| Item | Value | Reason |
|------|-------|--------|
| Time | O(V + E) | The program visits each vertex one time. It checks each edge two times (once from each end). |
| Space | O(V + E) | The adjacency list uses O(V + E). The `vis` list uses O(V). The recursion stack uses O(V) in the worst case. |

### 4.6 Python note

Python limits recursion depth. The default is about 1000. A graph that is one long line of more than 1000 vertices causes a `RecursionError`. For large graphs, use an iterative DFS with a stack, or use BFS with a queue. You can also use `sys.setrecursionlimit`.

---

## 5. Trace of the Example

```
V = 8
edges = [(0,1), (1,2), (2,0), (3,4), (5,6)]
```

### Step A: Build the adjacency list

The program reads the edges in order.

| Edge | Change |
|------|--------|
| (0,1) | `graph[0] = [1]`, `graph[1] = [0]` |
| (1,2) | `graph[1] = [0,2]`, `graph[2] = [1]` |
| (2,0) | `graph[2] = [1,0]`, `graph[0] = [1,2]` |
| (3,4) | `graph[3] = [4]`, `graph[4] = [3]` |
| (5,6) | `graph[5] = [6]`, `graph[6] = [5]` |

Final adjacency list:

```
graph[0] = [1, 2]
graph[1] = [0, 2]
graph[2] = [1, 0]
graph[3] = [4]
graph[4] = [3]
graph[5] = [6]
graph[6] = [5]
graph[7] = []
```

Initial state: `vis = [F, F, F, F, F, F, F, F]`, `count = 0`.

### Step B: Main loop

**i = 0.** `vis[0]` is `False`. New component.

- `count = 1`.
- Call `helper(0)`.
  - `vis[0] = True`. Neighbors of 0: `[1, 2]`.
  - Neighbor 1 is not visited. Call `helper(1)`.
    - `vis[1] = True`. Neighbors of 1: `[0, 2]`.
    - Neighbor 0 is visited. Skip.
    - Neighbor 2 is not visited. Call `helper(2)`.
      - `vis[2] = True`. Neighbors of 2: `[1, 0]`.
      - Neighbor 1 is visited. Skip.
      - Neighbor 0 is visited. Skip.
      - Return to `helper(1)`.
    - Return to `helper(0)`.
  - Neighbor 2 is visited. Skip.
  - Return to the main loop.

State: `vis = [T, T, T, F, F, F, F, F]`, `count = 1`.

**i = 1.** `vis[1]` is `True`. Skip.
**i = 2.** `vis[2]` is `True`. Skip.

**i = 3.** `vis[3]` is `False`. New component.

- `count = 2`.
- Call `helper(3)`.
  - `vis[3] = True`. Neighbors of 3: `[4]`.
  - Neighbor 4 is not visited. Call `helper(4)`.
    - `vis[4] = True`. Neighbors of 4: `[3]`.
    - Neighbor 3 is visited. Skip. Return.
  - Return.

State: `vis = [T, T, T, T, T, F, F, F]`, `count = 2`.

**i = 4.** `vis[4]` is `True`. Skip.

**i = 5.** `vis[5]` is `False`. New component.

- `count = 3`.
- Call `helper(5)`.
  - `vis[5] = True`. Neighbors of 5: `[6]`.
  - Neighbor 6 is not visited. Call `helper(6)`.
    - `vis[6] = True`. Neighbors of 6: `[5]`.
    - Neighbor 5 is visited. Skip. Return.
  - Return.

State: `vis = [T, T, T, T, T, T, T, F]`, `count = 3`.

**i = 6.** `vis[6]` is `True`. Skip.

**i = 7.** `vis[7]` is `False`. New component.

- `count = 4`.
- Call `helper(7)`.
  - `vis[7] = True`. Neighbors of 7: `[]`. The loop does nothing. Return.

State: `vis = [T, T, T, T, T, T, T, T]`, `count = 4`.

### Step C: Summary table

| i | `vis[i]` before | Action | `count` after | Vertices marked |
|---|-----------------|--------|---------------|-----------------|
| 0 | False | Start DFS | 1 | 0, 1, 2 |
| 1 | True | Skip | 1 | none |
| 2 | True | Skip | 1 | none |
| 3 | False | Start DFS | 2 | 3, 4 |
| 4 | True | Skip | 2 | none |
| 5 | False | Start DFS | 3 | 5, 6 |
| 6 | True | Skip | 3 | none |
| 7 | False | Start DFS | 4 | 7 |

### Result

The function returns **4**. This is the same as the four components that we found in Section 1.

---

## 6. Other Test Cases

| V | edges | Output | Reason |
|---|-------|--------|--------|
| 4 | `[(0,1),(1,2),(2,3)]` | 1 | All vertices connect in one line. |
| 5 | `[]` | 5 | No edges. Each vertex is its own component. |
| 0 | `[]` | 0 | The graph has no vertices. |

---

## 7. Key Points

- The number of DFS starts in the main loop equals the number of connected components.
- The `vis` list gives two benefits. It stops infinite loops, and it stops the program from counting a vertex two times.
- BFS gives the same answer. Only the way that we visit the vertices changes.
- Union-Find (Disjoint Set Union) is another method. It also solves this problem in near O(V + E) time.
