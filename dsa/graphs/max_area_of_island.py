"""Find the area of the largest island in a grid (DFS, 4 directions).

1 = land, 0 = water.
An island is a group of land cells. Two land cells are in the same
island if they touch in 4 directions (up, down, left, right).
The area of an island is the number of land cells in it.
If the grid has no land, the answer is 0.

Time complexity : O(R * C)
Space complexity: O(R * C)  (recursion stack in the worst case)

NOTE: The program changes the grid. It sets each visited land cell to 0.
"""


class Solution(object):
    def dfs(self, i, j, grid):
        """Sink the island that contains (i, j). Return the number of cells sunk."""
        # Stop if the cell is outside the grid or is water
        if i < 0 or j < 0 or i >= len(grid) or j >= len(grid[0]) or grid[i][j] == 0:
            return 0
        # Sink the land cell so that we do not count it again
        grid[i][j] = 0
        up = self.dfs(i - 1, j, grid)
        down = self.dfs(i + 1, j, grid)
        left = self.dfs(i, j - 1, grid)
        right = self.dfs(i, j + 1, grid)
        # The cells from the 4 directions + this cell
        return up + down + left + right + 1

    def maxAreaOfIsland(self, grid):
        """
        :type grid: List[List[int]]
        :rtype: int
        """
        ans = 0
        for i in range(len(grid)):
            for j in range(len(grid[0])):
                if grid[i][j] == 1:
                    size = self.dfs(i, j, grid)
                    ans = max(ans, size)
        return ans


if __name__ == "__main__":
    def run(name, grid):
        # Copy the grid. The function changes the grid that it receives.
        copy = [row[:] for row in grid]
        print(name, Solution().maxAreaOfIsland(copy))

    # Example 1 (used in the write-up): islands of area 3, 5, and 1
    grid1 = [
        [1, 1, 0, 0, 0],
        [1, 0, 0, 1, 1],
        [0, 0, 0, 1, 0],
        [1, 0, 1, 1, 0],
    ]
    run("Example 1:", grid1)  # expected 5

    # Example 2: all water
    run("Example 2:", [[0, 0], [0, 0]])  # expected 0

    # Example 3: all land
    run("Example 3:", [[1, 1, 1], [1, 1, 1]])  # expected 6

    # Example 4: cells that touch only by a corner are NOT one island here
    run("Example 4:", [[1, 0], [0, 1]])  # expected 1 (two islands of area 1)

    # An empty grid ([]) fails at grid[0]. Add "if not grid: return 0"
    # if empty input is possible.
