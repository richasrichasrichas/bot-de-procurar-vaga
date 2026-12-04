#!/usr/bin/env python3
"""main.py - Entry point for the job search bot.

Periodically scrapes Indeed for the configured keywords/location, checks
which postings are new, and sends a Telegram notification for each one.

Configuration comes from environment variables (see .env.example):
    TELEGRAM_BOT_TOKEN   - Telegram bot token from @BotFather
    TELEGRAM_CHAT_ID     - chat/user id to notify
    JOB_KEYWORDS         - search terms, e.g. "desenvolvedor python"
    JOB_LOCATION         - city/state, e.g. "Belo Horizonte"
    CHECK_INTERVAL_SECONDS - how often to run the check loop (default 3600)
"""
import logging
import os
import time

from dotenv import load_dotenv

from src.scrapers.bs4_spiders.indeed_scraper import search_jobs
from src.services.job_checker import find_new_jobs
from src.services.telegram_bot import notify_new_jobs

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def run_once() -> list:
    """Runs a single scrape + check + notify cycle. Returns the new jobs found."""
    keywords = os.environ.get("JOB_KEYWORDS", "desenvolvedor python")
    location = os.environ.get("JOB_LOCATION", "")

    jobs = search_jobs(keywords=keywords, location=location)
    new_jobs = find_new_jobs(jobs)

    if new_jobs:
        sent = notify_new_jobs(new_jobs)
        logger.info("Sent %d/%d notifications.", sent, len(new_jobs))

    return new_jobs


def main():
    load_dotenv()
    interval = int(os.environ.get("CHECK_INTERVAL_SECONDS", "3600"))

    logger.info("Starting bot-de-procurar-vaga. Checking every %ds.", interval)
    while True:
        try:
            run_once()
        except Exception:  # noqa: BLE001 - keep the loop alive across errors
            logger.exception("Error during check cycle; will retry next interval.")
        time.sleep(interval)


if __name__ == "__main__":
    main()
