"""Static checks for the spec pattern: public signatures, Unpack keywords, frozen fields."""

import numpy as np
from specs import Axis, Line, Panel

x = np.arange(3.0)
line = Line(x, x, label="a", line_color="red", line_width=2.0, line_style="dashed")
line2: Line = line.label("b").line_color("blue")
panel: Panel = Panel(title="A").add(line, line2).x_label("t").title("B")
axis: Axis = Axis(label="t").limits(0, None)

Line(x, x, line_colour="red")  # expect-error
Line(x, x, line_style="dashdotted")  # expect-error
Line(x, x, line_width="thick")  # expect-error
Line(x)  # expect-error
Line(x, x, "label")  # expect-error
Panel().title(3)  # expect-error
Panel().add(axis)  # expect-error
line.color("red")  # expect-error
line._label = "x"  # expect-error
