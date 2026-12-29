import datetime as dt
import unittest
from validate import validate

TODAY = dt.date(2026, 12, 29)
FIXTURE = dict(key="fixture",name="Test fixture",version="1.0.0",
    catalogUrl="https://example.org/catalog",format="opds1",
    rightsUrl="https://example.org/rights",status="active",
    checkMode="manual",lastReviewed=str(TODAY))


class CatalogTests(unittest.TestCase):
    def test_valid_schema(self):
        for fmt in ("opds1", "opds2", "chapter-json"):
            with self.subTest(format=fmt):
                validate({"schemaVersion":1,"sources":[dict(FIXTURE,format=fmt)]},TODAY)
        with self.assertRaises(ValueError):
            validate({"schemaVersion":1,"sources":[dict(FIXTURE,format="javascript")]},TODAY)

    def test_duplicate_and_credentials_rejected(self):
        for items in ([FIXTURE,FIXTURE],[dict(FIXTURE,catalogUrl="https://user:pass@example.org/catalog")]):
            with self.assertRaises(ValueError):
                validate({"schemaVersion":1,"sources":items},TODAY)

    def test_stale_active_and_automated_probe_rejected(self):
        for entry in (dict(FIXTURE,lastReviewed="2025-01-01"),dict(FIXTURE,checkMode="head")):
            with self.assertRaises(ValueError):
                validate({"schemaVersion":1,"sources":[entry]},TODAY)

    def test_client_limits_and_unsafe_urls(self):
        for entry in (dict(FIXTURE, token="secret"),
                      dict(FIXTURE, catalogUrl="https://example.org/feed?token=secret"),
                      dict(FIXTURE, catalogUrl="https://host.local/feed"),
                      dict(FIXTURE, catalogUrl="https://127.0.0.1/feed"),
                      dict(FIXTURE, catalogUrl="https://example.org:123/feed"),
                      dict(FIXTURE, lastReviewed="20260228"),
                      dict(FIXTURE, name="x"*201)):
            with self.assertRaises(ValueError):
                validate({"schemaVersion":1,"sources":[entry]},TODAY)
        with self.assertRaises(ValueError):
            validate({"schemaVersion":True,"sources":[]},TODAY)
        with self.assertRaises(ValueError):
            validate({"schemaVersion":1,"sources":[dict(FIXTURE,key=f"k{i}") for i in range(201)]},TODAY)
