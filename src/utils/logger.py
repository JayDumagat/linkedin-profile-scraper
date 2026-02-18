import logging
import datetime
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler

def setup_logger(name="scraper"):
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    if logger.hasHandlers():
        logger.handlers.clear()

    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.INFO)
    ch.setFormatter(logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s",
        "%H:%M:%S"
    ))
    logger.addHandler(ch)

    try:
        base_dir = Path("output")
        log_dir = base_dir / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.datetime.now().strftime("%d%m%y_%H%M%S")
        log_file = log_dir / f"{timestamp}_{name}.log"

        fh = RotatingFileHandler(
            log_file,
            maxBytes=5 * 1024 * 1024,  # 5MB
            backupCount=5,
            encoding="utf-8"
        )
        fh.setLevel(logging.DEBUG)
        fh.setFormatter(logging.Formatter(
            "%(asctime)s | %(levelname)s | [%(name)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        ))
        logger.addHandler(fh)

    except (PermissionError, OSError) as e:
        logger.error(f"Failed to initialize file logging (Permission/IO Error): {e}")
        logger.warning("Proceeding with console-only logging.")
    except Exception as e:
        logger.error(f"Unexpected error during logger setup: {e}")

    return logger

logger = setup_logger()