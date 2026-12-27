import json
import sys
import types
from decimal import Decimal

import pytest

from functions import get_chargers


class FakeTable:
    def __init__(self, pages=None, fail_at=None):
        self.pages = pages if pages is not None else [
            [{"chargerId": "1", "latitude": Decimal("44.81"),
              "isRecentlyVerified": False, "numberOfConnectors": None}],
            [{"chargerId": "2", "numberOfConnectors": Decimal("0")}],
        ]
        self.calls = []
        self.fail_at = fail_at

    def query(self, **arguments):
        self.calls.append(arguments)
        assert arguments["IndexName"] == "TownIndex"
        assert arguments["KeyConditionExpression"] == "#town = :town"
        assert arguments["ExpressionAttributeNames"] == {"#town": "town"}
        if arguments["ExpressionAttributeValues"][":town"] != "beograd":
            return {"Items": []}
        index = len(self.calls) - 1
        if index == self.fail_at:
            raise RuntimeError("private database detail")
        if index:
            assert arguments["ExclusiveStartKey"] == {"chargerId": str(index)}
        result = {"Items": self.pages[index]}
        if index + 1 < len(self.pages):
            result["LastEvaluatedKey"] = {"chargerId": str(index + 1)}
        return result


@pytest.fixture
def table(monkeypatch):
    table = FakeTable()
    monkeypatch.setitem(
        sys.modules, "functions.db", types.SimpleNamespace(table=table),
    )
    return table


def invoke(parameters):
    return get_chargers.handler({"queryStringParameters": parameters}, None)


def test_bare_palilula_explains_both_cities_without_query(table):
    response = invoke({"town": "Палилула"})
    body = json.loads(response["body"])
    assert response["statusCode"] == 400
    assert body["code"] == "AMBIGUOUS_TOWN"
    assert "Beogradu" in body["message"]
    assert "Nišu" in body["message"]
    assert "Upišite" in body["message"]
    assert not table.calls


@pytest.mark.parametrize("town", ["Beograd", "Београд", "Zemun", " BEOGRAD "])
def test_shared_normalization_and_all_query_pages(town, table):
    response = invoke({"town": town})
    body = json.loads(response["body"])
    assert response["statusCode"] == 200
    assert body["town"] == "beograd"
    assert body["townLabel"] == "Beograd"
    assert body["count"] == 2
    assert [i["chargerId"] for i in body["chargers"]] == ["1", "2"]
    assert len(table.calls) == 2
    assert all(c["ExpressionAttributeValues"] == {":town": "beograd"}
               for c in table.calls)


@pytest.mark.parametrize("parameters", [
    None, {}, {"town": ""}, {"town": "   "}, {"town": "a" * 101},
    {"town": None}, {"town": 5}, {"town": ["Beograd"]},
    {"town": "N/A"}, {"town": "123"}, "Beograd",
    {"all": "false"}, {"town": "Beograd", "all": "true"},
    {"town": "Beograd", "unexpected": "yes"},
])
def test_invalid_input_returns_four_hundred_before_query(parameters, table):
    response = invoke(parameters)
    assert response["statusCode"] == 400
    assert json.loads(response["body"])["message"]
    assert not table.calls


def test_unknown_town_is_success_with_empty_list(table):
    response = invoke({"town": "Nepostojeći grad"})
    body = json.loads(response["body"])
    assert response["statusCode"] == 200
    assert body == {
        "town": "nepostojeci grad", "townLabel": "Nepostojeći grad",
        "count": 0, "chargers": [],
    }


def test_decimal_false_zero_and_null_are_preserved(table):
    response = invoke({"town": "Beograd"})
    body = json.loads(response["body"])
    assert response["headers"]["Content-Type"].startswith("application/json")
    first, second = body["chargers"]
    assert first["latitude"] == 44.81
    assert first["isRecentlyVerified"] is False
    assert first["numberOfConnectors"] is None
    assert second["numberOfConnectors"] == 0
    assert isinstance(second["numberOfConnectors"], int)


def test_empty_page_with_continuation_is_not_the_end(table):
    table.pages = [[], [{"chargerId": "2"}]]
    body = json.loads(invoke({"town": "Beograd"})["body"])
    assert body["count"] == 1
    assert body["chargers"] == [{"chargerId": "2"}]
    assert len(table.calls) == 2


@pytest.mark.parametrize("fail_at", [0, 1])
def test_database_failure_returns_no_partial_data_or_internals(fail_at, table):
    table.fail_at = fail_at
    response = invoke({"town": "Beograd"})
    body = json.loads(response["body"])
    assert response["statusCode"] == 500
    assert body == {"message": "Greška pri čitanju punjača."}
    assert "private database detail" not in response["body"]
    assert "chargers" not in body


def test_reader_never_requests_ocm(table, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("Reader must not call external HTTP")

    monkeypatch.setattr("urllib.request.urlopen", forbidden)
    assert invoke({"town": "Beograd"})["statusCode"] == 200
