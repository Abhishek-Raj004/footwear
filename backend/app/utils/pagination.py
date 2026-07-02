from math import ceil
from typing import Generic, Sequence, TypeVar

from pydantic import BaseModel, ConfigDict

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    model_config = ConfigDict(from_attributes=True)

    items: list[T]
    page: int
    page_size: int
    total_items: int
    total_pages: int


def paginate(items: Sequence[T], page: int, page_size: int) -> PaginatedResponse[T]:
    total_items = len(items)
    total_pages = ceil(total_items / page_size) if total_items else 1
    start = (page - 1) * page_size
    end = start + page_size
    return PaginatedResponse[T](
        items=list(items[start:end]),
        page=page,
        page_size=page_size,
        total_items=total_items,
        total_pages=total_pages,
    )
