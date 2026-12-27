"""Collect public Lkeria property fields, after checking the current robots policy."""

import argparse
import csv
import json
import logging
import re
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

from bs4 import BeautifulSoup
import requests

from .common import ROOT, configure_logging, run_id, session, timestamp, write_csv, write_json

BASE = "https://www.lkeria.com"
START = BASE + "/annonces/immobilier/"
ROBOTS = BASE + "/robots.txt"
AGENT = "AlgeriaRealEstateUniversityProject/1.0 (academic research)"
FIELDS = (
    "listing_id", "price", "currency", "price_unit", "price_text", "surface_m2",
    "wilaya", "commune", "property_type", "transaction_type", "rooms", "condition",
    "floor", "publication_date", "last_updated_date", "collection_date", "source_url",
)
NUMBER = r"\d+(?:[\s\u00a0\u202f]\d{3})*(?:[.,]\d+)?"


class CollectionStopped(Exception):
    """A policy, rate limit or unexpected page requires the crawl to stop."""


def text(node, selector):
    element = node.select_one(selector)
    return element.get_text(" ", strip=True) if element else None


def parsed_number(value):
    return float(re.sub(r"\s", "", value).replace(",", "."))


def date_value(value):
    match = re.search(r"(\d{2})/(\d{2})/(\d{4})", value or "")
    if match:
        day, month, year = match.groups()
        return f"{year}-{month}-{day}"
    return None


def is_listing_url(url):
    parsed = urlparse(url)
    return (parsed.scheme == "https" and parsed.netloc == "www.lkeria.com"
            and parsed.path.startswith("/annonces/immobilier/") and parsed.path.endswith(".html"))


def parse_card(card):
    link = card.select_one("a.lk-card-link[href]")
    if link is None:
        return None
    url = urljoin(START, link["href"])
    identifier = re.search(r"-(\d+)-\d+\.html$", url)
    if not is_listing_url(url) or not identifier:
        return None
    row = dict.fromkeys(FIELDS)
    row.update(listing_id=identifier.group(1), source_url=url, collection_date=timestamp())
    price = text(card, ".lk-card-price") or ""
    row["price_text"] = price or None
    amount = re.search(rf"({NUMBER})\s*(DA|DZD|EUR|€|USD)\b", price, re.I)
    if amount:
        row["price"] = parsed_number(amount.group(1))
        row["currency"] = {"DA": "DZD", "€": "EUR"}.get(amount.group(2).upper(), amount.group(2).upper())
    unit = re.search(r"/\s*(m\s*[²2]|mois|jour|nuit|an|semaine)\b", price, re.I)
    if unit:
        row["price_unit"] = unit.group(1).lower().replace(" ", "").replace("²", "2")
    facts = text(card, ".lk-card-facts") or ""
    area = re.search(rf"({NUMBER})\s*m\s*[²2]", facts, re.I)
    rooms = re.search(r"(\d+)\s*pi[eè]ces?", facts, re.I)
    if area:
        row["surface_m2"] = parsed_number(area.group(1))
    if rooms:
        row["rooms"] = int(rooms.group(1))
    location = text(card, ".lk-card-loc") or ""
    if "," in location:
        row["commune"], row["wilaya"] = [value.strip() for value in location.rsplit(",", 1)]
    title = (text(card, ".lk-card-title") or "").split("—", 1)[0].strip()
    row["property_type"] = re.sub(r"\s+F\d+$", "", title, flags=re.I) or None
    tag = (text(card, ".lk-card-tag") or "").lower()
    row["transaction_type"] = {"vente": "sale", "location": "rental"}.get(tag, tag or None)
    return row


