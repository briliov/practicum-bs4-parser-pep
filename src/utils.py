"""Module for project utils."""

from __future__ import annotations

from collections.abc import Sequence
import logging
from typing import Any

from bs4 import BeautifulSoup, Tag
from prettytable import PrettyTable
from requests import RequestException, Response
from requests_cache import CachedSession

from exceptions import ParserFindTagException

logger = logging.getLogger(__name__)


def get_response(session: CachedSession, url: str):
    """Return response from CachedSession."""
    try:
        response: Response = session.get(url, timeout=10)
        response.raise_for_status()
        response.encoding = 'utf-8'
        return response
    except RequestException:
        logger.exception(
            f'An error occurred while loading the page {url}',
            stack_info=True,
        )


def find_tag(soup: BeautifulSoup | Tag, tag: str, attrs=None) -> Tag:
    """Return Tag from BeautifulSoup | Tag."""
    searched_tag: Tag | None = soup.find(tag, attrs=(attrs or {}))
    if searched_tag is None:
        error_msg = f'Не найден тег {tag} {attrs}'
        logger.error(error_msg, stack_info=True)
        raise ParserFindTagException(error_msg)
    return searched_tag


def find_next_sibling(tag: Tag, sibling_tag: str, attrs=None) -> Tag:
    """Return next sibling Tag from Tag."""
    searched_tag: Tag | None = tag.find_next_sibling(sibling_tag, attrs=attrs)
    if searched_tag is None:
        error_msg = f'Next sibling tag {sibling_tag} {attrs} not found'
        logger.error(error_msg, stack_info=True)
        raise ParserFindTagException(error_msg)
    return searched_tag


def create_pretty_table(
    field_names: Sequence[str],
    rows: Sequence[Sequence[Any]],
    title: str | None = None,
    align: str = 'l',
) -> PrettyTable:
    """Create and configure a PrettyTable object."""
    table = PrettyTable()
    table.field_names = field_names
    if title:
        table.title = title
    table.align = align
    table.add_rows(rows)
    return table


def get_soup(
    session: CachedSession, url: str, features: str = 'lxml'
) -> BeautifulSoup:
    """Fetch URL and return parsed BeautifulSoup object."""
    response = get_response(session, url)
    if response is None:
        raise ConnectionError('Could not get a response from the server')
    response.encoding = 'utf-8'
    return BeautifulSoup(response.text, features=features)
