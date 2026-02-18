import httpx
import time
from protego import Protego
from urllib.parse import urlparse
from src.utils.logger import logger


class RobotsManager:
    _cache = {}
    CACHE_DURATION = 86400

    @classmethod
    async def can_scrape(cls, url: str, user_agent: str = "TechnicalExercise/1.0") -> bool:

        parsed_url = urlparse(url)
        domain = f"{parsed_url.scheme}://{parsed_url.netloc}"
        robots_url = f"{domain}/robots.txt"

        current_time = time.time()

        # Check if we have a fresh cached version
        if domain in cls._cache:
            parser, expiry = cls._cache[domain]
            if current_time > expiry:
                logger.debug(f"Robots.txt expired for {domain}, re-fetching...")
                del cls._cache[domain]
            else:
                return cls._check_rules(parser, user_agent, url)

        try:
            async with httpx.AsyncClient(follow_redirects=True) as client:
                headers = {"User-Agent": user_agent}
                response = await client.get(robots_url, timeout=5.0, headers=headers)

                if response.status_code == 200:
                    parser = Protego.parse(response.text)
                    cls._cache[domain] = (parser, current_time + cls.CACHE_DURATION)
                    logger.debug(f"Cached robots.txt for {domain}")
                elif response.status_code in [401, 403]:
                    logger.error(f"Access Denied to robots.txt for {domain}. Assuming DISALLOW.")
                    return False
                else:
                    return True
        except Exception as e:
            logger.warning(f"Network error on robots.txt: {e}. Defaulting to ALLOW.")
            return True

        return cls._check_rules(cls._cache[domain][0], user_agent, url)

    @staticmethod
    def _check_rules(parser, user_agent: str, url: str) -> bool:
        is_allowed = parser.can_fetch(user_agent, url)

        if not is_allowed:
            logger.error(f"Robots.txt violation for [{user_agent}] at: {url}")

        return is_allowed