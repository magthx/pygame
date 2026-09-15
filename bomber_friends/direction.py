from enum import Enum


class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    @property
    def column_delta(self):
        return self.value[0]

    @property
    def row_delta(self):
        return self.value[1]
