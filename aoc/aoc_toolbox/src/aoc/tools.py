from typing import Callable, Sequence, TypeVar


Data = Sequence[int]

T = TypeVar("T")
V = TypeVar("V")


def map(func: Callable[[T], V], iter: Sequence[T]) -> list[V]:
    return [func(x) for x in iter]
