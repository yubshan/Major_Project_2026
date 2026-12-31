
"""
Requirement:
Thread-safe FIFO sensor queue shared between Simulation and Navigation.

Simulation & Visualization:
    Generates sensor packets and pushes them into the queue.

Navigation:
    Retrieves sensor packets and updates the occupancy grid.
"""

from queue import Queue, Empty

from shared.sensor_format import validate_sensor_packet


# Shared thread-safe FIFO queue
sensor_queue = Queue()


def push_sensor_packet(packet):
    """
    Add a validated sensor packet to the queue.

    This operation does not wait for Navigation to process the packet.
    """
    if not validate_sensor_packet(packet):
        raise ValueError("Cannot queue an invalid sensor packet")

    sensor_queue.put(packet)


def pop_sensor_packet(block=False, timeout=None):
    """
    Retrieve the oldest sensor packet.

    Returns:
        dict: Sensor packet if available.
        None: If the queue is empty and block=False.
    """
    try:
        return sensor_queue.get(block=block, timeout=timeout)
    except Empty:
        return None


def get_queue_size():
    """Return the current number of waiting packets."""
    return sensor_queue.qsize()
