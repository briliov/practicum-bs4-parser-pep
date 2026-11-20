import csv
import datetime as dt
import logging
from argparse import Namespace
from collections.abc import Sequence
from pathlib import Path

from prettytable import PrettyTable

from constants import BASE_DIR, DATETIME_FORMAT


def control_output(
    results: Sequence[Sequence[str]],
    cli_args: Namespace,
):
    """
    Determines the method of output by command line argument and outputs
    the data for printing.
    """
    output: str = cli_args.output
    if output == 'pretty':
        pretty_output(results)
    elif output == 'file':
        file_output(results, cli_args)
    else:
        default_output(results)


def default_output(results: Sequence[Sequence[str]]):
    """Outputs data using normal printing."""
    for row in results:
        print(*row)


def pretty_output(results: Sequence) -> None:
    """Display a PrettyTable in the console from the results list."""
    print(table)


def file_output(results: Sequence, cli_args: Namespace):
    results_dir: Path = BASE_DIR / 'results'
    results_dir.mkdir(exist_ok=True)
    parser_mode: str = cli_args.mode
    now: dt.datetime = dt.datetime.now()
    now_formatted: str = now.strftime(DATETIME_FORMAT)
    file_name: str = f'{parser_mode}_{now_formatted}.csv'
    file_path: Path = results_dir / file_name
    with open(file_path, 'w', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerows(results)
    logging.info(f'Файл с результатами был сохранен: {file_path}')
