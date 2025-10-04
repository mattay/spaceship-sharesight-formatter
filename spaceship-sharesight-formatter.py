#!/usr/bin/env python3
"""Spaceship Voyager to Sharesight CSV Formatter

Usage:
  spaceship-sharesight-formatter.py <fund>...
  spaceship-sharesight-formatter.py --all
  spaceship-sharesight-formatter.py --list
  spaceship-sharesight-formatter.py -h | --help
  spaceship-sharesight-formatter.py --version

Arguments:
  <fund>        One or more fund names: earth, universe, origin, galaxy, explorer

Options:
  -a --all      Process all funds
  -l --list     List available funds
  -h --help     Show this screen
  --version     Show version

Examples:
  spaceship-sharesight-formatter.py earth
  spaceship-sharesight-formatter.py earth universe
  spaceship-sharesight-formatter.py --all
"""

import csv
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

import requests
from docopt import docopt

__version__ = "1.0.0"

CONFIG_FILE = "config.json"


def load_config() -> Dict[str, Any]:
    """Load configuration from config.json file.

    Returns:
        Dictionary containing configuration
    """
    config_path = Path(__file__).parent / CONFIG_FILE

    if not config_path.exists():
        print(f"Error: Config file '{CONFIG_FILE}' not found")
        sys.exit(1)

    with open(config_path, "r") as f:
        return json.load(f)


def fetch_csv(url: str) -> str:
    """Fetch CSV data from a URL.

    Args:
        url: The URL to fetch from

    Returns:
        CSV data as string

    Raises:
        requests.RequestException: If fetch fails
    """
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.text


def parse_csv(csv_data: str) -> List[Dict[str, str]]:
    """Parse CSV data into list of dictionaries.

    Args:
        csv_data: Raw CSV string

    Returns:
        List of row dictionaries
    """
    lines = csv_data.strip().split("\n")
    reader = csv.DictReader(lines)
    return list(reader)


def format_date(date_string: str) -> str:
    """Format ISO date string to YYYY-MM-DD.

    Args:
        date_string: ISO format date string

    Returns:
        Formatted date string
    """
    date = datetime.fromisoformat(date_string.replace("Z", "+00:00"))
    return date.strftime("%Y-%m-%d")


def format_price(price: str) -> str:
    """Format price to up to 6 decimal places, removing trailing zeros.

    Args:
        price: Price value as string

    Returns:
        Formatted price string
    """
    num = float(price)
    formatted = f"{num:.6f}"
    return formatted.rstrip("0").rstrip(".")


def convert_to_sharesight(rows: List[Dict[str, str]], max_rows: int) -> str:
    """Convert parsed CSV rows to Sharesight format.

    Args:
        rows: List of parsed CSV rows
        max_rows: Maximum number of rows to include

    Returns:
        Formatted CSV string for Sharesight
    """
    # Take the most recent max_rows records
    recent_rows = rows[-max_rows:] if len(rows) > max_rows else rows

    output_lines = ["date,price"]

    for row in recent_rows:
        date = format_date(row["date"])
        price = format_price(row["unitPrice"])
        output_lines.append(f"{date},{price}")

    return "\n".join(output_lines)


def process_fund(fund_name: str, config: Dict[str, Any]) -> None:
    """Process a single fund and save to file.

    Args:
        fund_name: Name of the fund to process
        config: Configuration dictionary
    """
    funds = config["funds"]

    if fund_name not in funds:
        print(f"✗ Unknown fund: {fund_name}")
        print(f"  Available funds: {', '.join(funds.keys())}")
        return

    fund_config = funds[fund_name]

    try:
        print(f"Fetching {fund_config['name']}...")
        csv_data = fetch_csv(fund_config["url"])

        print(f"Parsing data...")
        rows = parse_csv(csv_data)

        max_rows = config["max_rows"]
        print(f"Total rows: {len(rows)}")
        print(f"Taking most recent {min(len(rows), max_rows)} rows...")

        output = convert_to_sharesight(rows, max_rows)

        # Handle output directory
        output_dir = Path(config.get("output_directory", ".")).expanduser()
        output_dir.mkdir(parents=True, exist_ok=True)

        filename = output_dir / f"sharesight_{fund_name}.csv"

        with open(filename, "w") as f:
            f.write(output)

        print(f"✓ Saved to {filename}")
        print()

    except requests.RequestException as e:
        print(f"✗ Error fetching data: {e}")
        print()
    except Exception as e:
        print(f"✗ Error processing {fund_name}: {e}")
        print()


def list_funds(config: Dict[str, Any]) -> None:
    """List all available funds.

    Args:
        config: Configuration dictionary
    """
    print("Available funds:")
    print()
    for fund_id, fund_data in config["funds"].items():
        print(f"  {fund_id:10s} - {fund_data['name']}")
    print()


def main():
    """Main entry point."""
    arguments = docopt(__doc__, version=f"Spaceship Formatter {__version__}")

    config = load_config()

    if arguments["--list"]:
        list_funds(config)
        return

    print("Spaceship Voyager to Sharesight Formatter")
    print("=" * 45)
    print()

    if arguments["--all"]:
        funds_to_process = list(config["funds"].keys())
    else:
        funds_to_process = arguments["<fund>"]

    for fund in funds_to_process:
        process_fund(fund, config)

    print("Done!")


if __name__ == "__main__":
    main()
