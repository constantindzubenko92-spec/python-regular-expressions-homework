"""Clean a sample text and extract email addresses and numbers."""

import re

TEXT = """
    Hello       World!!!
    Python     is      awesome.
    Contact: test@gmail.com
    Another email: admin@example.com
    Price: 1000 UAH
    Discount: 25%"""

EMAIL_PATTERN = (
    r"(?<![\w.%+\-])[A-Za-z0-9_%+\-]+(?:\.[A-Za-z0-9_%+\-]+)*"
    r"@(?:[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?\.)+[A-Za-z]{2,}"
    r"(?![\w-]|\.[\w-])"
)
NUMBER_PATTERN = r"[0-9]+"


def clean_text(text: str) -> tuple[str, list[str], list[str]]:
    emails = re.findall(EMAIL_PATTERN, text)
    numbers = re.findall(NUMBER_PATTERN, text)

    text = re.sub(EMAIL_PATTERN, "[EMAIL HIDDEN]", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"!{2,}", "!", text)

    lines = (line.strip() for line in re.split(r"\r\n|\n|\r", text))
    return "\n".join(line for line in lines if line), emails, numbers


def main() -> None:
    cleaned, emails, numbers = clean_text(TEXT)
    print("Email:", ", ".join(emails))
    print("Числа:", ", ".join(numbers))
    print(cleaned)


if __name__ == "__main__":
    main()
