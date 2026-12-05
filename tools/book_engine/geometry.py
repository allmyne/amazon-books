"""All coordinates use PDF points from the top left of the exported canvas."""

from dataclasses import dataclass
from math import isfinite

from .workspace import require

PT = 72
# Measurement precision only. It is not a printing tolerance.
EPS = 0.001


def number(value, where, minimum=0):
    require(type(value) in (int, float) and isfinite(value) and value >= minimum,
            "geometry.number", where, value, f"finite number >= {minimum}")
    return value


def rectangle(value, where):
    require(isinstance(value, (list, tuple)) and len(value) == 4,
            "geometry.rectangle", where, value, "[left, top, right, bottom]")
    x0, y0, x1, y1 = [number(v, where) for v in value]
    require(x1 > x0 and y1 > y0, "geometry.rectangle", where, value, "positive width and height")
    return x0, y0, x1, y1


def contains(outer, inner):
    return all(a <= b + EPS for a, b in zip(outer[:2], inner[:2])) and all(
        a >= b - EPS for a, b in zip(outer[2:], inner[2:]))


def equal(left, right):
    return len(left) == len(right) and all(abs(a - b) <= EPS for a, b in zip(left, right))


@dataclass(frozen=True)
class Geometry:
    trim_width: float
    trim_height: float
    bleed: float
    trim_safe: float
    kdp_inside: float
    kdp_outside: float
    center_min: float

    @property
    def width(self):
        return self.trim_width + self.bleed

    @property
    def height(self):
        return self.trim_height + 2 * self.bleed

    @property
    def media(self):
        return 0, 0, self.width, self.height

    def trim(self, page):
        x = self.bleed if page % 2 == 0 else 0
        return x, self.bleed, x + self.trim_width, self.height - self.bleed

    def safe(self, page):
        outside = max(self.trim_safe + self.bleed, self.kdp_outside)
        inside = max(self.trim_safe, self.kdp_inside, self.center_min / 2)
        left, right = (outside, inside) if page % 2 == 0 else (inside, outside)
        return left, outside, self.width - right, self.height - outside

    @property
    def gutter(self):
        return self.safe(2)[2], self.width + self.safe(3)[0]
