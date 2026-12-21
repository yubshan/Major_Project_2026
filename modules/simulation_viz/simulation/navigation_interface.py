class NavigationInterface:

    def __init__(self):
        self.commands = []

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