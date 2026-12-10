"""Validate common input formats with regular expressions."""

import ipaddress
import re
from datetime import date as calendar_date

EMAIL_PATTERN = re.compile(
    r"[A-Za-z0-9_%+\-]+(?:\.[A-Za-z0-9_%+\-]+)*"
    r"@(?:[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?\.)+[A-Za-z]{2,}"
)
PHONE_PATTERN = re.compile(r"(?:\+?380|0)[0-9]{9}")
DATE_PATTERN = re.compile(r"(?P<day>[0-9]{2})\.(?P<month>[0-9]{2})\.(?P<year>[0-9]{4})")
USERNAME_PATTERN = re.compile(r"[A-Za-z][A-Za-z0-9_]{4,19}")
IP_PATTERN = re.compile(r"(?:[0-9]{1,3}\.){3}[0-9]{1,3}")


def validate_email(email: str) -> bool:
    return EMAIL_PATTERN.fullmatch(email) is not None


def validate_phone(phone: str) -> bool:
    return PHONE_PATTERN.fullmatch(phone) is not None


def validate_date(date: str) -> bool:
    match = DATE_PATTERN.fullmatch(date)
    if match is None:
        return False

    parts = {name: int(value) for name, value in match.groupdict().items()}
    try:
        calendar_date(**parts)
    except ValueError:
        return False
    return True


def validate_username(username: str) -> bool:
    return USERNAME_PATTERN.fullmatch(username) is not None


def validate_ip(ip: str) -> bool:
    if IP_PATTERN.fullmatch(ip) is None:
        return False

    try:
        ipaddress.IPv4Address(ip)
    except ValueError:
        return False
    return True
