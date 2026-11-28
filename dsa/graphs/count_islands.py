"""Count the islands in a grid (DFS flood fill, 8 directions).

'L' = land, 'W' = water.
An island is a group of land cells. Two land cells are in the same
island if they touch each other in any of 8 directions
(up, down, left, right, and the 4 diagonals).

Time complexity : O(R * C)  (each cell is visited a constant number of times)
Space complexity: O(R * C)  (recursion stack in the worst case)

NOTE: The program changes the grid. It sets each visited land cell to 'W'.
"""


class Solution:
    def helper(self, i, j, grid):
        # Stop if the cell is outside the grid or is water
        if i < 0 or j < 0 or i >= len(grid) or j >= len(grid[0]) or grid[i][j] == 'W':
            return
        # Sink the land cell so that we do not visit it again
        grid[i][j] = 'W'
        self.helper(i - 1, j, grid)      # up
        self.helper(i - 1, j + 1, grid)  # up-right
        self.helper(i, j + 1, grid)      # right
        self.helper(i + 1, j + 1, grid)  # down-right
        self.helper(i + 1, j, grid)      # down
        self.helper(i + 1, j - 1, grid)  # down-left
        self.helper(i, j - 1, grid)      # left
        self.helper(i - 1, j - 1, grid)  # up-left

    def countIslands(self, grid):
        count = 0
        for i in range(len(grid)):
            for j in range(len(grid[0])):
                if grid[i][j] == 'L':
                    # A land cell that we did not sink starts a new island
                    count += 1
                    self.helper(i, j, grid)
        return count


if __name__ == "__main__":
    def run(name, grid):
        # Copy the grid. The function changes the grid that it receives.
        copy = [row[:] for row in grid]
        print(name, Solution().countIslands(copy))

    # Example 1 (used in the write-up): 3 islands
    grid1 = [
        ['L', 'L', 'W', 'W', 'W'],
        ['W', 'L', 'W', 'W', 'L'],
        ['W', 'W', 'W', 'L', 'L'],
        ['L', 'W', 'L', 'W', 'W'],
    ]
    run("Example 1:", grid1)  # expected 3

    # Example 2: all water
    run("Example 2:", [['W', 'W'], ['W', 'W']])  # expected 0

    # Example 3: all land
    run("Example 3:", [['L', 'L'], ['L', 'L']])  # expected 1

    # Example 4: land cells that touch only by a corner are one island
    run("Example 4:", [['L', 'W'], ['W', 'L']])  # expected 1

    # Example 5: empty grid is not used because grid[0] does not exist.
    # Add a check "if not grid: return 0" if empty input is possible.
