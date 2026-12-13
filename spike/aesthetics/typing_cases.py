"""Static checks for the color parameter type."""

import numpy as np
from aesthetics import col, resolve_color

resolve_color("Scatter", "steelblue", None)
resolve_color("Scatter", (0.1, 0.2, 0.3), None)
resolve_color("Scatter", col("species"), None)
resolve_color("Scatter", np.array([1.0, 2.0]), None)
resolve_color("Scatter", [1.0, 2.0], None)

resolve_color("Scatter", 3, None)  # expect-error
resolve_color("Scatter", None, None)  # expect-error