def enrich(row, soup):
    """Read structured characteristics only, omitting descriptions and advertiser information."""
    facts = soup.select(".property-feature-content .has, .lk-fact")
    for fact in facts:
        value = fact.get_text(" ", strip=True)
        floor = re.search(r"(?:[eé]tage\s*:?\s*(\d+)|(\d+)\s*(?:er|[eè]me|e)?\s*[eé]tage)", value, re.I)
        condition = re.search(r"(?:[eé]tat\s*(?:du bien)?\s*:\s*)(.+)", value, re.I)
        if floor:
            row["floor"] = int(floor.group(1) or floor.group(2))
        elif re.search(r"rez[- ]de[- ]chauss[eé]e", value, re.I):
            row["floor"] = 0
        if condition:
            row["condition"] = condition.group(1).strip()
        elif re.fullmatch(r"(?:neuf|tr[eè]s bon [eé]tat|bon [eé]tat|[àa] r[eé]nover|fini|semi fini)", value, re.I):
            row["condition"] = value
    date = text(soup, ".lk-ref-date") or ""
    if re.search(r"mis\s+[àa]\s+jour", date, re.I):
        row["last_updated_date"] = date_value(date)
    elif re.search(r"publi[eé]", date, re.I):
        row["publication_date"] = date_value(date)
    published = soup.select_one('meta[itemprop="datePublished"]')
    if published and published.get("content"):
        row["publication_date"] = published["content"]


class Crawler:
    def __init__(self, delay):
        self.delay = max(delay, 3.0)
        self.client = session(AGENT, retries=0)
        self.robots = RobotFileParser(ROBOTS)
        self.last_request = 0.0

    def get(self, url, check_robots=True):
        for attempt in range(3):
            try:
                return self._get_once(url, check_robots)
            except (requests.Timeout, requests.ConnectionError, requests.HTTPError) as exc:
                transient = not isinstance(exc, requests.HTTPError) or (
                    exc.response is not None and exc.response.status_code in {500,502,503,504})
                if not transient or attempt == 2:
                    raise
                logging.warning("Transient request error; retry %d with delay", attempt+1)
                time.sleep(self.delay*(attempt+1))

    def _get_once(self, url, check_robots=True):
        parsed = urlparse(url)
        if parsed.scheme != "https" or parsed.netloc != "www.lkeria.com":
            raise CollectionStopped(f"Unexpected host or scheme: {url}")
        if check_robots and not self.robots.can_fetch(AGENT, url):
            raise CollectionStopped(f"robots.txt disallows {url}")
        time.sleep(max(0, self.delay - (time.monotonic() - self.last_request)))
        logging.info("GET %s", url)
        try:
            response = self.client.get(url, timeout=30, allow_redirects=False)
        finally:
            self.last_request = time.monotonic()
        if response.status_code in (401, 403, 429) or 300 <= response.status_code < 400:
            raise CollectionStopped(f"HTTP {response.status_code} at {url}; stopping without retry")
        response.raise_for_status()
        if re.search(r"<title>[^<]*(?:captcha|access denied|just a moment|attention required)", response.text, re.I):
            raise CollectionStopped("Access challenge detected")
        return response

    def check_policy(self):
        response = self.get(ROBOTS, check_robots=False)
        if "user-agent:" not in response.text.lower():
            raise CollectionStopped("No recognizable robots.txt policy")
        self.robots.parse(response.text.splitlines())
        crawl_delay = self.robots.crawl_delay(AGENT)
        request_rate = self.robots.request_rate(AGENT)
        if crawl_delay:
            self.delay = max(self.delay, crawl_delay)
        if request_rate:
            self.delay = max(self.delay, request_rate.seconds / request_rate.requests)
        return response.text

    def close(self):
        self.client.close()


def next_page(soup, page_number):
    for link in soup.select(".pagination a[href]"):
        if link.get_text(strip=True) == str(page_number + 1):
            return urljoin(START, link["href"])
    return None


