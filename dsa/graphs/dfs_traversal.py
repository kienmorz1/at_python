"""DFS traversal of a whole graph (all components) using an adjacency list.

Time complexity : O(V + E)
Space complexity: O(V) for the visited list, the answer list, and the recursion stack
"""


class Solution:
    def __init__(self):
        # Stores the vertices in the order that DFS visits them
        self.ans = []

    def helper(self, src, graph, vis):
        """Visit src, record it, then go deeper to each unvisited neighbor."""
        vis[src] = True
        self.ans.append(src)
        for nbr in graph[src]:
            if not vis[nbr]:
                self.helper(nbr, graph, vis)

    def dfs(self, adj):
        """Return the DFS visit order. adj[i] is the neighbor list of vertex i."""
        vis = [False] * len(adj)
        for i in range(len(adj)):
            # The graph can have many components. Start a DFS in each one.
            if not vis[i]:
                self.helper(i, adj, vis)
        return self.ans


if __name__ == "__main__":
    # NOTE: self.ans is created in __init__. Make a new Solution for each
    # call. If you reuse one object, the old answer stays in the list.

    # Example 1 (used in the write-up): two components
    #   0 - 1 - 3 - 4      5 - 6
    #   |       |
    #   +-- 2 --+
    adj1 = [
        [1, 2],     # 0
        [0, 3],     # 1
        [0, 3],     # 2
        [1, 2, 4],  # 3
        [3],        # 4
        [6],        # 5
        [5],        # 6
    ]
    print("Example 1:", Solution().dfs(adj1))  # [0, 1, 3, 2, 4, 5, 6]

    # Example 2: a line graph
    adj2 = [[1], [0, 2], [1, 3], [2]]
    print("Example 2:", Solution().dfs(adj2))  # [0, 1, 2, 3]

    # Example 3: no edges
    adj3 = [[], [], []]
    print("Example 3:", Solution().dfs(adj3))  # [0, 1, 2]

    # Example 4: empty graph
    print("Example 4:", Solution().dfs([]))  # []
