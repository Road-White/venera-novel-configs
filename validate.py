import datetime as dt
import json
import pathlib
import re
import urllib.parse

KEY = re.compile(r"^[a-zA-Z][a-zA-Z0-9_]*$")
VERSION = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")
MAX_REVIEW_DAYS = 90
MAX_BYTES = 256 * 1024
DNS_LABEL = re.compile(r"^[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?$")
FIELDS = {"key", "name", "version", "catalogUrl", "format", "rightsUrl", "status", "checkMode", "lastReviewed"}


def bounded_text(value, limit):
    return (isinstance(value, str) and 0 < len(value.encode('utf-16-le')) // 2 <= limit
            and value == value.strip() and not re.search(r'[\x00-\x1f\x7f]', value))


def https_url(value):
    if not bounded_text(value, 2048) or re.search(r"\s|\\", value):
        raise ValueError("Invalid URL")
    u = urllib.parse.urlsplit(value)
    if u.scheme != "https" or not u.hostname or "@" in u.netloc or "#" in value or "?" in value:
        raise ValueError("Use HTTPS without credentials, query or fragment")
    labels = u.hostname.split(".")
    if (u.port not in (None, 443) or len(labels) < 2
            or not all(DNS_LABEL.fullmatch(label) for label in labels)
            or not re.search(r"[a-zA-Z]", labels[-1])
            or labels[-1] in ("localhost", "local", "internal", "test", "invalid")):
        raise ValueError("Use a public HTTPS host")
    import ipaddress
    try:
        ipaddress.ip_address(u.hostname)
    except ValueError:
        pass
    else:
        raise ValueError("Use an approved DNS name, not an IP address")
    return value


def common_entry(entry, seen, today):
    if not isinstance(entry, dict) or set(entry) != FIELDS:
        raise ValueError("Invalid descriptor fields")
    key = entry.get("key", "")
    if not bounded_text(key, 80) or not KEY.fullmatch(key) or key in seen:
        raise ValueError("Invalid or duplicate source key")
    seen.add(key)
    if not bounded_text(entry.get("name"), 200):
        raise ValueError("Source name is required")
    if not bounded_text(entry.get("version"), 40) or not VERSION.fullmatch(entry["version"]):
        raise ValueError("Version must be X.Y.Z")
    https_url(entry["rightsUrl"])
    if entry.get("status") not in ("active", "disabled"):
        raise ValueError("Invalid status")
    if not isinstance(entry["lastReviewed"], str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", entry["lastReviewed"]):
        raise ValueError("Invalid review date")
    reviewed = dt.date.fromisoformat(entry["lastReviewed"])
    if reviewed > today:
        raise ValueError("Review date cannot be in the future")
    if entry["status"] == "active" and (today - reviewed).days > MAX_REVIEW_DAYS:
        raise ValueError("Active source needs manual rights/address re-review")

def validate(catalog, today):
    if (not isinstance(catalog, dict) or set(catalog) != {"schemaVersion", "sources"}
            or type(catalog.get("schemaVersion")) is not int or catalog["schemaVersion"] != 1
            or not isinstance(catalog.get("sources"), list) or len(catalog["sources"]) > 200):
        raise ValueError("Invalid catalog schema version or sources")
    seen = set()
    for entry in catalog["sources"]:
        common_entry(entry, seen, today)
        https_url(entry["catalogUrl"])
        if entry.get("format") not in ("opds1", "opds2", "chapter-json"):
            raise ValueError("Unsupported catalog format")
        if entry.get("checkMode") != "manual":
            raise ValueError("Only manual review is supported, no automated requests")
    return catalog


if __name__ == "__main__":
    root = pathlib.Path(__file__).resolve().parent
    raw = (root / "index.json").read_bytes()
    if len(raw) > MAX_BYTES:
        raise ValueError("Catalog exceeds 256 KiB")
    from classics_check import check
    catalog = validate(json.loads(raw.decode("utf-8")), dt.date.today())
    check(root / "classics", catalog)
