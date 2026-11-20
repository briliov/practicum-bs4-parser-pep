"""Module for project utils."""

import logging
from collections.abc import Sequence
from typing import Any

from bs4 import BeautifulSoup, Tag
from prettytable import PrettyTable
from requests import RequestException, Response
from requests_cache import CachedSession

from exceptions import ParserFindTagException


def get_response(session: CachedSession, url: str) -> Response | None:
    """Returns response from CachedSession."""
    try:
        response = session.get(url)
        response.encoding = 'utf-8'
        return response
    except RequestException:
        logging.exception(
            f'Возникла ошибка при загрузке страницы {url}',
            stack_info=True,
        )


def find_tag(soup: BeautifulSoup | Tag, tag: str, attrs=None) -> Tag:
    """Returns Tag from BeautifulSoup | Tag."""
    searched_tag: Tag | None = soup.find(tag, attrs=(attrs or {}))
    if searched_tag is None:
        error_msg = f'Не найден тег {tag} {attrs}'
        logging.error(error_msg, stack_info=True)
        raise ParserFindTagException(error_msg)
    return searched_tag
