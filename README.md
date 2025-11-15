## Hilton Brand Fetcher

This small CLI downloads the list of Hilton brands from the official `hilton.com` brand page and prints a table with each brand name and its short description.

### Prerequisites

1. Install [uv](https://github.com/astral-sh/uv) and ensure `$HOME/.local/bin` is on your `PATH`.
2. From this project folder run `uv sync` to create the virtual environment and install dependencies (`requests`, `beautifulsoup4`).

### Usage

```bash
cd hilton_brands
uv run python main.py
```

The script fetches `https://www.hilton.com/en/brands/`, parses the brand cards (or the embedded JSON fallback), and prints a padded table containing each brand with its corresponding description.

> **Note:** Network access is required to contact `hilton.com`. If the markup changes, adjust the CSS selectors inside `main.py`.
