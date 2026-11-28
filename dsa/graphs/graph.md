# Graph Data Structure

This document uses Simplified Technical English (ASD-STE100).
Each sentence has one idea. Descriptive sentences have 25 words or fewer.

---

## 1. What Is a Graph?

A graph is a data structure. It shows how things connect to each other.

A graph has two parts:

- **Vertex** (plural: vertices). A vertex is one item. It is also called a **node**.
- **Edge**. An edge is a link between two vertices.

We write a graph as **G = (V, E)**.

- V is the set of vertices.
- E is the set of edges.

### Example

Vertices: A, B, C, D, E
Edges: A-B, A-C, B-D, C-D, D-E

```
    A ------- B
    |         |
    |         |
    C ------- D ------- E
```

### Basic Terms

| Term | Meaning |
|------|---------|
| Vertex (node) | One item in the graph. |
| Edge | A link between two vertices. |
| Adjacent | Two vertices that share one edge. |
| Degree | The number of edges on one vertex. |
| Path | A sequence of vertices. Each pair of neighbors has an edge. |
| Cycle | A path that starts and ends at the same vertex. |
| Weight | A number on an edge. It can show cost, distance, or time. |

In the example above, vertex D has degree 3. D connects to B, C, and E.

### How to Store a Graph in Python

**Adjacency list.** Each vertex has a list of its neighbors.

```python
graph = {
    "A": ["B", "C"],
    "B": ["A", "D"],
    "C": ["A", "D"],
    "D": ["B", "C", "E"],
    "E": ["D"],
}
```

**Adjacency matrix.** A table shows if an edge exists. 1 means yes. 0 means no.

```
     A  B  C  D  E
A  [ 0  1  1  0  0 ]
B  [ 1  0  0  1  0 ]
C  [ 1  0  0  1  0 ]
D  [ 0  1  1  0  1 ]
E  [ 0  0  0  1  0 ]
```

Use an adjacency list for a graph with few edges. It uses less memory.

---

## 2. Types of Graphs

Graphs have different types. One graph can be of more than one type.
Each type below has a definition, properties, a drawing, and rules.

### Rule Notation

- **A ⇒ B** means: if A is true, then B is true.
- **A ⇏ B** means: if A is true, B is not always true.
- A one-way rule does not work in the opposite direction.

---

### 2.1 Undirected Graph

**Definition.** An edge has no direction. The edge works in both directions.

**Properties:**

- Edge A-B is the same as edge B-A.
- The adjacency matrix is symmetric.
- Each vertex has one degree value.
- The sum of all degrees is 2 × (number of edges).

```
    A ------- B
    |         |
    C ------- D
```

**Example:** A friendship on a social network. If A is a friend of B, B is a friend of A.

---

### 2.2 Directed Graph (Digraph)

**Definition.** An edge has a direction. It goes from one vertex to another.

**Properties:**

- Edge A→B is not the same as edge B→A.
- Each vertex has an **in-degree** (edges that enter) and an **out-degree** (edges that leave).
- The sum of all in-degrees = the sum of all out-degrees = number of edges.
- The adjacency matrix is not always symmetric.

```
    A ------> B
    ^         |
    |         v
    C <------ D
```

**Example:** A follower on a social network. A can follow B and B does not follow A.

---

### 2.3 Weighted Graph

**Definition.** Each edge has a number. The number is the weight.

**Properties:**

- The weight can show distance, cost, time, or capacity.
- A weighted graph can be directed or undirected.
- A path has a total weight. It is the sum of the edge weights.
- The shortest path is the path with the lowest total weight. It is not always the path with the fewest edges.

```
         4
    A ------- B
    |         |
  2 |         | 5
    |         |
    C ------- D
         1
```

Path A-C-D has weight 2 + 1 = 3. Path A-B-D has weight 4 + 5 = 9.

**Rule:** Weighted ⇏ Directed. Directed ⇏ Weighted.

---

### 2.4 Unweighted Graph

**Definition.** All edges have the same value. No edge has a weight.

**Properties:**

- Each edge counts as 1.
- The shortest path is the path with the fewest edges.
- Breadth-First Search (BFS) finds the shortest path.

```
    A ------- B
    |         |
    C ------- D
```

---

### 2.5 Cyclic Graph

**Definition.** The graph has at least one cycle. A cycle starts and ends at the same vertex.

**Properties:**

- A path can return to its start vertex.
- Search algorithms must track visited vertices. If not, they loop forever.

```
    A ------> B
    ^         |
    |         v
    D <------ C
```

Cycle: A → B → C → D → A.

**Rules:**

