"""YARS Command Line Interface."""
from __future__ import annotations

import warnings

# Suppress urllib3 warning about LibreSSL on macOS
warnings.filterwarnings("ignore", message=".*urllib3.*OpenSSL.*")

import json
from typing import Optional

import typer

from .yars import YARS
from .utils import display_results, export_to_json, export_to_csv

app = typer.Typer(
    name="yars",
    help="Yet Another Reddit Scraper - Scrape Reddit without API keys",
    add_completion=False,
)


def get_yars(proxy: Optional[str] = None) -> YARS:
    """Create a YARS instance with optional proxy."""
    return YARS(proxy=proxy)


@app.command()
def fetch(
    subreddit: str = typer.Argument(..., help="Subreddit name (without r/)"),
    limit: int = typer.Option(10, "--limit", "-l", help="Number of posts to fetch"),
    category: str = typer.Option(
        "hot",
        "--category",
        "-c",
        help="Category: hot, top, new, userhot, usertop, usernew",
    ),
    time_filter: str = typer.Option(
        "all", "--time", "-t", help="Time filter: hour, day, week, month, year, all"
    ),
    proxy: Optional[str] = typer.Option(None, "--proxy", "-p", help="Proxy URL"),
    output: Optional[str] = typer.Option(
        None, "--output", "-o", help="Output file (supports .json or .csv)"
    ),
):
    """Fetch posts from a subreddit."""
    yars = get_yars(proxy)
    posts = yars.fetch_subreddit_posts(
        subreddit, limit=limit, category=category, time_filter=time_filter
    )

    if output:
        if output.endswith(".csv"):
            export_to_csv(posts, output)
        else:
            export_to_json(posts, output)
    else:
        display_results(posts, f"r/{subreddit} {category.upper()}")


@app.command()
def search(
    query: str = typer.Argument(..., help="Search query"),
    limit: int = typer.Option(10, "--limit", "-l", help="Number of results"),
    proxy: Optional[str] = typer.Option(None, "--proxy", "-p", help="Proxy URL"),
    output: Optional[str] = typer.Option(
        None, "--output", "-o", help="Output file (supports .json or .csv)"
    ),
):
    """Search Reddit for posts matching a query."""
    yars = get_yars(proxy)
    results = yars.search_reddit(query, limit=limit)

    if output:
        if output.endswith(".csv"):
            export_to_csv(results, output)
        else:
            export_to_json(results, output)
    else:
        display_results(results, f"SEARCH: {query}")


@app.command("search-sub")
def search_subreddit(
    subreddit: str = typer.Argument(..., help="Subreddit name (without r/)"),
    query: str = typer.Argument(..., help="Search query"),
    limit: int = typer.Option(10, "--limit", "-l", help="Number of results"),
    proxy: Optional[str] = typer.Option(None, "--proxy", "-p", help="Proxy URL"),
    output: Optional[str] = typer.Option(
        None, "--output", "-o", help="Output file (supports .json or .csv)"
    ),
):
    """Search within a specific subreddit."""
    yars = get_yars(proxy)
    results = yars.search_subreddit(subreddit, query, limit=limit)

    if output:
        if output.endswith(".csv"):
            export_to_csv(results, output)
        else:
            export_to_json(results, output)
    else:
        display_results(results, f"SEARCH r/{subreddit}: {query}")


@app.command()
def post(
    url: str = typer.Argument(..., help="Reddit post URL or permalink"),
    proxy: Optional[str] = typer.Option(None, "--proxy", "-p", help="Proxy URL"),
    output: Optional[str] = typer.Option(None, "--output", "-o", help="Output JSON file"),
):
    """Scrape a specific post's details and comments."""
    yars = get_yars(proxy)

    # Extract permalink from full URL if needed
    if "reddit.com" in url:
        permalink = url.split("reddit.com")[1]
    else:
        permalink = url

    # Remove trailing slash if present
    permalink = permalink.rstrip("/")

    details = yars.scrape_post_details(permalink)

    if details:
        if output:
            export_to_json(details, output)
        else:
            display_results(details, "POST DETAILS")
    else:
        typer.echo("Failed to scrape post details.", err=True)
        raise typer.Exit(1)


@app.command()
def user(
    username: str = typer.Argument(..., help="Reddit username"),
    limit: int = typer.Option(10, "--limit", "-l", help="Number of items to fetch"),
    proxy: Optional[str] = typer.Option(None, "--proxy", "-p", help="Proxy URL"),
    output: Optional[str] = typer.Option(
        None, "--output", "-o", help="Output file (supports .json or .csv)"
    ),
):
    """Fetch a user's recent posts and comments."""
    yars = get_yars(proxy)
    data = yars.scrape_user_data(username, limit=limit)

    if output:
        if output.endswith(".csv"):
            export_to_csv(data, output)
        else:
            export_to_json(data, output)
    else:
        display_results(data, f"USER: u/{username}")


if __name__ == "__main__":
    app()
