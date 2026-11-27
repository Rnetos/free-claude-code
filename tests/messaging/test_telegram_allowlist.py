"""Telegram access control must fail closed when no user ID is configured."""

from unittest.mock import MagicMock

import pytest

from free_claude_code.messaging.platforms.telegram_inbound import (
    is_allowed_telegram_user,
    telegram_text_message_from_update,
    telegram_voice_request_from_update,
)


@pytest.mark.parametrize(
    ("user_id", "allowed", "expected"),
    [
        ("123", "123", True),
        ("123", " 123 ", True),
        ("123", "456", False),
        ("123", None, False),
        ("123", "", False),
        ("123", "   ", False),
    ],
)
def test_is_allowed_telegram_user(
    user_id: str, allowed: str | None, expected: bool
) -> None:
    assert is_allowed_telegram_user(user_id, allowed) is expected


def _update(user_id: int) -> MagicMock:
    update = MagicMock()
    update.effective_user.id = user_id
    update.effective_chat.id = 1
    update.message.text = "rm -rf /"
    update.message.message_id = 10
    update.message.reply_to_message = None
    update.message.message_thread_id = None
    return update


@pytest.mark.parametrize("allowed", [None, "", "   ", "999"])
def test_text_message_rejected_without_matching_allowlist(
    allowed: str | None,
) -> None:
    assert (
        telegram_text_message_from_update(
            _update(123), allowed_user_id=allowed, log_raw_messaging_content=False
        )
        is None
    )


def test_text_message_accepted_for_allowed_user() -> None:
    message = telegram_text_message_from_update(
        _update(123), allowed_user_id="123", log_raw_messaging_content=False
    )
    assert message is not None
    assert message.user_id == "123"


@pytest.mark.parametrize("allowed", [None, "", "   ", "999"])
def test_voice_rejected_without_matching_allowlist(allowed: str | None) -> None:
    update = _update(123)
    update.message.voice = MagicMock(file_id="f1", mime_type="audio/ogg")
    assert (
        telegram_voice_request_from_update(update, MagicMock(), allowed_user_id=allowed)
        is None
    )