def collect(limit, max_pages, delay, output_dir, cards_only=False, sale_only=False, resume=None, start_url=START):
    parsed_start=urlparse(start_url)
    if parsed_start.scheme!="https" or parsed_start.netloc!="www.lkeria.com" or not parsed_start.path.startswith("/annonces/immobilier/"):
        raise ValueError("Start URL must be a public Lkeria real estate listing page")
    folder = Path(resume) if resume else output_dir / f"lkeria_{run_id()}"
    crawler = Crawler(delay)
    rows, seen, pages = [], set(), []
    status, error, duplicates = "complete", None, 0
    if resume:
        checkpoint = json.loads((folder / "checkpoint.json").read_text(encoding="utf-8"))
        if checkpoint["cards_only"] != cards_only or checkpoint["sale_only"] != sale_only:
            raise ValueError("Resume with the same collection mode")
        with (folder / "listings.csv").open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        seen = {row["listing_id"] for row in rows}
        pages = checkpoint["pages"]
        duplicates = checkpoint["duplicates"]
    def save_checkpoint(url):
        write_csv(folder / "listings.csv", rows, FIELDS)
        write_json(folder / "checkpoint.json", {"next_url": url, "pages": pages, "duplicates": duplicates,
                   "cards_only": cards_only, "sale_only": sale_only})
    current_url = checkpoint["next_url"] if resume else start_url
    try:
        policy = crawler.check_policy()
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "robots.txt").write_text(policy, encoding="utf-8")
        url = current_url
        for page_number in range(len(pages) + 1, max_pages + 1):
            if not url or len(rows) >= limit:
                break
            soup = BeautifulSoup(crawler.get(url).content, "html.parser")
            cards = soup.select(".lk-card")
            if not cards:
                raise CollectionStopped(f"No expected listing cards at {url}")
            logging.info("Page %s: %s cards", page_number, len(cards))
            current_url = url
            if url in pages:
                raise CollectionStopped('Pagination repeated a completed page')
            page_complete = True
            for card in cards:
                if len(rows) >= limit:
                    page_complete = False
                    break
                row = parse_card(card)
                if row is None:
                    logging.warning("Skipped an unrecognized listing card")
                    continue
                if sale_only and row['transaction_type'] != 'sale':
                    continue
                if row["listing_id"] in seen:
                    duplicates += 1
                    continue
                # Preserve the card if a later detail request fails.
                seen.add(row["listing_id"])
                rows.append(row)
                if cards_only:
                    continue
                try:
                    detail = BeautifulSoup(crawler.get(row["source_url"]).content, "html.parser")
                    if not detail.select_one(".lk-ref-date, .property-feature-content"):
                        raise CollectionStopped("Unexpected listing detail layout")
                    enrich(row, detail)
                except requests.HTTPError as exc:
                    if exc.response is not None and exc.response.status_code == 404:
                        logging.warning("Listing detail removed: %s", row["listing_id"])
                    else:
                        raise
            if page_complete:
                pages.append(url)
                url = next_page(soup, page_number)
            current_url = url
            save_checkpoint(url)
            if not page_complete:
                break
    except (requests.RequestException, CollectionStopped) as exc:
        status, error = "stopped", str(exc)
        logging.error("Collection stopped: %s", exc)
    finally:
        crawler.close()
    save_checkpoint(current_url)
    write_json(folder / "manifest.json", {
        "source": start_url, "terms": BASE + "/Mentions-Legales.html", "robots": ROBOTS,
        "collection_finished_utc": timestamp(), "status": status, "error": error,
        "requested_limit": limit, "max_pages": max_pages, "delay_seconds": crawler.delay,
        "pages_visited": pages, "records": len(rows), "duplicate_ids_skipped": duplicates,
        "missing_by_field": {field: sum(row[field] in (None, "") for row in rows) for field in FIELDS},
    })
    logging.info("Saved %s records in %s (status=%s)", len(rows), folder, status)
    return status == "complete" and bool(rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=3)
    parser.add_argument("--max-pages", type=int, default=2)
    parser.add_argument("--delay", type=float, default=3.0)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data" / "raw")
    parser.add_argument("--cards-only", action="store_true", help="Read only listing pages, avoiding detail requests")
    parser.add_argument("--sale-only", action="store_true")
    parser.add_argument("--start-url",default=START,help="Observed public listing/category URL")
    parser.add_argument("--resume", type=Path, help="Resume a previous checkpoint directory")
    args = parser.parse_args(argv)
    if args.limit < 1 or args.max_pages < 1 or args.delay < 3:
        parser.error("Require limit >= 1, max-pages >= 1 and delay >= 3 seconds")
    configure_logging("scraper")
    return 0 if collect(args.limit, args.max_pages, args.delay, args.output_dir, args.cards_only, args.sale_only, args.resume, args.start_url) else 1


if __name__ == "__main__":
    raise SystemExit(main())
