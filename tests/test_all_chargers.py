"""The national view reads every page, including unindexed chargers."""
import json
import sys
import types

import pytest

from functions import get_chargers


class ScanTable:
    def __init__(self, fail=False):
        self.calls = []
        self.fail = fail

    def scan(self, **arguments):
        self.calls.append(arguments)
        if self.fail:
            raise RuntimeError("private detail")
        if len(self.calls) == 1:
            assert arguments == {}
            return {"Items": [], "LastEvaluatedKey": {"chargerId": "1"}}
        assert arguments == {"ExclusiveStartKey": {"chargerId": "1"}}
        return {"Items": [{"chargerId": "9"}, {"chargerId": "2", "town": "nis"}]}


@pytest.mark.parametrize("fail", [False, True])
def test_all_scan_pages_and_failure_without_partial_results(monkeypatch, fail):
    table = ScanTable(fail)
    monkeypatch.setitem(sys.modules, "functions.db", types.SimpleNamespace(table=table))
    response = get_chargers.handler({"queryStringParameters": {"all": "true"}}, None)
    body = json.loads(response["body"])
    if fail:
        assert response["statusCode"] == 500
        assert body == {"message": "Greška pri čitanju punjača."}
    else:
        assert response["statusCode"] == 200
        assert body == {"chargers": [{"chargerId": "2", "town": "nis"}, {"chargerId": "9"}],
                        "count": 2, "town": None, "townLabel": "Cela Srbija"}
        assert len(table.calls) == 2


@pytest.mark.parametrize("parameters", [{"all": "false"}, {"all": True}, {"all": ""},
                                        {"all": "true", "town": "Beograd"}])
def test_all_rejects_unsupported_or_mixed_parameters(parameters):
    assert get_chargers.handler({"queryStringParameters": parameters}, None)["statusCode"] == 400
