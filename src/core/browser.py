import os
import asyncio
import random
from playwright.async_api import Playwright, Error as PlaywrightError
from src.config.settings import settings
from src.utils.logger import logger


class BrowserManager:

    @staticmethod
    async def get_browser_context(playwright: Playwright, headless: bool = None):

        is_headless = headless if headless is not None else settings.HEADLESS
        session_path = str(settings.SESSION_DIR)

        is_first_run = not os.path.exists(os.path.join(session_path, "Default"))

        try:
            os.makedirs(session_path, exist_ok=True)
        except Exception as e:
            logger.error(f"Critical error creating session directory: {e}")
            session_path = "./temp_session"
            os.makedirs(session_path, exist_ok=True)

        logger.info(f"Initializing Browser (Headless: {is_headless})")

        launch_args = {
            "headless": is_headless,
            "channel": settings.BROWSER_CHANNEL,
            "args": [
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                f"--window-size={settings.WINDOW_WIDTH},{settings.WINDOW_HEIGHT}",
                "--disable-infobars",
                "--disable-dev-shm-usage",
            ]
        }

        if settings.PROXY_URL:
            launch_args["proxy"] = {"server": settings.PROXY_URL}

        for attempt in range(settings.MAX_RETRIES):
            try:
                context = await playwright.chromium.launch_persistent_context(
                    user_data_dir=session_path,
                    user_agent=settings.USER_AGENT,
                    viewport=settings.viewport,
                    slow_mo=settings.SLOW_MO,
                    **launch_args
                )

                await context.add_init_script(
                    "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
                )

                if is_first_run:
                    await BrowserManager._warmup_session(context)
                    is_first_run = False

                logger.debug("Browser context created successfully.")
                return context

            except PlaywrightError as e:
                if "user data directory is already in use" in str(e).lower():
                    logger.warning(f"Session locked (Attempt {attempt + 1}). Cleaning SingletonLock...")
                    lock_file = os.path.join(session_path, "SingletonLock")
                    if os.path.exists(lock_file):
                        try:
                            os.remove(lock_file)
                        except Exception:
                            pass
                    await asyncio.sleep(1)
                else:
                    logger.error(f"Playwright launch error: {e}")
                    if attempt == settings.MAX_RETRIES - 1:
                        raise e

            except Exception as e:
                logger.error(f"Unexpected error during browser launch: {str(e)}")
                if attempt == settings.MAX_RETRIES - 1:
                    raise

        return None

    @staticmethod
    async def _warmup_session(context):

        logger.info(f"Performing warmup via {settings.WARMUP_URL}...")
        page = await context.new_page()
        try:
            await page.goto(settings.WAKEUP_URL, wait_until="domcontentloaded")
            await asyncio.sleep(random.uniform(1, 2))

            await page.goto(settings.WARMUP_URL, wait_until="networkidle", timeout=60000)

            await asyncio.sleep(random.uniform(3, 5))
            logger.info("Session warmup complete.")

        except Exception as e:
            logger.warning(f"Warmup non-fatal error: {e}")
        finally:
            await page.close()