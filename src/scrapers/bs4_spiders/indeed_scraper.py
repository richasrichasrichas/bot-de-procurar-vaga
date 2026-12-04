# src/scrapers/bs4_spiders/indeed_scraper.py
"""Scraper for Indeed Brasil job search results.

Indeed changes its markup fairly often and actively blocks naive scrapers,
so `fetch_page` tries a plain HTTP request first and falls back to a real
browser (Selenium) when that gets blocked.
"""
import logging
import random
import urllib.parse

import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.firefox.service import Service as FirefoxService
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager

try:
    from selenium.webdriver.edge.service import Service as EdgeService
    from webdriver_manager.microsoft import EdgeChromiumDriverManager
except ImportError:  # Edge support is optional; chrome/firefox cover most cases.
    EdgeService = None
    EdgeChromiumDriverManager = None

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

BASE_URL = "https://br.indeed.com/jobs"
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.2 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Firefox/88.0",
]


def build_search_url(keywords: str, location: str = "") -> str:
    params = {"q": keywords}
    if location:
        params["l"] = location
    return f"{BASE_URL}?{urllib.parse.urlencode(params)}"


def fetch_page(url: str, browser: str = "chrome"):
    """Fetches `url` with plain requests, falling back to Selenium on failure.

    Returns the HTML as a string, or None if every attempt failed.
    """
    headers = {"User-Agent": random.choice(USER_AGENTS)}
    try:
        logger.info("Fetching page: %s", url)
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        return response.text
    except requests.RequestException as exc:
        logger.warning("requests failed for %s (%s); falling back to Selenium.", url, exc)

    try:
        user_agent = random.choice(USER_AGENTS)
        if browser == "chrome":
            service = Service(ChromeDriverManager().install())
            options = webdriver.ChromeOptions()
            options.add_argument("--headless=new")
            options.add_argument(f"user-agent={user_agent}")
            driver = webdriver.Chrome(service=service, options=options)
        elif browser == "firefox":
            service = FirefoxService(GeckoDriverManager().install())
            options = webdriver.FirefoxOptions()
            options.add_argument("-headless")
            options.set_preference("general.useragent.override", user_agent)
            driver = webdriver.Firefox(service=service, options=options)
        elif browser == "edge":
            if not EdgeService or not EdgeChromiumDriverManager:
                logger.error("Edge support is not installed.")
                return None
            service = EdgeService(EdgeChromiumDriverManager().install())
            options = webdriver.EdgeOptions()
            options.add_argument("--headless=new")
            options.add_argument(f"user-agent={user_agent}")
            driver = webdriver.Edge(service=service, options=options)
        else:
            logger.error("Unsupported browser specified: %s", browser)
            return None

        driver.get(url)
        html = driver.page_source
        driver.quit()
        return html
    except Exception as exc:  # noqa: BLE001 - we want to log & degrade gracefully
        logger.error("Selenium fallback also failed for %s: %s", url, exc)
        return None


def parse_job_cards(html: str) -> list:
    """Extracts job postings from an Indeed search results page.

    Returns a list of dicts: title, company, location, link, source.
    """
    soup = BeautifulSoup(html, "html.parser")
    jobs = []

    cards = soup.select("div.job_seen_beacon") or soup.select("div.jobsearch-SerpJobCard")
    for card in cards:
        title_el = card.select_one("h2.jobTitle span") or card.select_one("h2.jobTitle a")
        company_el = card.select_one("span.companyName") or card.select_one(
            '[data-testid="company-name"]'
        )
        location_el = card.select_one(
            '[data-testid="text-location"]'
        ) or card.select_one("div.companyLocation")
        link_el = card.select_one("h2.jobTitle a")

        if not title_el or not link_el or not link_el.get("href"):
            continue

        href = link_el["href"]
        link = href if href.startswith("http") else urllib.parse.urljoin(BASE_URL, href)

        jobs.append(
            {
                "title": title_el.get_text(strip=True),
                "company": company_el.get_text(strip=True) if company_el else "N/A",
                "location": location_el.get_text(strip=True) if location_el else "N/A",
                "link": link,
                "source": "Indeed",
            }
        )

    return jobs


def search_jobs(keywords: str, location: str = "", browser: str = "chrome") -> list:
    """Full pipeline: build the search URL, fetch it, and parse job cards."""
    url = build_search_url(keywords, location)
    html = fetch_page(url, browser=browser)
    if not html:
        logger.error("Could not retrieve search results for %r / %r.", keywords, location)
        return []
    jobs = parse_job_cards(html)
    logger.info("Parsed %d job card(s) from Indeed for %r / %r.", len(jobs), keywords, location)
    return jobs


def main():
    """CLI entry point for manual testing."""
    jobs = search_jobs(keywords="desenvolvedor python", location="Belo Horizonte")
    for job in jobs:
        print(f"{job['title']} - {job['company']} - {job['location']}\n  {job['link']}\n")


if __name__ == "__main__":
    main()
