# Spaceship Sharesight Formatter

Convert Spaceship Voyager unit price data to Sharesight import format.

## Features

- Fetches unit price data directly from Spaceship Voyager
- Converts to Sharesight-compatible CSV format
- Automatically limits to 990 most recent records (Sharesight's limit is 1000 rows)
- Supports all Spaceship funds: Earth, Universe, Origin, Galaxy, and Explorer
- Configurable via JSON config file

## Installation

1. Clone this repository:
```bash
git clone https://github.com/yourusername/spaceship-sharesight-formatter.git
cd spaceship-sharesight-formatter
```

2. Create and activate a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Process a single fund:
```bash
python spaceship-sharesight-formatter.py earth
```

Process multiple funds:
```bash
python spaceship-sharesight-formatter.py earth universe
```

Process all funds:
```bash
python spaceship-sharesight-formatter.py --all
```

List available funds:
```bash
python spaceship-sharesight-formatter.py --list
```

## Output

The script generates CSV files named `sharesight_{fund}.csv` with the format:
```
date,price
2024-07-01,1.272256
2024-07-02,1.278037
```

These files can be uploaded directly to Sharesight for unit price tracking.

## Configuration

Edit `config.json` to modify:
- Fund URLs
- Fund names
- Maximum number of rows (default: 990)

## Requirements

- Python 3.7+
- requests
- docopt

## License

MIT
