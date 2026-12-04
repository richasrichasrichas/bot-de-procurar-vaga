# src/services/job_checker.py
"""Keeps track of jobs already seen and figures out which ones are new.

The scrapers return a list of job dicts shaped like:
    {"title": str, "company": str, "location": str, "link": str, "source": str}

`link` is used as the unique identity of a job posting.
"""
import json
import logging
import os

logger = logging.getLogger(__name__)

DEFAULT_STATE_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "data",
    "seen_jobs.json",
)


def _load_seen(state_path: str) -> set:
    if not os.path.exists(state_path):
        return set()
    try:
        with open(state_path, "r", encoding="utf-8") as fh:
            return set(json.load(fh))
    except (json.JSONDecodeError, OSError) as exc:
        logger.warning("Could not read state file %s (%s); starting fresh.", state_path, exc)
        return set()


def _save_seen(state_path: str, seen: set) -> None:
    os.makedirs(os.path.dirname(state_path), exist_ok=True)
    with open(state_path, "w", encoding="utf-8") as fh:
        json.dump(sorted(seen), fh, ensure_ascii=False, indent=2)


def find_new_jobs(jobs: list, state_path: str = DEFAULT_STATE_PATH) -> list:
    """Compares freshly scraped `jobs` against the saved state.

    Returns only the jobs whose `link` hasn't been notified before, and
    persists the updated "seen" set to disk.
    """
    seen = _load_seen(state_path)
    new_jobs = []

    for job in jobs:
        link = job.get("link")
        if not link:
            continue
        if link not in seen:
            new_jobs.append(job)
            seen.add(link)

    if new_jobs:
        _save_seen(state_path, seen)
        logger.info("Found %d new job(s).", len(new_jobs))
    else:
        logger.info("No new jobs found.")

    return new_jobs
