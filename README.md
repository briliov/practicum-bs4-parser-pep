# Python & PEP Documentation Parser

<!-- TECH_STACK:START layout="inline" -->
<p>
  <a href="https://github.com/briliov?tab=repositories&topic=python"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/python.svg" alt="PYTHON" vspace="4" hspace="3"></a>
  <a href="https://github.com/briliov?tab=repositories&topic=pytest"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/pytest.svg" alt="PYTEST" vspace="4" hspace="3"></a>
  <a href="https://github.com/briliov?tab=repositories&topic=flake8"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/flake8.svg" alt="FLAKE8" vspace="4" hspace="3"></a>
  <a href="https://github.com/briliov?tab=repositories&topic=requests"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/requests.svg" alt="REQUESTS" vspace="4" hspace="3"></a>
  <a href="https://github.com/briliov?tab=repositories&topic=lxml"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/lxml.svg" alt="LXML" vspace="4" hspace="3"></a>
</p>
<!-- TECH_STACK:END -->

## About

CLI web-scraping tool built with BeautifulSoup4 for parsing official Python documentation (`docs.python.org`) and Python Enhancement Proposals (`peps.python.org`). It extracts release notes, tracks active Python versions, downloads documentation archives, validates PEP card statuses against index category tables, logs discrepancies, and exports results to the console, PrettyTable, or CSV reports.

## Tech Stack & Architecture

* **Core Language:** Python 3.13
* **HTML Parsing:** BeautifulSoup4 (`lxml` parser engine).
* **HTTP & Caching:** `requests`, `requests-cache` (`CachedSession` with on-demand cache invalidation).
* **CLI & Formatting:** `argparse`, `PrettyTable`, `tqdm` (progress bars), `csv`.
* **Logging:** Built-in `logging` module with `RotatingFileHandler` (`src/logs/parser.log`) and console stream output.
* **Testing & Code Quality:** `pytest`, verified with `flake8` adhering strictly to PEP 8 and PEP 257 standards.

The project follows a modular structure inside the `src/` directory:

* `main.py` — Core scraping modes and CLI orchestration.
* `configs.py` — Command-line argument parser and logging configuration.
* `outputs.py` — Console, `PrettyTable`, and `.csv` output formatters.
* `utils.py` — DOM traversal wrappers (`find_tag`, `find_next_sibling`), HTTP response handler, and table builder.
* `constants.py` — Target URLs, directory paths, date formats, and `EXPECTED_STATUS` mapping.
* `exceptions.py` — Custom `ParserFindTagException` class.

## How to install & Run

### Local Development Setup

1. **Clone the repository:**

   ```bash
   git clone https://github.com/briliov/bs4_parser_pep
   cd bs4_parser_pep
   ```

2. **Create and activate a virtual environment:**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies:**

   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

## Usage & Parser Modes

Run the entry point from the root directory or inside `src/` with the required positional `mode` argument:

```bash
python src/main.py <mode> [options]
```

### Available Modes

* **`whats-new`** — Parses links, titles, and authors/editors of "What's New in Python" articles:

  ```bash
  python src/main.py whats-new
  ```

* **`latest-versions`** — Collects listed Python versions, their current release statuses, and documentation links:

  ```bash
  python src/main.py latest-versions
  ```

* **`download`** — Downloads the Python documentation archive (`html.zip`) into `src/downloads/`:

  ```bash
  python src/main.py download
  ```

* **`pep`** — Scrapes all PEP documents, compares card statuses against index category tables, logs status mismatches, and counts totals by status:

  ```bash
  python src/main.py pep
  ```

### CLI Options

* `-c`, `--clear-cache` — Clears the local HTTP `requests-cache` before executing requests.
* `-o {pretty,file}`, `--output {pretty,file}` — Selects an additional output format (`pretty` renders a `PrettyTable` in the terminal; `file` saves a timestamped `.csv` report into `src/results/`).
* `-h`, `--help` — Displays the CLI help message and available arguments.

**Example with options:**

```bash
python src/main.py pep -c -o file
```

## Testing & Code Quality

1. **Run automated test suite:**

   ```bash
   pytest
   ```

2. **Run linter checks:**

   ```bash
   flake8
   ```

---

* Author: [Egor Briliov](https://github.com/briliov)
