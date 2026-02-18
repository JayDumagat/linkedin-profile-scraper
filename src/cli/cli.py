import argparse
import os
from src.config.settings import settings
from src.utils.logger import logger


def parse_args():
    parser = argparse.ArgumentParser(
        description="LinkedIn Profile Scraper CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    # Input Options
    group = parser.add_argument_group("Input Sources")
    group.add_argument(
        "-u", "--username",
        nargs="+",
        help="One or more LinkedIn usernames (e.g., 'jayson-dumagat')"
    )
    group.add_argument(
        "-f", "--file",
        type=str,
        help="Path to a .txt file containing usernames (one per line)"
    )

    # Output Options
    output = parser.add_argument_group("Output Configuration")
    output.add_argument(
        "-o", "--output",
        choices=["json", "csv"],
        default="json",
        help="Format to save the results (default: json)"
    )
    output.add_argument(
        "-s", "--save",
        type=str,
        help="Custom filename to save the output (default: results)"
    )

    return parser.parse_args()


def get_target_urls(args):
    usernames = []

    if args.username:
        usernames.extend(args.username)

    if args.file:
        try:
            file_path = os.path.abspath(args.file)
            if os.path.exists(file_path):
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    file_usernames = [line.strip() for line in f if line.strip()]
                    usernames.extend(file_usernames)
                    logger.info(f"Loaded {len(file_usernames)} usernames from {args.file}")
            else:
                logger.error(f"Input file not found: {file_path}")
        except Exception as e:
            logger.error(f"Error: Could not read file {args.file}. Reason: {e}")

    unique_usernames = list(dict.fromkeys(filter(None, usernames)))

    if not unique_usernames:
        return []

    urls = []
    for u in unique_usernames:
        raw_input = u.strip().rstrip('/')

        if "linkedin.com/in/" in raw_input:
            slug = raw_input.split("linkedin.com/in/")[-1].split('?')[0]
        else:
            slug = raw_input

        final_url = f"{settings.BASE_URL}{slug}"
        urls.append(final_url)

    return urls