"""Count the connected components in an undirected graph (DFS approach).

Time complexity : O(V + E)
Space complexity: O(V + E)  (adjacency list + visited list + recursion stack)
"""


class Solution:
    def helper(self, src, graph, vis):
        """Visit src and each vertex that can be reached from src (DFS)."""
        # Mark the current starting node as visited
        vis[src] = True
        for nbr in graph[src]:
            if not vis[nbr]:
                self.helper(nbr, graph, vis)

    def countConnected(self, V, edges):
        """Return the number of connected components.

        V     -- number of vertices (labelled 0 to V-1)
        edges -- list of (u, v) pairs. Each pair is an undirected edge.
        """
        # Build undirected adjacency list
        graph = [[] for _ in range(V)]
        for u, v in edges:
            graph[u].append(v)
            graph[v].append(u)

        vis = [False] * V
        count = 0
        for i in range(V):
            if not vis[i]:
                # A new unvisited vertex starts a new component
                count += 1
                self.helper(i, graph, vis)

        return count


if __name__ == "__main__":
    solution = Solution()

    # Example 1 (used in the write-up): 4 components
    # {0, 1, 2}, {3, 4}, {5, 6}, {7}
    V1 = 8
    edges1 = [(0, 1), (1, 2), (2, 0), (3, 4), (5, 6)]
    print("Example 1:", solution.countConnected(V1, edges1))  # expected 4

    # Example 2: one component (all vertices connected in a line)
    V2 = 4
    edges2 = [(0, 1), (1, 2), (2, 3)]
    print("Example 2:", solution.countConnected(V2, edges2))  # expected 1

    # Example 3: no edges, so each vertex is its own component
    V3 = 5
    edges3 = []
    print("Example 3:", solution.countConnected(V3, edges3))  # expected 5

    # Example 4: empty graph
    print("Example 4:", solution.countConnected(0, []))  # expected 0
