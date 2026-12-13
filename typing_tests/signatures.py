"""Public signatures of Figure, Panel, Axis and Size: full names, keyword-only, typed values."""

from figwright import Axis, Figure, Limits, Panel, Size

# Accepted.
axis: Axis = Axis(label="t", limits=(0, None)).label(None).limits(high=1.5)
from_limits: Axis = Axis(limits=Limits(low=0))
panel: Panel = Panel().title("A").x_label("t").y_limits(0, None).x_axis(axis).y_axis(axis)
figure: Figure = Figure(size=(8, 4), dpi=150).title("Signal").panel(panel)
in_cm: Figure = Figure(size=Size(12, 8, unit="cm"))

# Rejected.
Axis("t")  # expect-error
Axis(lable="t")  # expect-error
Axis(limits=(0,))  # expect-error
Axis().limits("low")  # expect-error
Panel(title="A")  # expect-error
Panel().title(3)  # expect-error
Panel().x_label("t").color("red")  # expect-error
Panel().add(Axis())  # expect-error
Figure((8, 4))  # expect-error
Figure(dpi="high")  # expect-error
Figure(size=(8, 4, 2))  # expect-error
Figure().panel(Axis())  # expect-error
Size(12, 8, "cm")  # expect-error
Size(12, 8, unit="mm")  # expect-error
panel._title = "B"  # expect-error
