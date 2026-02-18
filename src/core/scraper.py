import asyncio
import random
from playwright.async_api import Page, TimeoutError, Error as PlaywrightError
from src.core.parser import ProfileParser
from src.core.robots import RobotsManager
from src.config.settings import settings
from src.utils.logger import logger


class LinkedInScraper:
    def __init__(self, page: Page):
        self.page = page

    async def _simulate_human_behavior(self):
        try:
            for _ in range(random.randint(2, 4)):
                await self.page.mouse.move(random.randint(0, 800), random.randint(0, 600))

            for _ in range(random.randint(3, 6)):
                await self.page.mouse.wheel(0, random.randint(150, 450))
                await asyncio.sleep(random.uniform(0.6, 1.4))
        except Exception:
            pass

    async def scrape_profile(self, url: str):
        if not await RobotsManager.can_scrape(url):
            logger.warning(f"Robots.txt blocks {url}")
            return None

        for attempt in range(settings.MAX_RETRIES):
            try:
                logger.debug(f"[{attempt + 1}/{settings.MAX_RETRIES}] Navigating to {url}")

                referer = random.choice(settings.REFERER_LIST)
                await self.page.set_extra_http_headers({"Referer": referer})

                try:
                    response = await self.page.goto(
                        url,
                        wait_until="domcontentloaded",
                        timeout=settings.PAGE_TIMEOUT
                    )
                except TimeoutError:
                    logger.error(f"Navigation Timeout on attempt {attempt + 1} for {url}")
                    continue

                if not response:
                    continue

                if response.status == 429:
                    cooldown = random.randint(60, 150)
                    logger.warning(f"Rate limited (429). Sleeping for {cooldown}s...")
                    await asyncio.sleep(cooldown)
                    continue

                if response.status >= 400:
                    logger.error(f"HTTP {response.status} Error for {url}")
                    return None

                if any(x in self.page.url for x in ["authwall", "login", "checkpoint"]):
                    logger.warning(f"Detection Wall triggered. URL: {self.page.url}")
                    if attempt == 0:
                        await asyncio.sleep(random.uniform(7, 12))
                        continue
                    return None

                try:
                    await self.page.wait_for_selector(
                        'h1.top-card-layout__title',
                        timeout=settings.SELECTOR_TIMEOUT
                    )
                    await self._simulate_human_behavior()
                except TimeoutError:
                    logger.warning(f"Target selector not found on {url}. Parsing partial page.")

                content = await self.page.content()
                data = ProfileParser.parse_html(content, url)

                if data and data.full_name != "Unknown":
                    logger.info(f"Successfully scraped: {data.full_name}")
                    return data

                logger.warning(f"Parsed data incomplete for {url}")
                return data

            except PlaywrightError as e:
                logger.error(f"Browser Error: {e}")
                await asyncio.sleep(settings.SLOW_MO / 100)  # Minor backoff
            except Exception as e:
                logger.error(f"Unexpected Scraper Error: {e}")
                return None

        return None