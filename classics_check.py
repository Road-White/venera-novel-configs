"""Offline allow-list of manually verified editions. No remote probes."""
import json

REV = "c46e9778a500050bcc6490ae3a980451f172d15d"
CONFIG = f"Road-White/venera-novel-configs/{REV}/classics"
APPROVED = {
    "25332": ("----_25332", "bb14b946cfc1fa12ce93f42619a848f24ffd058e", 99976,
              "175509eb01377c94f451e5636710618096691f0b484f9db580d68be6469afd64"),
    "11": ("Alice-s-Adventures-in-Wonderland_11", "7f18748e114b994d5d9454d5793581bc0b9cf9d7", 173595,
           "49a0b2726606e1290ac03a63978fa1dd1bd38a8d805704d98265f393533ea094"),
    "25297": ("----_25297", "d3db2e8ff90acf5b2d0aae5db441a59382f3cd71", 37590,
              "fea89cae4009a8af747d24c33334166ed358872c65cbff1e631fb5df1a8fae82"),
}


def load(path):
    raw = path.read_bytes()
    if len(raw) > 2 * 1024 * 1024:
        raise ValueError("Online metadata exceeds 2 MiB")
    return json.loads(raw.decode("utf-8"))


def records(data, key, fields):
    if (set(data) != {"schemaVersion", key} or type(data["schemaVersion"]) is not int
            or data["schemaVersion"] != 1 or not isinstance(data[key], list)):
        raise ValueError("Invalid online schema")
    for row in data[key]:
        if set(row) != set(fields) or not all(
                isinstance(row[k], str) and row[k].strip()
                and len(row[k].encode("utf-16-le")) <= 2 * limit
                and not any(ord(c) < 32 or ord(c) == 127 for c in row[k])
                for k, limit in fields.items()):
            raise ValueError("Invalid online fields")
    return data[key]


def check(root, catalog):
    entries = [s for s in catalog["sources"] if s["key"] == "classics_us"]
    if (len(entries) != 1 or entries[0]["format"] != "chapter-json"
            or entries[0]["catalogUrl"] != f"https://raw.githubusercontent.com/{CONFIG}/books.json"
            or entries[0]["rightsUrl"] != f"https://github.com/Road-White/venera-novel-configs/blob/{REV}/classics/README.md"):
        raise ValueError("Unexpected classics descriptor")
    books = records(load(root / "books.json"), "books",
                    dict(id=100, title=300, author=200, chaptersUrl=2048))
    review = load(root / "review.json")
    if [b["id"] for b in books] != ["pg"+n for n in APPROVED] or set(review) != {b["id"] for b in books}:
        raise ValueError("Unreviewed books")
    for book in books:
        key = book["id"]
        n = key[2:]
        repo, sha, size, digest = APPROVED[n]
        if book["chaptersUrl"] != key+".json" or "PG #"+n not in book["title"]:
            raise ValueError("Invalid contents link or ebook number")
        chapters = records(load(root / (key+".json")), "chapters",
                           dict(id=100, title=300, textUrl=2048))
        if (len(chapters) != 1 or chapters[0]["id"] != "complete"
                or "完整正文（含原许可证）" not in chapters[0]["title"]
                or "check local law" not in chapters[0]["title"]
                or chapters[0]["textUrl"] != f"https://raw.githubusercontent.com/GITenberg/{repo}/{sha}/{n}-0.txt"):
            raise ValueError("Expected one pinned original UTF-8 edition")
        base = f"https://github.com/GITenberg/{repo}/blob/{sha}/"
        if not 0 < size <= 1048576 or review[key] != dict(
                bytes=size, sha256=digest, rights="Public domain in the USA.",
                record=f"https://www.gutenberg.org/ebooks/{n}", license=base+"LICENSE",
                metadata=base+"metadata.yaml", readme=base+"README.rst"):
            raise ValueError("Invalid edition evidence or size")
