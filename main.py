from __future__ import annotations

import json
import traceback
from dataclasses import dataclass
from typing import Any, Iterable, List

import requests
from bs4 import BeautifulSoup

BRANDS_URL = "https://www.hilton.com/en/brands/"


@dataclass
class Brand:
    """Represents a Hilton brand entry."""

    name: str
    description: str


def _extract_from_cards(soup: BeautifulSoup) -> list[Brand]:
    """Parse the visual brand cards rendered in the page HTML."""
    brands: list[Brand] = []
    selectors = (
        '[data-component="brand-card"]',
        ".brand-card",
    )
    for selector in selectors:
        cards = soup.select(selector)
        if cards:
            for card in cards:
                title = card.select_one("h1, h2, h3, h4")
                body = card.select_one("p")
                if not title or not body:
                    continue
                name = title.get_text(strip=True)
                description = " ".join(body.get_text(" ", strip=True).split())
                if name and description:
                    brands.append(Brand(name=name, description=description))
            break
    return brands


def _flatten_payload(node: Any) -> Iterable[Brand]:
    """Walk JSON payloads to locate brand metadata objects."""
    if isinstance(node, dict):
        if {"brandName", "brandCopy"} <= node.keys():
            yield Brand(
                name=node["brandName"].strip(),
                description=" ".join(node["brandCopy"].split()),
            )
        for value in node.values():
            yield from _flatten_payload(value)
    elif isinstance(node, list):
        for item in node:
            yield from _flatten_payload(item)


def fetch_brands() -> list[Brand]:
    """Download the Hilton brand page and extract brand data."""
    try:
        response = requests.get(BRANDS_URL, timeout=20)
        response.raise_for_status()
    except requests.exceptions.Timeout as exc:
        raise RuntimeError(
            f"Timed out fetching {BRANDS_URL} after 20 seconds"
        ) from exc
    except requests.exceptions.RequestException as exc:
        raise RuntimeError(
            f"Network error while contacting {BRANDS_URL}: {exc}"
        ) from exc
    soup = BeautifulSoup(response.text, "html.parser")

    brands = _extract_from_cards(soup)
    if brands:
        return brands

    # Fallback: some builds keep the brand data inside JSON blobs.
    for script in soup.find_all("script", {"type": "application/json"}):
        payload = script.string or script.text
        if not payload:
            continue
        try:
            data = json.loads(payload)
        except json.JSONDecodeError:
            continue
        extracted = list(_flatten_payload(data))
        if extracted:
            return extracted

    raise RuntimeError("Failed to locate Hilton brand metadata in the page")


def _format_table(brands: List[Brand]) -> str:
    """Format the data as a padded table string."""
    max_name = max(len(brand.name) for brand in brands)
    lines = [
        "Hilton Brands",
        "-" * (max_name + 45),
    ]
    for brand in brands:
        lines.append(f"{brand.name:<{max_name}} : {brand.description}")
    return "\n".join(lines)


def main() -> None:
    try:
        brands = fetch_brands()
    except Exception as exc:  # pragma: no cover - CLI presentation
        formatted = "".join(traceback.format_exception(exc))
        raise SystemExit(f"Failed to fetch Hilton brands.\n{formatted}") from exc

    print(_format_table(brands))


if __name__ == "__main__":
    main()