- Cyclic ⇒ the graph has 3 or more edges in a simple undirected cycle.
- A cyclic graph can be directed. A cyclic graph can be undirected.
- **Directed ⇏ Cyclic.** A directed graph is not always cyclic.
- **Undirected ⇏ Cyclic.** An undirected graph is not always cyclic.
- A graph with no cycle is acyclic.

---

### 2.6 Acyclic Graph

**Definition.** The graph has no cycle.

**Properties:**

- No path returns to its start vertex.
- An undirected acyclic graph is a **forest**.
- A connected undirected acyclic graph is a **tree**.
- A directed acyclic graph is a **DAG**.

**Rule:** Cyclic and acyclic are opposite types. A graph is only one of the two.

---

### 2.7 Directed Acyclic Graph (DAG)

**Definition.** The graph has directed edges and has no cycle.

**Properties:**

- A DAG has at least one **topological order**. In this order, each edge goes from an earlier vertex to a later vertex.
- A graph has a topological order **if and only if** it is a DAG.
- A DAG has at least one vertex with in-degree 0.

```
    A ------> B ------> D
    |                   ^
    v                   |
    C ------------------+
```

Topological order: A, B, C, D.

**Rules:**

- DAG ⇒ Directed.
- DAG ⇒ Acyclic.
- **Directed ⇏ DAG.** A directed graph with a cycle is not a DAG.
- **Acyclic ⇏ DAG.** An undirected tree is acyclic. It is not a DAG, because it is not directed.

---

### 2.8 Connected Graph

**Definition.** An undirected graph is connected if a path exists between each pair of vertices.

**Properties:**

- You can reach each vertex from each other vertex.
- A connected graph with n vertices has at least n − 1 edges.
- A graph that is not connected has two or more **components**.

```
Connected:               Not connected (2 components):

    A ------- B              A ------- B       D ------- E
    |         |
    C ------- D                  C
```

**Rules:**

- Tree ⇒ Connected.
- **Connected ⇏ Tree.** A connected graph can have a cycle.
- **Connected ⇏ Complete.** A connected graph does not need all possible edges.

---

### 2.9 Strongly Connected Graph

**Definition.** A directed graph is strongly connected if a directed path exists from each vertex to each other vertex.

**Properties:**

- Each vertex reaches each other vertex by following edge directions.
- A strongly connected graph with 2 or more vertices always has a cycle.
- A directed graph that is not strongly connected has **strongly connected components** (SCCs).

```
    A ------> B
    ^         |
    |         v
    D <------ C
```

**Rules:**

- Strongly connected (2 or more vertices) ⇒ Cyclic.
- **Cyclic ⇏ Strongly connected.** A graph can have one cycle and also have vertices outside the cycle.
- Strongly connected ⇒ Weakly connected.
- **Weakly connected ⇏ Strongly connected.**

> A directed graph is **weakly connected** if the graph is connected when you ignore edge directions.

---

### 2.10 Complete Graph

**Definition.** An edge exists between each pair of vertices.

**Properties:**

- A complete graph with n vertices is called K<sub>n</sub>.
- It has n × (n − 1) / 2 edges (undirected).
- Each vertex has degree n − 1.

```
K4:
    A ------- B
    | \     / |
    |  \   /  |
    |   \ /   |
    |   / \   |
    |  /   \  |
    | /     \ |
    C ------- D
```

K4 has 4 vertices and 6 edges.

**Rules:**

- Complete ⇒ Connected.
- **Connected ⇏ Complete.**
- Complete (3 or more vertices) ⇒ Cyclic.

---

### 2.11 Tree

**Definition.** A tree is a connected, undirected, acyclic graph.

**Properties:**

- A tree with n vertices has exactly n − 1 edges.
- Exactly one path exists between each pair of vertices.
- If you add one edge, you make a cycle.
- If you remove one edge, the tree is not connected.

```
          A
         / \
        B   C
       / \
      D   E
```

**Rules:**

- Tree ⇒ Graph.
- **Graph ⇏ Tree.** Most graphs are not trees.
- Tree ⇒ Connected, Acyclic, Undirected.
- Tree ⇒ Bipartite.

---

### 2.12 Bipartite Graph

**Definition.** You can divide the vertices into two sets. Each edge connects one vertex from set X to one vertex from set Y. No edge connects two vertices of the same set.

**Properties:**

- You can color the vertices with 2 colors. No edge connects two vertices of the same color.
- A bipartite graph has no cycle of odd length.

```
    Set X       Set Y

     A --------- 1
     |  \
     B ---\----- 2
           \
     C ------+-- 3
```

Edges: A-1, A-2, B-2, C-3.

**Rules:**

