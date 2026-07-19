from dataclasses import dataclass
from math import ceil

from fastapi import Query


class Pagination:
    def __init__(
        self,
        page: int = Query(1, ge=1),
        limit: int = Query(10, ge=1, le=10),
    ):
        self.page = page
        self.limit = limit
        self.skip = (page - 1) * limit


@dataclass(frozen=True)
class PaginationMeta:
    total: int
    page: int
    limit: int
    total_pages: int
    has_next: bool
    has_prev: bool
    start_item: int
    end_item: int
    skip: int


def build_pagination_meta(total: int, page: int, limit: int) -> PaginationMeta:
    total_pages = max(ceil(total / limit), 1) if total else 1
    current_page = min(page, total_pages) if total else 1
    skip = (current_page - 1) * limit
    start_item = skip + 1 if total else 0
    end_item = min(skip + limit, total)

    return PaginationMeta(
        total=total,
        page=current_page,
        limit=limit,
        total_pages=total_pages,
        has_next=current_page < total_pages,
        has_prev=current_page > 1,
        start_item=start_item,
        end_item=end_item,
        skip=skip,
    )
