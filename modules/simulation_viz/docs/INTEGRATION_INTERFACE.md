# Simulation Visualization – Integration Interface

## Purpose
This document defines how other project modules can access robot information from the simulation_viz module.

## Robot State

The NavigationInterface provides the following robot state:

```python
{
    "position": {
        "row": 1,
        "col": 1
    },
    "direction": 0,
    "is_moving": False,
    "sensors": {
        "front": {
            "status": "Clear",
            "distance": 4.0
        },
        "front_left": {
            "status": "Wall detected",
            "distance": 0.8
        },
        "front_right": {
            "status": "Obstacle detected",
            "distance": 0.8
        }
    }
}
```

## Available Interface Methods

- `get_robot_state()` – returns the complete robot state.
- `get_robot_position()` – returns the robot's grid position.
- `get_robot_direction()` – returns the robot's direction.
- `get_sensor_readings()` – returns all sensor readings.

## Integration Responsibilities

- Navigation module: Provides movement and turning commands.
- Decision Logic module: Uses robot position and sensor readings to make decisions.
- Simulation Visualization module: Displays the robot, environment, movement, and sensor information.

## Important

The interface is currently tested using the Pygame simulation. Final integration will require agreement between teammates on shared data formats and command conventions.