- Bipartite ⇔ no odd-length cycle. This rule works in both directions.
- Tree ⇒ Bipartite.
- **Bipartite ⇏ Tree.** A bipartite graph can have an even cycle.
- Complete graph K<sub>n</sub> with n ≥ 3 ⇒ not bipartite.

---

### 2.13 Planar Graph

**Definition.** You can draw the graph on a flat surface. No edges cross each other.

**Properties:**

- A graph is planar if a drawing exists with no crossing edges.
- Euler's formula for a connected planar graph: V − E + F = 2. F is the number of faces.

**Rules:**

- Tree ⇒ Planar.
- K<sub>4</sub> ⇒ Planar. K<sub>5</sub> ⇒ not planar.
- **Planar ⇏ Tree.**

---

### 2.14 Multigraph and Self-Loop

**Definition.** A multigraph has two or more edges between the same pair of vertices. A self-loop is an edge from a vertex to itself.

```
    A ====== B        A ⟲   (self-loop on A)
```

**Properties:**

- A simple graph has no multiple edges and no self-loops.
- A self-loop is a cycle of length 1.

**Rule:** A graph with a self-loop ⇒ Cyclic.

---

### 2.15 Sparse and Dense Graphs

| Type | Meaning | Best storage |
|------|---------|--------------|
| Sparse | E is much smaller than V². | Adjacency list |
| Dense | E is near V². | Adjacency matrix |

---

### 2.16 Summary of Conditional Rules

| Statement | True? | Reason |
|-----------|-------|--------|
| Cyclic graph can be directed. | Yes | A directed cycle is a cycle. |
| Directed graph is cyclic. | Not always | A DAG is directed and has no cycle. |
| Tree is connected. | Always | A tree has a path between each pair of vertices. |
| Connected graph is a tree. | Not always | A connected graph can have a cycle. |
| Tree is bipartite. | Always | A tree has no cycle. |
| Bipartite graph is a tree. | Not always | A bipartite graph can have an even cycle. |
| Complete graph is connected. | Always | Each pair of vertices has an edge. |
| Connected graph is complete. | Not always | Some edges can be missing. |
| Strongly connected graph is cyclic. | Always (2 or more vertices) | Each vertex reaches each other vertex and returns. |
| Cyclic graph is strongly connected. | Not always | Some vertices can be outside the cycle. |
| DAG is directed. | Always | The definition of a DAG needs directed edges. |
| Acyclic graph is a DAG. | Not always | An undirected acyclic graph is not directed. |
| Weighted graph is directed. | Not always | A weighted graph can be undirected. |
| Odd cycle ⇒ not bipartite. | Always | Two colors are not enough for an odd cycle. |

### Type Relationship Diagram

```
                       Graph
                         |
        +----------------+----------------+
        |                |                |
   Undirected        Directed          Weighted
        |                |           (can be either)
        |                |
   +----+-----+     +----+------+
   |          |     |           |
 Cyclic   Acyclic  Cyclic     Acyclic
   |          |     |           |
   |    (connected) |          DAG
   |          |     |
   |        Tree    Strongly connected
   |                (2 or more vertices)
 Complete
```

---

## 3. Real-World Applications of Graphs

Each application below has three parts: the problem, the graph model, and the solution.

### 3.1 Maps and Navigation (GPS)

**Problem.** A driver must find the fastest route from one place to another place.

**Graph model.**

- Vertex = road junction or city.
- Edge = road segment.
- Weight = travel time or distance.
- Type = weighted graph. It is directed when a road is one-way.

**Solution.**

1. Use **Dijkstra's algorithm** or **A\* search**.
2. The algorithm starts at the source vertex.
3. It selects the vertex with the lowest total weight.
4. It updates the total weight of the neighbors.
5. It stops when it reaches the destination.

```
   Home --5--> Mall --3--> Office
     |                       ^
     +----------10-----------+

Route 1: Home → Mall → Office = 8  (shortest)
Route 2: Home → Office         = 10
```

---

### 3.2 Social Networks

**Problem.** The system must suggest new friends. It must also find groups of users.

**Graph model.**

- Vertex = user.
- Edge = friendship (undirected) or follow (directed).

**Solution.**

1. For friend suggestions, find the **friends of friends**. Use BFS with depth 2.
2. Rank the suggestions by the number of mutual friends.
3. For group detection, find **connected components** or use community detection.

```
   You --- Ana --- Ben
    |
   Carl                Ben is a friend of Ana.
                       Ana is your friend.
                       Suggest Ben to You.
```

---

### 3.3 Task Scheduling and Build Systems

**Problem.** Some tasks need other tasks to finish first. The system must find a valid order.

