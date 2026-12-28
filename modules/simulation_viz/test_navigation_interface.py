
from simulation.navigation_interface import NavigationInterface


# Create navigation interface
navigation = NavigationInterface()

# Simulate commands from the Navigation module
navigation.submit_command("move_forward")
navigation.submit_command("turn_left")
navigation.submit_command("turn_right")
navigation.submit_command("stop")

# Read commands
print("\n--- NAVIGATION COMMAND TEST ---")

while True:
    command = navigation.get_next_command()

    if command is None:
        break

    print("Received command:", command)

# Test invalid command
print("\n--- INVALID COMMAND TEST ---")

result = navigation.submit_command("fly")

print("Command accepted:", result)
