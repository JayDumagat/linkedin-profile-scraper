import asyncio
import sys
import random
from playwright.async_api import async_playwright

from src.core.browser import BrowserManager
from src.core.scraper import LinkedInScraper
from src.cli.cli import parse_args, get_target_urls
from src.utils.exporter import Exporter
from src.utils.logger import logger


def show_banner():
    banner = r"""
    ====================================================
    |            LINKEDIN PROFILE SCRAPER              |
    |            Made by: Jayson Dumagat               |
    ====================================================
    """
    print(banner)
    print("QUICK TIPS:")
    print("  -u, --username  : Provide one or more usernames (e.g., -u john-doe)")
    print("  -f, --file      : Path to a txt file with one username per line")
    print("  -o, --output    : Set format to 'csv' or 'json' (default: json)")
    print("  -s, --save      : Filename to save results in output/ folder")
    print("-" * 52)
    print("Example: python main.py -u bill-gates -o csv -s gates_profile\n")


async def run():
    if len(sys.argv) == 1:
        show_banner()
        return

    args = parse_args()
    target_urls = get_target_urls(args)

    if not target_urls:
        logger.warning("No usernames found. Try 'python main.py --help' for options.")
        return

    logger.info(f"Targets identified: {len(target_urls)} profiles.")

    results = []

    try:
        async with async_playwright() as p:
            try:
                context = await BrowserManager.get_browser_context(p)
                page = await context.new_page()
                scraper = LinkedInScraper(page)
            except Exception as e:
                logger.error(f"Failed to initialize browser: {e}")
                return

            for index, url in enumerate(target_urls, 1):
                try:
                    logger.info(f"[{index}/{len(target_urls)}] Scraping: {url}")
                    profile_data = await scraper.scrape_profile(url)

                    if profile_data:
                        results.append(profile_data)
                    else:
                        logger.warning(f"No data returned for {url}")

                except Exception as e:
                    logger.error(f"Unexpected error scraping {url}: {e}")
                    continue

                if index < len(target_urls):
                    await asyncio.sleep(random.uniform(2, 5))

    except Exception as e:
        logger.critical(f"A critical error occurred: {e}")

    finally:
        if results:
            try:
                out_file = args.save if args.save else "results"
                if args.output == "csv":
                    file_name = out_file if out_file.endswith(".csv") else f"{out_file}.csv"
                    Exporter.to_csv(results, file_name)
                else:
                    file_name = out_file if out_file.endswith(".json") else f"{out_file}.json"
                    Exporter.to_json(results, file_name)

                logger.info(f"Successfully exported {len(results)} profiles.")
            except Exception as e:
                logger.error(f"Failed to export results: {e}")
        else:
            logger.info("No profiles were successfully scraped.")



if __name__ == "__main__":
    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        print("\n[!] Scraper interrupted by user (Ctrl+C). Cleaning up...")
        sys.exit(0)
    except Exception as e:
        print(f"\n[!] System Failure: {e}")
        sys.exit(1)