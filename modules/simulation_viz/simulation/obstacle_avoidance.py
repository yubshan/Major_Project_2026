
from constants import TILE_WALL, TILE_RUBBLE


class ObstacleAvoidance:

    def __init__(self, safe_distance=1.0):
        self.safe_distance = safe_distance

    def should_stop(self, sensor_readings):

        front_reading = sensor_readings["front"]

        front_distance = front_reading["distance"]
        front_status = front_reading["status"]

        if front_status == "Outside map":
            return True

        if front_status in ("Wall detected", "Rubble detected"):
            if front_distance <= self.safe_distance:
                return True

        return False

    def choose_turn(self, sensor_readings):

        left_reading = sensor_readings["front_left"]
        right_reading = sensor_readings["front_right"]

        left_distance = left_reading["distance"]
        right_distance = right_reading["distance"]

        left_safe = (
            left_reading["status"] == "Clear"
            or (
                left_reading["status"] != "Outside map"
                and left_distance > self.safe_distance
            )
        )

        right_safe = (
            right_reading["status"] == "Clear"
            or (
                right_reading["status"] != "Outside map"
                and right_distance > self.safe_distance
            )
        )

        if left_safe and right_safe:
            if left_distance >= right_distance:
                return "left"
            return "right"

        elif left_safe:
            return "left"

        elif right_safe:
            return "right"

        return "back"

    def is_rear_clear(self, robot, map_data):

        directions = {
            0: (0, -1),
            90: (1, 0),
            180: (0, 1),
            270: (-1, 0)
        }

        row_change, col_change = directions[robot.angle]

        rear_row = robot.grid_row + row_change
        rear_col = robot.grid_col + col_change

        if not (
            0 <= rear_row < map_data["rows"]
            and 0 <= rear_col < map_data["cols"]
        ):
            return False

        rear_tile = map_data["tiles"][rear_row][rear_col]

        return rear_tile not in (TILE_WALL, TILE_RUBBLE)
