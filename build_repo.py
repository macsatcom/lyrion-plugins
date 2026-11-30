#!/usr/bin/env python3
"""Build a combined LMS repo.xml from the repo.xml files listed in sources.txt."""
import copy
import hashlib
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
SOURCES = ROOT / "sources.txt"
OUTPUT = ROOT / "repo.xml"

TITLE = "Kasper S Nielsen's Lyrion plugins"


def parse_sources(text):
    lines = (line.strip() for line in text.splitlines())
    return [line for line in lines if line and not line.startswith("#")]


def repo_key(url):
    """'owner/repo' (lower-case) for a raw.githubusercontent.com or github.com URL."""
    parts = urlparse(url).path.strip("/").split("/")
    return "/".join(parts[:2]).lower()


def extract_plugins(xml_text):
    root = ET.fromstring(xml_text.encode() if isinstance(xml_text, str) else xml_text)
    return root.findall("./plugins/plugin")


def version_tuple(version):
    return tuple(int(n) for n in re.findall(r"\d+", version or ""))


def _belongs_to(plugin, key):
    for tag in ("url", "link"):
        text = plugin.findtext(tag) or ""
        if f"github.com/{key}/" in text.lower() + "/":
            return True
    return False


def merge(results, previous):
    """results: {source_url: [plugin elements] or None when the fetch failed}."""
    warnings = []
    collected = []
    for url, plugins in results.items():
        if plugins is None:
            key = repo_key(url)
            kept = [p for p in previous if _belongs_to(p, key)]
            warnings.append(f"{url}: fetch failed, kept {len(kept)} previous entr(y/ies)")
            collected.extend(kept)
        else:
            collected.extend(plugins)

    best = {}
    for plugin in collected:
        name = plugin.get("name")
        current = best.get(name)
        if current is None or version_tuple(plugin.get("version")) > version_tuple(current.get("version")):
            best[name] = plugin
    return [best[name] for name in sorted(best, key=str.lower)], warnings


def render(plugins):
    root = ET.Element("extensions")
    details = ET.SubElement(root, "details")
    ET.SubElement(details, "title", lang="EN").text = TITLE
    container = ET.SubElement(root, "plugins")
    for plugin in plugins:
        container.append(copy.deepcopy(plugin))
    ET.indent(root, space="  ")
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n"


def sha_mismatches(plugins, download):
    """Names of plugins whose <sha> doesn't match the SHA-1 of the zip at <url>."""
    bad = []
    for plugin in plugins:
        try:
            actual = hashlib.sha1(download(plugin.findtext("url"))).hexdigest()
        except Exception as error:
            print(f"::warning::{plugin.get('name')}: could not download zip: {error}", file=sys.stderr)
            bad.append(plugin.get("name"))
            continue
        if actual != (plugin.findtext("sha") or "").strip().lower():
            print(f"::error::{plugin.get('name')}: sha in repo.xml is {plugin.findtext('sha')}, zip is {actual}",
                  file=sys.stderr)
            bad.append(plugin.get("name"))
    return bad


def download(url):
    request = urllib.request.Request(url, headers={"User-Agent": "lyrion-plugins-builder"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "lyrion-plugins-builder"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return extract_plugins(response.read())


def main():
    sources = parse_sources(SOURCES.read_text(encoding="utf-8"))
    previous = extract_plugins(OUTPUT.read_bytes()) if OUTPUT.exists() else []

    results = {}
    for url in sources:
        try:
            results[url] = fetch(url)
        except Exception as error:  # network or parse problem: fall back to previous entries
            print(f"::warning::{url}: {error}", file=sys.stderr)
            results[url] = None

    plugins, warnings = merge(results, previous)
    for warning in warnings:
        print(f"::warning::{warning}", file=sys.stderr)

    bad = sha_mismatches(plugins, download)
    if bad:
        sys.exit(f"Not writing repo.xml: sha check failed for {', '.join(bad)}")

    output = render(plugins)
    if not OUTPUT.exists() or OUTPUT.read_text(encoding="utf-8") != output:
        OUTPUT.write_text(output, encoding="utf-8")
        print(f"repo.xml updated ({len(plugins)} plugins)")
    else:
        print(f"repo.xml unchanged ({len(plugins)} plugins)")


if __name__ == "__main__":
    main()
