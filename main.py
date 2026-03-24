#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import csv
import json
import math
import re
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE = "https://eap.bl.uk"
SEARCH_URL = "https://eap.bl.uk/collection/EAP180-3-2/search"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; OpenDataArmenia/1.0)"
}

DELAY = 1.0
TIMEOUT = 60

OUT_CSV = "eap180_3_2_clean.csv"
OUT_JSONL = "eap180_3_2_clean.jsonl"


def get_soup(url: str) -> BeautifulSoup:
    print(f"Fetching: {url}", flush=True)
    r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    r.raise_for_status()
    return BeautifulSoup(r.text, "html.parser")


def clean_text(text: str) -> str:
    if not text:
        return ""
    return re.sub(r"\s+", " ", text).strip()


def get_total_results_and_page_size(soup: BeautifulSoup):
    text = soup.get_text(" ", strip=True)
    m = re.search(r"Showing\s+(\d+)\s+to\s+(\d+)\s+of\s+(\d+)\s+results", text, re.I)
    if not m:
        raise RuntimeError("Could not detect pagination text.")
    start_i = int(m.group(1))
    end_i = int(m.group(2))
    total = int(m.group(3))
    page_size = end_i - start_i + 1
    return total, page_size


def parse_title_fields(title: str):
    """
    Example:
    "Յառաջ [Haraj], Issue 1, 1906"
    """
    t = clean_text(title).strip(' "\'“”')

    issue = ""
    date = ""

    m_issue = re.search(r"\bIssue\s+(\d+)\b", t, re.I)
    if m_issue:
        issue = m_issue.group(1)

    m_date = re.search(r"(\d{4})\s*$", t)
    if m_date:
        date = m_date.group(1)

    return issue, date


def extract_reference_from_text(text: str) -> str:
    m = re.search(r"File Ref:\s*([A-Z0-9/.\-]+)", text, re.I)
    return clean_text(m.group(1)) if m else ""


def extract_results_from_page(soup: BeautifulSoup):
    rows = []
    seen = set()

    for a in soup.select('a[href*="/archive-file/"]'):
        href = a.get("href", "")
        item_url = urljoin(BASE, href)

        if item_url in seen:
            continue
        seen.add(item_url)

        title = clean_text(a.get_text(" ", strip=True)).strip('“”"')
        if not title:
            continue

        container = a
        for _ in range(10):
            if container is None:
                break
            txt = clean_text(container.get_text(" ", strip=True))
            if "File Ref:" in txt:
                break
            container = container.parent

        context = clean_text(container.get_text(" ", strip=True)) if container else ""
        reference = extract_reference_from_text(context)
        issue, date = parse_title_fields(title)

        rows.append({
            "item_title": title,
            "item_url": item_url,
            "reference": reference,
            "issue": issue,
            "date": date,
        })

    return rows


def drop_empty_columns(rows):
    if not rows:
        return rows

    keep = []
    for key in rows[0].keys():
        if any(clean_text(str(row.get(key, ""))) not in {"", "None", "nan"} for row in rows):
            keep.append(key)

    return [{k: row.get(k, "") for k in keep} for row in rows]


def save_csv(rows, path):
    if not rows:
        print("No data scraped")
        return
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def save_jsonl(rows, path):
    if not rows:
        return
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def main():
    first = get_soup(SEARCH_URL)
    total, page_size = get_total_results_and_page_size(first)
    total_pages = math.ceil(total / page_size)

    print(f"Total results: {total}", flush=True)
    print(f"Page size: {page_size}", flush=True)
    print(f"Total pages: {total_pages}", flush=True)

    all_rows = []

    for page in range(total_pages):
        url = SEARCH_URL if page == 0 else f"{SEARCH_URL}?page={page}"
        print(f"[PAGE {page + 1}/{total_pages}] {url}", flush=True)
        soup = get_soup(url)
        all_rows.extend(extract_results_from_page(soup))
        time.sleep(DELAY)

    dedup = {}
    for row in all_rows:
        dedup[row["item_url"]] = row
    final_rows = list(dedup.values())

    final_rows = drop_empty_columns(final_rows)

    save_csv(final_rows, OUT_CSV)
    save_jsonl(final_rows, OUT_JSONL)

    print(f"Saved {len(final_rows)} rows to {OUT_CSV}", flush=True)
    print(f"Saved {len(final_rows)} rows to {OUT_JSONL}", flush=True)


if __name__ == "__main__":
    main()