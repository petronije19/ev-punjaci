"""A detail reader uses one primary-key lookup and preserves optional values."""
import json
import sys
import types
from decimal import Decimal

import pytest

from functions import get_charger


class FakeTable:
    def __init__(self, item=None, fail=False):
        self.item = item
        self.fail = fail
        self.calls = []

    def get_item(self, **arguments):
        self.calls.append(arguments)
        if self.fail:
            raise RuntimeError("private detail")
        return {"Item": self.item} if self.item is not None else {}


@pytest.fixture
def table(monkeypatch):
    value = FakeTable({"chargerId": "901", "connections": [
        {"type": "Type 2", "powerKw": Decimal("0"), "quantity": None},
    ], "usageCost": None, "isRecentlyVerified": False})
    monkeypatch.setitem(sys.modules, "functions.db", types.SimpleNamespace(table=value))
    return value


def invoke(identifier):
    return get_charger.handler({"pathParameters": {"id": identifier}}, None)


def test_get_item_uses_canonical_id_and_preserves_zero_false_null(table):
    response = invoke("00901")
    assert response["statusCode"] == 200
    item = json.loads(response["body"])["charger"]
    assert item["chargerId"] == "901"
    assert item["connections"][0]["powerKw"] == 0
    assert item["connections"][0]["quantity"] is None
    assert item["isRecentlyVerified"] is False
    assert table.calls == [{"Key": {"chargerId": "901"}, "ConsistentRead": True}]


@pytest.mark.parametrize("identifier", [None, "", "0", "-1", "1.2", "bad", True, []])
def test_invalid_ids_return_four_hundred_without_read(identifier, table):
    assert invoke(identifier)["statusCode"] == 400
    assert not table.calls


def test_missing_item_is_not_found(table):
    table.item = None
    response = invoke("901")
    assert response["statusCode"] == 404
    assert json.loads(response["body"])["message"]


def test_failed_read_hides_internal_details(table, caplog):
    table.fail = True
    response = invoke("901")
    assert response["statusCode"] == 500
    assert "private detail" not in response["body"]
    assert "private detail" not in caplog.text


def test_reader_does_not_request_ocm(table, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("No external HTTP in the detail reader")

    monkeypatch.setattr("urllib.request.urlopen", forbidden)
    assert invoke("901")["statusCode"] == 200
