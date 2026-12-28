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
            "stop"
        ]

        if command not in valid_commands:
            print("Invalid navigation command:", command)
            return

        self.commands.append(command)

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
            "sensors": sensor_readings
        }

    # Get current robot information
    def get_robot_state(self):

        return self.robot_state