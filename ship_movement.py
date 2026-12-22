"""Very slow, coupled idle drift for the heavy Fortress hull."""
import math


class ShipMovement:
    """One low-frequency float shared by position; the hull never tilts.

    The engine anchor and mounted weapons consume this same world position.
    A ~45 second cycle avoids the independent x/y/rotation waves that made
    the Fortress feel like a small craft in choppy water.
    """

    def __init__(self):
        self.time = 0.0
        self.float_amplitude = 0.42
        self.drift_amplitude = 0.12
        self.float_speed = 0.14
        self.tilt_amplitude = 0.0  # retained for callers inspecting movement tuning
        self.offset_x = 0.0
        self.offset_y = 0.0
        self.angle = 0.0

    def update(self, dt):
        self.time += max(0.0, float(dt))
        phase = self.time * self.float_speed
        # A tiny coupled lateral drift and vertical float from the same phase.
        self.offset_x = math.sin(phase) * self.drift_amplitude
        self.offset_y = math.sin(phase) * self.float_amplitude
        self.angle = 0.0

    def get_position(self, base_x, base_y):
        return (base_x + self.offset_x, base_y + self.offset_y)

    def get_angle(self):
        return 0.0
