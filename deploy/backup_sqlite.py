from __future__ import annotations

import argparse
import sqlite3
from datetime import datetime
from pathlib import Path


def backup(source: Path, destination_dir: Path) -> Path:
    if not source.exists():
        raise FileNotFoundError(f"SQLite databáze neexistuje: {source}")

    destination_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    destination = destination_dir / f"discord_bot-{timestamp}.sqlite3"

    source_connection = sqlite3.connect(source)
    destination_connection = sqlite3.connect(destination)
    try:
        source_connection.backup(destination_connection)
    finally:
        destination_connection.close()
        source_connection.close()

    with sqlite3.connect(destination) as connection:
        result = connection.execute("PRAGMA integrity_check").fetchone()[0]
    if result != "ok":
        destination.unlink(missing_ok=True)
        raise RuntimeError(f"Záloha neprošla integrity_check: {result}")

    return destination


def main() -> None:
    parser = argparse.ArgumentParser(description="Online záloha TritonBot SQLite databáze")
    parser.add_argument("--source", type=Path, default=Path("data/discord_bot.sqlite3"))
    parser.add_argument("--destination", type=Path, default=Path("backups"))
    args = parser.parse_args()

    destination = backup(args.source, args.destination)
    print(f"Záloha vytvořena: {destination}")


if __name__ == "__main__":
    main()
