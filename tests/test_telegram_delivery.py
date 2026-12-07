from unittest.mock import patch

from app.notifications import notify


def test_telegram_delivery():
    changes = {
        "PVR: Nexus Mall Kukatpally": {
            "18:30": {
                "previous": "SOLD_OUT",
                "current": "AVAILABLE",
                "previous_tickets": 0,
                "current_tickets": 5,
                "show_id": "telegram-test",
            }
        }
    }

    with patch.dict(
        "os.environ",
        {
            "TELEGRAM_BOT_TOKEN": "test-token",
            "TELEGRAM_CHAT_ID": "123456",
        },
    ):
        with patch(
            "app.notifications.send_telegram_message"
        ) as mock_send:
            result = notify(changes)

            assert result is True
            mock_send.assert_called_once()

            call_kwargs = mock_send.call_args.kwargs

            assert call_kwargs["bot_token"] == "test-token"
            assert call_kwargs["chat_id"] == "123456"
            assert "TICKETS AVAILABLE" in call_kwargs["message"]
