import logging
import os
import re


class SensitiveDataFilter(logging.Filter):
    """
    Redact sensitive information from application logs.
    """

    PATTERNS = [
        # Telegram bot tokens
        (
            re.compile(
                r"bot\d{6,}:[A-Za-z0-9_-]{20,}"
            ),
            "[REDACTED_TELEGRAM_TOKEN]",
        ),

        # Environment-style secrets
        (
            re.compile(
                r"(?i)(TELEGRAM_BOT_TOKEN\s*[=:]\s*)[^\s,;]+"
            ),
            r"\1[REDACTED]",
        ),

        # Authorization headers
        (
            re.compile(
                r"(?i)(authorization\s*[:=]\s*bearer\s+)[^\s,;]+"
            ),
            r"\1[REDACTED]",
        ),
    ]

    def filter(
        self,
        record: logging.LogRecord,
    ) -> bool:
        """
        Redact sensitive information from log messages.
        """

        try:
            message = record.getMessage()

            for pattern, replacement in self.PATTERNS:

                message = pattern.sub(
                    replacement,
                    message,
                )

            record.msg = message
            record.args = ()

        except Exception:
            record.msg = "[LOG MESSAGE REDACTED]"
            record.args = ()

        return True


def configure_logging() -> None:
    """
    Configure application-wide logging with secret redaction.
    """

    root_logger = logging.getLogger()

    # Avoid adding duplicate filters.
    if not any(
        isinstance(handler_filter, SensitiveDataFilter)
        for handler in root_logger.filters
    ):

        root_logger.addFilter(
            SensitiveDataFilter()
        )

    logging.basicConfig(
        level=os.getenv(
            "LOG_LEVEL",
            "INFO",
        ).upper(),
        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(message)s"
        ),
        datefmt="%Y-%m-%d %H:%M:%S",
    )