"""Python documentation and PEP parser module."""

import logging
from pathlib import Path
import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag
from requests_cache import CachedSession
from tqdm import tqdm

from configs import configure_argument_parser, configure_logging
from constants import BASE_DIR, EXPECTED_STATUS, MAIN_DOC_URL, PEP_URL
from exceptions import ParserFindTagException
from outputs import control_output
from utils import (
    create_pretty_table,
    find_next_sibling,
    find_tag,
    get_response,
)

logger = logging.getLogger(__name__)


def whats_new(session: CachedSession) -> list[tuple]:
    """Parse links, titles, and authors of Python What's New articles."""
    whats_new_url = urljoin(MAIN_DOC_URL, 'whatsnew/')
    response = get_response(session, whats_new_url)
    if response is None:
        raise ConnectionError('Could not get a response from the server')
    response.encoding = 'utf-8'
    soup = BeautifulSoup(response.text, features='lxml')
    main_div: Tag = find_tag(
        soup,
        'section',
        attrs={'id': 'what-s-new-in-python'},
    )
    div_with_ul: Tag = find_tag(
        main_div,
        'div',
        attrs={'class': 'toctree-wrapper'},
    )
    sections_by_python = div_with_ul.find_all(
        'li',
        attrs={'class': 'toctree-l1'},
    )

    results: list[tuple] = [
        ('Ссылка на статью', 'Заголовок', 'Редактор, автор'),
    ]
    for section in tqdm(sections_by_python):
        version_a_tag: Tag = find_tag(section, 'a')
        if not version_a_tag.has_attr('href'):
            raise ValueError('The a tag does not contain an href attribute')
        if not isinstance(href := version_a_tag.get('href'), str):
            raise TypeError('Article link not found')
        version_link = urljoin(whats_new_url, href)
        section_response = get_response(session, version_link)
        if section_response is None:
            continue
        section_response.encoding = 'utf-8'
        soup = BeautifulSoup(section_response.text, 'lxml')
        h1: Tag = find_tag(soup, 'h1')
        dl: Tag = find_tag(soup, 'dl')
        dl_text = dl.text.replace('\n', ' ')
        results.append(
            (version_link, h1.text, dl_text),
        )
    return results


def latest_versions(session: CachedSession) -> list[tuple]:
    """Parse Python versions, their statuses, and documentation links."""
    response = get_response(session, MAIN_DOC_URL)
    if response is None:
        raise ConnectionError('Failed to receive a response from the server')
    response.encoding = 'utf-8'
    soup = BeautifulSoup(response.text, features='lxml')
    sidebar: Tag = find_tag(
        soup,
        'div',
        attrs={'class': 'sphinxsidebarwrapper'},
    )
    ul_tags = sidebar.find_all('ul')

    for ul in ul_tags:
        if 'All versions' in ul.text:
            a_tags = ul.find_all('a')
            break
    else:
        raise ParserFindTagException('List of Python versions not found')

    results: list[tuple] = [('Link to documentation', 'Version', 'Status')]
    pattern = r'Python (?P<version>\d\.\d+) \((?P<status>.*)\)'
    for a_tag in a_tags:
        if not a_tag.has_attr('href'):
            raise ValueError('The a tag does not contain an href attribute')
        if not isinstance(link := a_tag.get('href'), str):
            raise TypeError('Documentation link not found')
        text_match = re.search(pattern, a_tag.text)
        if text_match:
            version, status = text_match.groups()
        else:
            version, status = a_tag.text, ''
        results.append((link, version, status))

    return results


def download(session: CachedSession):
    """Download the Python documentation PDF (A4) archive."""
    downloads_url = urljoin(MAIN_DOC_URL, 'download.html')

    downloads_dir: Path = BASE_DIR / 'downloads'
    downloads_dir.mkdir(exist_ok=True)

    response = get_response(session, downloads_url)
    if response is None:
        raise ConnectionError('Failed to receive a response from the server')
    response.encoding = 'utf-8'

    soup = BeautifulSoup(response.text, features='lxml')
    main_div: Tag = find_tag(soup, 'div', attrs={'role': 'main'})
    if main_div:
        table: Tag = find_tag(main_div, 'table', attrs={'class': 'docutils'})
        pdf_a4_tag = find_tag(
            table,
            'a',
            {'href': re.compile(r'.+html\.zip$')},
        )
        pdf_a4_link = pdf_a4_tag.get('href', '')
        if not isinstance(pdf_a4_link, str):
            raise TypeError('Archive link not found')
        archive_url = urljoin(downloads_url, pdf_a4_link)
        filename = archive_url.split('/')[-1]
        archive_path: Path = downloads_dir / filename
        response = session.get(archive_url)
        if not response:
            raise ConnectionError(
                'Failed to receive a response from the server'
            )
        with open(archive_path, 'wb') as file:
            file.write(response.content)
        logger.info(
            'The archive has been downloaded and saved: %s', archive_path
        )


