"""Output handling module for displaying or saving parsed results."""

from argparse import Namespace
from collections.abc import Sequence
import csv
import datetime as dt
import logging
from pathlib import Path

from constants import BASE_DIR, DATETIME_FORMAT
from utils import create_pretty_table

logger = logging.getLogger(__name__)


def control_output(
    results: Sequence[Sequence[str]],
    cli_args: Namespace,
):
    """Route parsed results to the selected output format."""
    output: str = cli_args.output
    if output == 'pretty':
        pretty_output(results)
    elif output == 'file':
        file_output(results, cli_args)
    else:
        default_output(results)


def default_output(results: Sequence[Sequence[str]]):
    """Output data using standard printing."""
    for row in results:
        print(*row)


def pretty_output(results: Sequence) -> None:
    """Display a PrettyTable in the console from the results list."""
    if not results:
        raise ValueError('The results sequence cannot be empty.')

    table = create_pretty_table(
        field_names=results[0],
        rows=results[1:],
    )
    print(table)


def file_output(results: Sequence, cli_args: Namespace):
    """Save parsed results to a CSV file."""
    results_dir: Path = BASE_DIR / 'results'
    results_dir.mkdir(exist_ok=True)
    parser_mode: str = cli_args.mode
    now: dt.datetime = dt.datetime.now()
    now_formatted: str = now.strftime(DATETIME_FORMAT)
    file_name: str = f'{parser_mode}_{now_formatted}.csv'
    file_path: Path = results_dir / file_name
    with open(file_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerows(results)
    logger.info(f'The results file was saved: {file_path}')
