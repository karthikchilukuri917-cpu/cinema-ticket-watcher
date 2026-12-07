import logging

from app.logging_config import (
    SensitiveDataFilter,
)


def test_telegram_token_is_redacted():

    log_filter = SensitiveDataFilter()

    record = logging.LogRecord(
        name="test",
        level=logging.ERROR,
        pathname="test.py",
        lineno=1,
        msg="Request failed: "
            "https://api.telegram.org/"
            "bot123456:ABCDEFGHIJKLMNOPQRSTUVWXYZabcdef/sendMessage",
        args=(),
        exc_info=None,
    )

    assert log_filter.filter(record)

    assert "123456:ABCDEFGHIJKLMNOPQRSTUVWXYZabcdef" not in record.getMessage()

    assert "[REDACTED_TELEGRAM_TOKEN]" in record.getMessage()


def test_environment_token_is_redacted():

    log_filter = SensitiveDataFilter()

    record = logging.LogRecord(
        name="test",
        level=logging.ERROR,
        pathname="test.py",
        lineno=1,
        msg="TELEGRAM_BOT_TOKEN=secret-token-value",
        args=(),
        exc_info=None,
    )

    assert log_filter.filter(record)

    assert "secret-token-value" not in record.getMessage()


def test_authorization_token_is_redacted():

    log_filter = SensitiveDataFilter()

    record = logging.LogRecord(
        name="test",
        level=logging.ERROR,
        pathname="test.py",
        lineno=1,
        msg="Authorization: Bearer secret-access-token",
        args=(),
        exc_info=None,
    )

    assert log_filter.filter(record)

    assert "secret-access-token" not in record.getMessage()