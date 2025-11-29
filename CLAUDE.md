# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

YARS (Yet Another Reddit Scraper) is a Python package for scraping Reddit posts, comments, user data, and media without requiring official API keys. It uses Reddit's public `.json` endpoints.

## Commands

### Run the example
```bash
uv run example/example.py
```

### Install dependencies (first time setup)
```bash
pip install uv
uv sync
```

### Run pre-commit hooks manually
```bash
pre-commit run --all-files
```

### Linting and formatting (via pre-commit)
- **black**: Code formatting
- **ruff**: Linting
- **pycln**: Remove unused imports
- **codespell**: Spell checking

## Architecture

### Core Package (`src/yars/`)

- **`yars.py`**: Main `YARS` class with scraping methods:
  - `search_reddit()` / `search_subreddit()`: Search posts by query
  - `scrape_post_details()`: Get post content and all comments (recursive)
  - `scrape_user_data()`: Fetch user's recent posts/comments
  - `fetch_subreddit_posts()`: Get posts by category (hot/top/new) with pagination

- **`sessions.py`**: `RandomUserAgentSession` extends `requests.Session` to inject random user agents per request

- **`agents.py`**: Contains 7500+ browser user-agent strings for rotation

- **`utils.py`**: Helper functions:
  - `display_results()`: Colorful JSON output via Pygments
  - `download_image()`: Download media files
  - `export_to_json()` / `export_to_csv()`: Data export

### Key Patterns

- All HTTP requests use exponential backoff retry (5 retries, status codes 429/5xx)
- Random delays between paginated requests (1-2 seconds) to avoid rate limiting
- Proxy support via `YARS(proxy="http://...")` constructor argument
- Logging to `YARS.log` file

### Reddit API Conventions

- Posts are `t3` kind, comments are `t1` kind
- Pagination uses `after` parameter with post fullnames
- Comments can be nested recursively via `replies` field

## Important Notes

- Use rotating proxies to avoid IP bans from Reddit
- The `osint.py` module uses MetaAI for user analysis (separate from core functionality)
