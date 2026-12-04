# src/services/telegram_bot.py
"""Sends job-alert notifications to a Telegram chat.

Uses Telegram's plain HTTP Bot API via `requests` instead of a heavier
wrapper library, so there's one less dependency to keep in sync.
"""
import logging
import os
from typing import Optional

import requests

logger = logging.getLogger(__name__)

TELEGRAM_API_URL = "https://api.telegram.org/bot{token}/sendMessage"


def format_job_message(job: dict) -> str:
    return (
        "\U0001F4CC Nova vaga encontrada!\n\n"
        f"Título: {job.get('title', 'N/A')}\n"
        f"Empresa: {job.get('company', 'N/A')}\n"
        f"Local: {job.get('location', 'N/A')}\n"
        f"Fonte: {job.get('source', 'N/A')}\n"
        f"Link: {job.get('link', 'N/A')}"
    )


def send_notification(
    message: str, token: Optional[str] = None, chat_id: Optional[str] = None
) -> bool:
    """Sends `message` to the configured Telegram chat.

    Token/chat_id can be passed explicitly (useful for tests) or read from
    the TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID environment variables.
    Returns True on success, False otherwise (never raises).
    """
    token = token or os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = chat_id or os.environ.get("TELEGRAM_CHAT_ID")

    if not token or not chat_id:
        logger.error("TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID not configured; skipping send.")
        return False

    url = TELEGRAM_API_URL.format(token=token)
    try:
        response = requests.post(
            url, data={"chat_id": chat_id, "text": message}, timeout=10
        )
        response.raise_for_status()
        return True
    except requests.RequestException as exc:
        logger.error("Failed to send Telegram notification: %s", exc)
        return False


def notify_new_jobs(jobs: list, token: Optional[str] = None, chat_id: Optional[str] = None) -> int:
    """Sends one notification per job in `jobs`. Returns how many succeeded."""
    sent = 0
    for job in jobs:
        if send_notification(format_job_message(job), token=token, chat_id=chat_id):
            sent += 1
    return sent
