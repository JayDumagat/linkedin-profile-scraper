import os
from pathlib import Path
from dotenv import load_dotenv
from msgspec import Struct, field

load_dotenv()


class ScraperConfig(Struct):
    HEADLESS: bool = os.getenv("SCRAPER_HEADLESS", "True").lower() == "true"
    BROWSER_CHANNEL: str = os.getenv("SCRAPER_BROWSER_CHANNEL", "chromium")
    SLOW_MO: int = int(os.getenv("SCRAPER_SLOW_MO", 150))

    BASE_URL: str = os.getenv("SCRAPER_BASE_URL", "https://www.linkedin.com/in/")
    USER_AGENT: str = os.getenv("SCRAPER_USER_AGENT", "Mozilla/5.0...")
    WARMUP_URL: str = os.getenv("SCRAPER_WARMUP_URL", "https://www.linkedin.com")
    WAKEUP_URL: str = os.getenv("SCRAPER_WAKEUP_URL", "https://www.google.com")

    REFERER_LIST: list[str] = field(
        default_factory=lambda: os.getenv(
            "SCRAPER_REFERERS",
            "https://www.google.com/,https://www.bing.com/,https://duckduckgo.com/"
        ).split(",")
    )

    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent
    OUTPUT_DIR: Path = BASE_DIR / "output"
    LOG_DIR: Path = OUTPUT_DIR / "logs"
    SESSION_DIR: Path = OUTPUT_DIR / "session"

    MAX_RETRIES: int = int(os.getenv("SCRAPER_MAX_RETRIES", 2))
    PAGE_TIMEOUT: int = int(os.getenv("SCRAPER_PAGE_TIMEOUT", 45000))
    SELECTOR_TIMEOUT: int = int(os.getenv("SCRAPER_SELECTOR_TIMEOUT", 10000))

    PROXY_URL: str | None = os.getenv("SCRAPER_PROXY")
    WINDOW_WIDTH: int = int(os.getenv("SCRAPER_WINDOW_WIDTH", 1920))
    WINDOW_HEIGHT: int = int(os.getenv("SCRAPER_WINDOW_HEIGHT", 1080))

    @property
    def viewport(self):
        return {'width': self.WINDOW_WIDTH, 'height': self.WINDOW_HEIGHT}

    def __post_init__(self):
        for path in [self.OUTPUT_DIR, self.LOG_DIR, self.SESSION_DIR]:
            path.mkdir(parents=True, exist_ok=True)
        if not self.BASE_URL.endswith('/'):
            object.__setattr__(self, 'BASE_URL', f"{self.BASE_URL}/")


settings = ScraperConfig()