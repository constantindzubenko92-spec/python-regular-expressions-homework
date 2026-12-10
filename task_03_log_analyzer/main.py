"""Parse a log file and write the analysis to JSON."""

import argparse
import ipaddress
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
LOG_PATTERN = re.compile(
    r"^(?P<date>[0-9]{4}-[0-9]{2}-[0-9]{2})[ \t]+"
    r"(?P<time>[0-9]{2}:[0-9]{2}:[0-9]{2})[ \t]+"
    r"(?P<level>[A-Z]+)[ \t]+(?P<message>[^\r\n]+)\r?$",
    re.MULTILINE,
)
IP_PATTERN = re.compile(r"(?<![\w.])(?:[0-9]{1,3}\.){3}[0-9]{1,3}(?!\w|\.[\w.])")


def find_ips(message: str) -> list[str]:
    addresses = []
    for candidate in IP_PATTERN.findall(message):
        try:
            address = ipaddress.IPv4Address(candidate)
        except ValueError:
            continue
        addresses.append(str(address))
    return addresses


def analyze_logs(text: str, selected_date: str) -> dict:
    entries = [match.groupdict() for match in LOG_PATTERN.finditer(text)]
    return {
        "entries": entries,
        "ip_addresses": [ip for entry in entries for ip in find_ips(entry["message"])],
        "level_counts": dict(Counter(entry["level"] for entry in entries)),
        "errors_and_critical": [
            entry for entry in entries if entry["level"] in {"ERROR", "CRITICAL"}
        ],
        "selected_date": selected_date,
        "entries_for_date": [entry for entry in entries if entry["date"] == selected_date],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Аналіз журналу застосунку.")
    parser.add_argument("--date", default="2026-12-03", help="Дата у форматі YYYY-MM-DD")
    parser.add_argument("--input", type=Path, default=BASE_DIR / "application.log")
    parser.add_argument("--output", type=Path, default=BASE_DIR / "logs_report.json")
    args = parser.parse_args()

    try:
        if date.fromisoformat(args.date).isoformat() != args.date:
            raise ValueError
    except ValueError:
        parser.error("--date має бути календарною датою у форматі YYYY-MM-DD")

    try:
        report = analyze_logs(args.input.read_text(encoding="utf-8"), args.date)
        args.output.write_text(
            json.dumps(report, ensure_ascii=False, indent=4) + "\n", encoding="utf-8"
        )
    except (OSError, UnicodeError) as error:
        parser.error(str(error))

    print("Статистика за рівнями:", report["level_counts"])
    print("IP-адреси:", ", ".join(report["ip_addresses"]))
    print("ERROR та CRITICAL:")
    for entry in report["errors_and_critical"]:
        print("{date} {time} {level} {message}".format(**entry))

    print(f"Повідомлення за {args.date}:")
    for entry in report["entries_for_date"]:
        print("{time} {level} {message}".format(**entry))
    print(f"Звіт збережено: {args.output.name}")


if __name__ == "__main__":
    main()
