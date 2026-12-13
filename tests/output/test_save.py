"""Saving and exporting rendered figures."""

import io
import shutil
import subprocess
import sys
from collections.abc import Callable, Iterator
from pathlib import Path

import matplotlib as mpl
import pytest
from matplotlib import image as mimage

from figwright import Figure, Line, Scatter
from figwright.output.rendered import RenderedFigure
from figwright.spec.save import IMAGE_FORMATS

X = [0.0, 1.0, 2.0]
Y = [1.0, 3.0, 2.0]

SIGNATURES = {
    "png": b"\x89PNG",
    "svg": b"<?xml",
    "svgz": b"\x1f\x8b",
    "pdf": b"%PDF",
    "eps": b"%!PS",
    "ps": b"%!PS",
    "pgf": b"%%",
    "jpeg": b"\xff\xd8",
    "tiff": b"II*\x00",
    "webp": b"RIFF",
}

# Calls that pass wrong values on purpose, to test the runtime checks.
untyped_save: Callable[..., None] = Figure.save
untyped_to_bytes: Callable[..., bytes] = RenderedFigure.to_bytes


def figure() -> Figure:
    return Figure(size=(4, 3), dpi=50).add(Line(X, Y), Scatter(X, Y))


def pixels(png: bytes) -> tuple[int, int]:
    array = mimage.imread(io.BytesIO(png), format="png")
    return array.shape[1], array.shape[0]


# --- save ----------------------------------------------------------------------------------------


def test_save_infers_the_format_from_the_suffix(tmp_path: Path) -> None:
    for suffix, signature in [("png", b"\x89PNG"), ("svg", b"<?xml"), ("pdf", b"%PDF")]:
        path = tmp_path / f"figure.{suffix}"
        figure().save(path)
        assert path.read_bytes().startswith(signature)


def test_save_accepts_a_string_path(tmp_path: Path) -> None:
    path = tmp_path / "figure.png"
    figure().save(str(path))
    assert path.read_bytes().startswith(b"\x89PNG")


def test_format_overrides_the_suffix(tmp_path: Path) -> None:
    path = tmp_path / "figure.out"
    figure().save(path, format="svg")
    assert path.read_bytes().startswith(b"<?xml")


def test_dpi_defaults_to_the_figure_and_can_be_overridden(tmp_path: Path) -> None:
    path = tmp_path / "figure.png"
    figure().save(path)
    assert pixels(path.read_bytes()) == (200, 150)
    figure().save(path, dpi=100)
    assert pixels(path.read_bytes()) == (400, 300)


def test_transparent_background(tmp_path: Path) -> None:
    path = tmp_path / "figure.png"
    figure().save(path, transparent=True)
    alpha = mimage.imread(path)[0, 0, 3]
    assert alpha == 0


def test_rendered_figure_save_and_figure_save_agree(tmp_path: Path) -> None:
    spec = figure()
    spec.save(tmp_path / "a.png")
    spec.render().save(tmp_path / "b.png")
    assert (tmp_path / "a.png").read_bytes() == (tmp_path / "b.png").read_bytes()


def test_unknown_save_keyword_suggests_the_closest_name(tmp_path: Path) -> None:
    expected = (
        r"Figure\.save\(\) got an unknown keyword 'transparnt'\. Did you mean 'transparent'\?"
    )
    with pytest.raises(TypeError, match=expected):
        untyped_save(figure(), tmp_path / "a.png", transparnt=True)


def test_unknown_format_lists_the_valid_ones(tmp_path: Path) -> None:
    with pytest.raises(
        ValueError, match=r"Figure\.save\(format='jpg'\) is not valid\. Did you mean"
    ):
        untyped_save(figure(), tmp_path / "a.jpg", format="jpg")


def test_invalid_dpi_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match=r"Figure\.save\(dpi=0\): dpi must be a positive number"):
        figure().save(tmp_path / "a.png", dpi=0)


# --- to_bytes ------------------------------------------------------------------------------------


# PGF text is laid out by LaTeX, so writing it needs xelatex (matplotlib's default TeX system).
FORMAT_CASES = [
    pytest.param(
        name,
        marks=pytest.mark.skipif(
            name == "pgf" and shutil.which("xelatex") is None, reason="pgf needs xelatex"
        ),
    )
    for name in IMAGE_FORMATS
]


@pytest.mark.parametrize("file_format", FORMAT_CASES)
def test_to_bytes_writes_every_format(file_format: str) -> None:
    data = untyped_to_bytes(figure().render(), file_format)
    assert data.startswith(SIGNATURES[file_format])


def test_to_bytes_defaults_to_png_at_the_figure_dpi() -> None:
    data = figure().render().to_bytes()
    assert pixels(data) == (200, 150)
    assert pixels(figure().render().to_bytes(dpi=25)) == (100, 75)


def test_to_bytes_rejects_save_only_keywords() -> None:
    with pytest.raises(
        TypeError, match=r"RenderedFigure\.to_bytes\(\) got an unknown keyword 'path'"
    ):
        untyped_to_bytes(figure().render(), "png", path="a.png")


# --- isolation from global state -----------------------------------------------------------------


@pytest.fixture
def hostile_rc() -> Iterator[None]:
    """Global settings that would change the output if they leaked into saving."""
    with mpl.rc_context({"savefig.facecolor": "red", "savefig.dpi": 10, "figure.facecolor": "red"}):
        yield


@pytest.mark.usefixtures("hostile_rc")
def test_global_rcparams_do_not_leak_into_saving() -> None:
    rendered = figure().render()
    data = rendered.to_bytes()
    assert pixels(data) == (200, 150)  # not savefig.dpi=10
    red, green, blue, _ = mimage.imread(io.BytesIO(data), format="png")[0, 0]
    assert (red, green, blue) == (1, 1, 1)  # white, not savefig.facecolor=red


def test_saving_needs_no_pyplot(tmp_path: Path) -> None:
    """The 0.1 goal, as a script: render, save and display without pyplot."""
    path = tmp_path / "a.png"
    code = f"""
import sys
from figwright import Figure, Line
figure = Figure().add(Line([0, 1, 2], [1, 3, 2]))
figure.save({str(path)!r})
figure.render().to_bytes("svg")
figure._repr_mimebundle_()
sys.exit("matplotlib.pyplot" in sys.modules)
"""
    assert subprocess.run([sys.executable, "-c", code], check=False).returncode == 0
    assert path.read_bytes().startswith(b"\x89PNG")