def pep(session: CachedSession):
    """Parse PEP statuses, validate them, and count totals."""
    response = get_response(session, PEP_URL)
    if not response:
        raise ConnectionError('Failed to receive a response from the server')
    response.encoding = 'utf-8'

    total_by_status: dict[str, int] = {}
    unexpected_rows: list[tuple[str, str, str]] = []

    soup: BeautifulSoup = BeautifulSoup(response.text, features='lxml')
    section_index_by_category: Tag = find_tag(
        soup=soup,
        tag='section',
        attrs={'id': 'index-by-category'},
    )
    tables = section_index_by_category.find_all('table')
    for table in tqdm(tables, desc='Parsing table PEP'):
        body: Tag = find_tag(table, 'tbody')
        tr_tags = body.find_all('tr')

        for tr_tag in tr_tags:
            status_td = find_tag(tr_tag, 'td')
            status_td_abbr = find_tag(status_td, 'abbr')
            status = status_td_abbr.text[1:]

            pep_td = find_next_sibling(status_td, 'td')
            pep_td_a = find_tag(pep_td, 'a')
            short_pep_link: str = pep_td_a['href']
            pep_number: str = pep_td_a.text

            if not isinstance(short_pep_link, str):
                raise TypeError(f'No link found for PEP {pep_number}')
            pep_link = urljoin(PEP_URL, short_pep_link)
            pep_response = get_response(session, pep_link)

            if not pep_response:
                logger.warning(
                    logger.warning('Failed to load page %s', pep_link)
                )
                continue
            pep_response.encoding = 'utf-8'
            pep_soup: BeautifulSoup = BeautifulSoup(
                pep_response.text,
                features='lxml',
            )

            dl_tag: Tag = find_tag(
                soup=pep_soup,
                tag='dl',
                attrs={'class': 'rfc2822 field-list simple'},
            )

            status_text_node = dl_tag.find(string=re.compile(r'Status'))
            if not status_text_node:
                raise ParserFindTagException('No tag with status found')

            status_dt = status_text_node.parent
            status_dd = find_next_sibling(status_dt, 'dd')
            card_status = status_dd.text

            total_by_status[card_status] = (
                total_by_status.get(card_status, 0) + 1
            )

            if card_status not in (
                expected_statuses := EXPECTED_STATUS[status]
            ):
                expected_str = ' | '.join(expected_statuses)
                unexpected_rows.append(
                    (
                        pep_number,
                        f'{card_status}\n{pep_link}',
                        f'{expected_str}\n{PEP_URL}#:~:text={pep_number}',
                    ),
                )
    if unexpected_rows:
        unexpected_table = create_pretty_table(
            field_names=('PEP', 'CARD', 'EXPECTED'),
            rows=unexpected_rows,
            title='Unexpected statuses',
        )
        logger.info('Found unexpected statuses:\n%s', unexpected_table)

    total_by_status['Total'] = sum(total_by_status.values())
    results = [
        ('Статус', 'Количество'),
        *total_by_status.items(),
    ]
    return results


MODE_TO_FUNCTION = {
    'whats-new': whats_new,
    'latest-versions': latest_versions,
    'download': download,
    'pep': pep,
}


def main():
    """Run the parser, handle CLI arguments, and control output."""
    configure_logging()
    logger.info('Parser started!')

    arg_parser = configure_argument_parser(MODE_TO_FUNCTION.keys())
    args = arg_parser.parse_args()
    logger.info('Command line args: %s', args)

    session = CachedSession()
    if args.clear_cache:
        session.cache.clear()

    parser_mode = args.mode
    results: list[tuple] = MODE_TO_FUNCTION[parser_mode](session)

    if results is not None:
        control_output(results, args)

    logger.info('The parser has completed its work')


if __name__ == '__main__':
    main()