**Graph model.**

- Vertex = task (or course, or software package).
- Directed edge A → B = task A must finish before task B starts.
- Type = DAG.

**Solution.**

1. Use **topological sorting**.
2. Find the vertices with in-degree 0. Run these tasks first.
3. Remove the finished tasks and their edges.
4. Repeat until no task remains.
5. If tasks remain and none has in-degree 0, a cycle exists. The schedule is not possible.

```
   Math101 ---> Math201 ---> Math301
                   |
                   +------> Physics201

Valid order: Math101, Math201, Math301, Physics201
```

Tools such as `make`, `npm`, and `pip` use this method to install packages in the correct order.

---

### 3.4 Computer Networks and the Internet

**Problem.** A data packet must go from one computer to another computer. The route must be fast and must avoid broken links.

**Graph model.**

- Vertex = router or computer.
- Edge = network link.
- Weight = delay or bandwidth cost.

**Solution.**

1. Routers use **OSPF**. OSPF uses Dijkstra's algorithm.
2. **RIP** uses the Bellman-Ford algorithm.
3. If a link fails, the router removes the edge. It calculates a new path.

---

### 3.5 Recommendation Systems

**Problem.** A shop must suggest products that a user will probably like.

**Graph model.**

- Two sets of vertices: users and products. This is a **bipartite graph**.
- Edge = the user bought or rated the product.

**Solution.**

1. Find users who bought the same products as you.
2. Find other products that these users bought.
3. Suggest these products to you.

```
   Users          Products

   You   ------- Book A
   Sam   ------- Book A
   Sam   ------- Book B     Sam bought A and B. You bought A.
                            Suggest Book B to You.
```

---

### 3.6 Web Search and Page Ranking

**Problem.** A search engine must show the most important web pages first.

**Graph model.**

- Vertex = web page.
- Directed edge A → B = page A has a link to page B.

**Solution.**

1. Use the **PageRank** algorithm.
2. Each page has a score.
3. A page gets a high score when many pages with high scores link to it.
4. The algorithm repeats the score update until the scores do not change.
5. The search engine shows the pages with the highest scores first.

---

### 3.7 Detecting Deadlocks in Operating Systems

**Problem.** Two or more processes wait for each other. No process can continue.

**Graph model.**

- Vertex = process or resource.
- Directed edge P → R = process P waits for resource R.
- Directed edge R → P = resource R is held by process P.

**Solution.**

1. Look for a **cycle** in the graph with depth-first search (DFS).
2. A cycle means a deadlock exists.
3. The operating system stops one process in the cycle to remove the deadlock.

```
   P1 ---waits---> R1
   ^                |
   |             held by
 held by            |
   |                v
   R2 <---waits--- P2

Cycle: P1 → R1 → P2 → R2 → P1. This is a deadlock.
```

---

### 3.8 Map Coloring and Exam Timetables

**Problem.** The system must assign a color or a time slot. Two connected items must not have the same value.

**Graph model.**

- Vertex = region or exam.
- Edge = two regions share a border, or two exams share a student.

**Solution.**

1. Use **graph coloring**.
2. Give each vertex a color that no neighbor has.
3. Each color is one time slot.
4. Use the lowest number of colors. This gives the lowest number of time slots.

---

### 3.9 Finding the Cheapest Network (Minimum Spanning Tree)

**Problem.** A company must connect all offices with cable. The total cable cost must be as low as possible.

**Graph model.**

- Vertex = office.
- Edge = possible cable route.
- Weight = cost of the cable.

**Solution.**

1. Use **Kruskal's algorithm** or **Prim's algorithm**.
2. The result is a **minimum spanning tree**.
3. The tree connects all offices with n − 1 cables. It has the lowest total cost.
4. A tree has no cycle. No cable is wasted.

---

### 3.10 Summary Table

| Application | Graph type | Main algorithm |
|-------------|-----------|----------------|
| GPS navigation | Weighted, directed | Dijkstra, A\* |
| Social network | Undirected or directed | BFS, community detection |
| Task scheduling | DAG | Topological sort |
| Computer network | Weighted, undirected | Dijkstra, Bellman-Ford |
| Recommendation | Bipartite | Traversal, similarity |
| Web search | Directed | PageRank |
| Deadlock detection | Directed | DFS cycle detection |
| Map coloring | Undirected, planar | Graph coloring |
| Cable network design | Weighted, undirected | Kruskal, Prim |

---

## Quick Reference

- A graph = vertices + edges.
- Direction, weight, and cycles define the type of a graph.
- Many type relations work in one direction only. Check the rule before you assume the opposite.
- Select the algorithm that matches the problem and the graph type.
