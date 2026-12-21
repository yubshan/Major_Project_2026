
class VisitedMap:

    def __init__(self, rows, cols):

        self.rows = rows
        self.cols = cols

        # Store visited tiles
        self.visited_tiles = set()

    def mark_visited(self, row, col):

        # Check map boundaries
        if not (
            0 <= row < self.rows
            and 0 <= col < self.cols
        ):
            return

        self.visited_tiles.add((row, col))

    def is_visited(self, row, col):

        return (row, col) in self.visited_tiles

    def get_visited_count(self):

        return len(self.visited_tiles)

    def get_unvisited_count(self):

        total_tiles = self.rows * self.cols

        return total_tiles - len(self.visited_tiles)
