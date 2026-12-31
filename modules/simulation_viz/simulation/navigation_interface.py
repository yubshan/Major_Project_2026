
class NavigationInterface:

    def __init__(self):
        self.commands = []
        self.robot_state = {}

    # Receive command from navigation module
    def submit_command(self, command):

        valid_commands = [
            "move_forward",
            "turn_left",
            "turn_right",
            "stop",
            "rescue",
             "extinguish"
        ]

        if command not in valid_commands:
            print("Invalid navigation command:", command)
            return False

        self.commands.append(command)
        return True

    # Get next command
    def get_next_command(self):

        if self.commands:
            return self.commands.pop(0)

        return None

    # Share robot position and sensor information
    def update_robot_state(self, robot, sensor_readings):

        self.robot_state = {
            "position": {
                "row": robot.grid_row,
                "col": robot.grid_col
            },
            "direction": robot.angle,
            "is_moving": robot.is_moving,
            "sensors": {
                "front": sensor_readings["front"],
                "front_left": sensor_readings["front_left"],
                "front_right": sensor_readings["front_right"]
            }
        }

    # Get current robot information
    def get_robot_state(self):
        return self.robot_state

    def get_robot_position(self):
        return self.robot_state.get("position", {})

    def get_sensor_readings(self):
        return self.robot_state.get("sensors", {})

    def get_robot_direction(self):
        return self.robot_state.get("direction")
