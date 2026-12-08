from collections.abc import Iterator
from typing import TypedDict


class Dimension(TypedDict):
    length: int


class WidthDimension(TypedDict):
    width: int


class Rectangle:
    """
    Iterable rectangle.

    Iteration order is deterministic:
        1. {"length": length}
        2. {"width": width}
    """

    __slots__ = ("length", "width")

    def __init__(self, length: int, width: int) -> None:
        # bool is a subclass of int, but is not a meaningful dimension here.
        if isinstance(length, bool) or not isinstance(length, int):
            raise TypeError("length must be an int")
        if isinstance(width, bool) or not isinstance(width, int):
            raise TypeError("width must be an int")
        if length <= 0 or width <= 0:
            raise ValueError("length and width must be positive integers")

        self.length = length
        self.width = width

    def __iter__(self) -> Iterator[dict[str, int]]:
        # A generator makes each call to iter(rect) independent and repeatable.
        yield {"length": self.length}
        yield {"width": self.width}

    def __repr__(self) -> str:
        return f"Rectangle(length={self.length}, width={self.width})"
