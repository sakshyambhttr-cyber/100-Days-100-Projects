"""Offset-based pagination helper."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Generic, Sequence, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class Page(Generic[T]):
    items: list[T]
    page: int
    per_page: int
    total_items: int
    total_pages: int
    has_prev: bool
    has_next: bool


def paginate(items: Sequence[T], page: int = 1, per_page: int = 10) -> Page[T]:
    if page < 1 or per_page < 1:
        raise ValueError("page and per_page must be >= 1")
    total_items = len(items)
    total_pages = max(1, math.ceil(total_items / per_page))
    start = (page - 1) * per_page
    end = start + per_page
    return Page(
        items=list(items[start:end]),
        page=page,
        per_page=per_page,
        total_items=total_items,
        total_pages=total_pages,
        has_prev=page > 1,
        has_next=page < total_pages,
    )
