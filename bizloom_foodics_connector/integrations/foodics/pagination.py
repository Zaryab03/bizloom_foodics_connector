"""Generic pagination helper; the adapter supplies the page-fetch callable."""

from collections.abc import Callable, Iterator

MAX_PAGES = 10000  # hard stop against runaway loops


def paginate(fetch_page: Callable[[int], tuple[list, bool]], start_page: int = 1) -> Iterator[dict]:
	"""Yield records from ``fetch_page(page) -> (records, has_more)`` until exhausted."""
	page = start_page
	for _ in range(MAX_PAGES):
		records, has_more = fetch_page(page)
		yield from records or []
		if not has_more:
			return
		page += 1
