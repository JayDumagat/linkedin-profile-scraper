# LinkedIn Profile Scraper


A command-line tool for scraping publicly available LinkedIn profile data using Playwright for browser automation. Built as a technical exercise demonstrating async Python, browser stealth techniques, ethical scraping practices, and clean project architecture.

---

## Legal & Ethical Notice

This tool only accesses **publicly visible** LinkedIn profiles — no login, authentication bypass, or CAPTCHA circumvention is performed. It respects `robots.txt` rules and implements rate limiting to avoid overloading servers. Usage is consistent with the *hiQ Labs v. LinkedIn* precedent regarding publicly available data under the CFAA.

Please use responsibly and only for legitimate, non-commercial purposes.

---

## Features

- Scrapes public LinkedIn profiles without authentication
- Extracts name, location, about, experience, certifications, and projects
- Robots.txt compliance with 24-hour caching
- Anti-detection measures (stealth headers, human behavior simulation, session warmup)
- Rate limiting with randomized delays between requests
- Export to JSON or CSV
- Automatic retry with 429 / auth-wall detection
- Rotating file logs with timestamps

---

## Project Structure

```
linkedin-scraper/
├── main.py                   # Entry point
├── .env                      # Environment config (copy from .env.example)
├── requirements.txt
│
├── src/
│   ├── cli/
│   │   └── cli.py            # Argument parsing and URL construction
│   ├── config/
│   │   └── settings.py       # Centralized config via msgspec + dotenv
│   ├── core/
│   │   ├── browser.py        # Playwright browser lifecycle manager
│   │   ├── scraper.py        # Main scraping logic and retry handling
│   │   ├── parser.py         # BeautifulSoup HTML parser
│   │   └── robots.py         # Robots.txt compliance checker
│   ├── models/
│   │   └── profile.py        # Typed data models (msgspec Structs)
│   └── utils/
│       ├── exporter.py       # JSON and CSV export
│       └── logger.py         # Rotating file + console logger
│
└── output/
    ├── json/                 # JSON results saved here
    ├── csv/                  # CSV results saved here
    └── logs/                 # Timestamped log files
```

---

## Requirements

- Python 3.11+
- A Chromium-compatible browser (installed via Playwright)

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/JayDumagat/linkedin-profile-scraper.git
cd linkedin-scraper
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install the Playwright browser

```bash
playwright install chromium
```

### 5. Configure environment variables (optional)

```bash
cp .env.example .env
```

Edit `.env` to override any defaults:

```env
SCRAPER_HEADLESS=True
SCRAPER_SLOW_MO=150
SCRAPER_MAX_RETRIES=2
SCRAPER_PAGE_TIMEOUT=45000
SCRAPER_PROXY=          # Leave blank if not using a proxy
```

---

## Usage

### Scrape a single profile

```bash
python main.py -u bill-gates
```

### Scrape multiple profiles

```bash
python main.py -u bill-gates satya-nadella jensen-huang
```

### Load usernames from a file

```bash
python main.py -f usernames.txt
```

`usernames.txt` format — one username or full LinkedIn URL per line:

```
bill-gates
satya-nadella
https://www.linkedin.com/in/jensen-huang/
```

### Export as CSV instead of JSON

```bash
python main.py -u bill-gates -o csv
```

### Specify a custom output filename

```bash
python main.py -u bill-gates -o json -s gates_profile
```

Output will be saved to `output/json/gates_profile.json`.

### View all options

```bash
python main.py --help
```

---

## CLI Reference

| Flag | Description | Default |
|------|-------------|---------|
| `-u`, `--username` | One or more LinkedIn usernames or profile URLs | — |
| `-f`, `--file` | Path to a `.txt` file with one username per line | — |
| `-o`, `--output` | Output format: `json` or `csv` | `json` |
| `-s`, `--save` | Custom filename for the output file | `results` |

---

## Sample Output

### JSON

```json
[
  {
    "full_name": "Bill Gates",
    "profile_url": "https://www.linkedin.com/in/bill-gates",
    "location": "Seattle, Washington",
    "about": "Co-chair of the Bill & Melinda Gates Foundation...",
    "experiences": [],
    "certifications": [],
    "projects": [],
    "scraped_at": "2025-01-15T14:32:01.123456"
  }
]
```

### CSV

```
full_name,location,about,profile_url
Bill Gates,Seattle Washington,Co-chair of the Bill & Melinda Gates Foundation...,https://www.linkedin.com/in/bill-gates
```

---

## Configuration Reference

All settings can be overridden via environment variables or a `.env` file.

| Variable | Default | Description |
|----------|---------|-------------|
| `SCRAPER_HEADLESS` | `True` | Run browser headlessly |
| `SCRAPER_BROWSER_CHANNEL` | `chromium` | Browser channel |
| `SCRAPER_SLOW_MO` | `150` | Milliseconds between browser actions |
| `SCRAPER_MAX_RETRIES` | `2` | Retry attempts per profile |
| `SCRAPER_PAGE_TIMEOUT` | `45000` | Page load timeout (ms) |
| `SCRAPER_SELECTOR_TIMEOUT` | `10000` | Element wait timeout (ms) |
| `SCRAPER_WINDOW_WIDTH` | `1920` | Browser viewport width |
| `SCRAPER_WINDOW_HEIGHT` | `1080` | Browser viewport height |
| `SCRAPER_PROXY` | *(none)* | Proxy URL (e.g. `http://user:pass@host:port`) |

---

## How It Works

1. **CLI parsing** — Usernames and full URLs are both accepted and normalized to clean profile URLs.
2. **Robots.txt check** — Before each scrape, the tool verifies that the target URL is permitted under `robots.txt`. Results are cached for 24 hours.
3. **Browser launch** — A persistent Chromium context is initialized with stealth flags. On first run, a warmup sequence navigates to Google then LinkedIn to establish a natural session.
4. **Scraping** — Each profile page is loaded with a randomized referer header. The scraper watches for 429s and auth walls, backing off appropriately.
5. **Parsing** — BeautifulSoup extracts structured data from the loaded HTML.
6. **Export** — Results are serialized to JSON or CSV in the `output/` directory, with auto-incrementing filenames to prevent overwriting.

---

## Known Limitations

- LinkedIn's structure changes frequently — CSS selectors in `parser.py` may need updating over time.
- Profiles that require login to view will return `None` (auth wall detected).
- The free/public view of LinkedIn profiles is more limited than the authenticated view — some fields like skills and education may not always be present.
- `robots.txt` on LinkedIn disallows most automated access — this tool will log a compliance warning and skip disallowed URLs.

---

## Dependencies

| Package | Purpose |
|---------|---------|
| `playwright` | Browser automation |
| `beautifulsoup4` | HTML parsing |
| `httpx` | Async HTTP for robots.txt fetching |
| `msgspec` | Fast, typed data serialization |
| `protego` | Robots.txt parsing |
| `python-dotenv` | Environment variable loading |

---

## License

For educational and technical exercise purposes only. Not intended for commercial use or mass data collection.
