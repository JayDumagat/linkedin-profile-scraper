import csv
import msgspec
from pathlib import Path
from src.utils.logger import logger


class Exporter:
    @staticmethod
    def _get_unique_path(base_path):
        if not base_path.exists():
            return base_path

        counter = 1
        stem = base_path.stem
        suffix = base_path.suffix
        directory = base_path.parent

        while True:
            new_path = directory / f"{stem}_{counter}{suffix}"
            if not new_path.exists():
                return new_path
            counter += 1

    @staticmethod
    def _prepare_path(filename, subfolder):
        try:
            path = Path("output") / subfolder
            path.mkdir(parents=True, exist_ok=True)

            target_path = path / filename
            return Exporter._get_unique_path(target_path)
        except Exception as e:
            logger.error(f"Failed to prepare output directory: {e}")
            raise

    @classmethod
    def to_json(cls, profiles, filename="results.json"):
        try:
            full_path = cls._prepare_path(filename, "json")
            data = msgspec.json.encode(profiles)

            with open(full_path, "wb") as f:
                f.write(data)

            logger.info(f"Successfully saved JSON to {full_path}")
            return data.decode()
        except Exception as e:
            logger.error(f"Critical error exporting JSON: {e}")
            return None

    @classmethod
    def to_csv(cls, profiles, filename="results.csv"):
        if not profiles:
            logger.warning("No profiles found to export to CSV.")
            return

        try:
            full_path = cls._prepare_path(filename, "csv")
            headers = ["full_name", "headline", "location", "about", "profile_url"]

            with open(full_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=headers, extrasaction='ignore')
                writer.writeheader()
                for p in profiles:

                    row = {k: getattr(p, k, "N/A") for k in headers}
                    writer.writerow(row)

            logger.info(f"Successfully saved CSV to {full_path}")
        except PermissionError:
            logger.error(f"Permission denied: Could not write to {filename}. Is it open in another program?")
        except Exception as e:
            logger.error(f"Critical error exporting CSV: {e}")