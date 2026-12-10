"""Validate password length and character requirements in one pattern."""

import re

PASSWORD_PATTERN = re.compile(
    r"(?=.*[A-Z])(?=.*[a-z])(?=.*\d)(?=.*[!@#$%^&*]).{8,64}",
    re.DOTALL,
)


def validate_password(password: str) -> bool:
    return PASSWORD_PATTERN.fullmatch(password) is not None


def main() -> None:
    for password in ("Python1!", "python1!", "Python12", "A1!bcdef"):
        print(f"{password!r}: {validate_password(password)}")


if __name__ == "__main__":
    main()
