import copy
import io
import json
from urllib.error import HTTPError, URLError

import pytest

from functions import sync_chargers as sync


def row(identifier, **changes):
    result = {
        "ID": identifier,
        "AddressInfo": {
            "Latitude": 44.81, "Longitude": 20.46, "Town": "Zemun",
        },
    }
    result.update(changes)
    return result


class FakeTable:
    def __init__(self, ids=(), fail=None):
        self.items = {str(i): {"chargerId": str(i)} for i in ids}
        self.calls = []
        self.fail = fail

    def scan(self, **kwargs):
        self.calls.append(("scan", kwargs))
        assert kwargs["ConsistentRead"] is True
        assert kwargs["ProjectionExpression"] == "chargerId"
        if self.fail == "scan":
            raise RuntimeError("scan failed")
        ids = sorted(self.items)
        start = ids.index(kwargs["ExclusiveStartKey"]["chargerId"]) + 1 if (
            "ExclusiveStartKey" in kwargs
        ) else 0
        selected = ids[start:start + 2]
        result = {"Items": [{"chargerId": i} for i in selected]}
        if start + 2 < len(ids):
            result["LastEvaluatedKey"] = {"chargerId": selected[-1]}
        return result

    def batch_writer(self, **kwargs):
        assert kwargs == {"overwrite_by_pkeys": ["chargerId"]}
        return self

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def put_item(self, *, Item):
        self.calls.append(("put", Item["chargerId"]))
        if self.fail == "put":
            raise RuntimeError("put failed")
        self.items[Item["chargerId"]] = Item

    def delete_item(self, *, Key):
        self.calls.append(("delete", Key["chargerId"]))
        if self.fail == "delete":
            raise RuntimeError("delete failed")
        self.items.pop(Key["chargerId"], None)


@pytest.mark.parametrize(
    "rows", [None, {}, [], [row(i) for i in range(10000)]]
)
def test_suspicious_download_never_changes_table(rows):
    table = FakeTable([1])
    with pytest.raises(ValueError):
        sync.synchronize(table, rows)
    assert table.items == {"1": {"chargerId": "1"}}
    assert not any(c[0] in {"put", "delete"} for c in table.calls)


def test_scan_paginates_then_all_writes_precede_deletes():
    table = FakeTable(range(1, 6))
    result = sync.synchronize(table, [row(i) for i in range(2, 6)])
    assert set(table.items) == {"2", "3", "4", "5"}
    assert result["written"] == 4
    assert result["deleted"] == 1
    actions = [c[0] for c in table.calls]
    assert actions.count("scan") == 3
    assert (
        max(i for i, a in enumerate(actions) if a == "put")
        < actions.index("delete")
    )


@pytest.mark.parametrize("remaining,accepted", [(8, True), (7, False)])
def test_count_drop_boundary(remaining, accepted):
    table = FakeTable(range(1, 11))
    rows = [row(i) for i in range(1, remaining + 1)]
    if accepted:
        sync.synchronize(table, rows)
        assert len(table.items) == 8
    else:
        with pytest.raises(ValueError):
            sync.synchronize(table, rows)
        assert len(table.items) == 10
        assert not any(c[0] in {"put", "delete"} for c in table.calls)


def test_exact_twenty_percent_invalid_preserves_known_old_id(caplog):
    table = FakeTable(range(1, 6))
    broken = row(5, AddressInfo={"Latitude": None, "Longitude": 20})
    result = sync.synchronize(table, [row(i) for i in range(1, 5)] + [broken])
    assert table.items["5"] == {"chargerId": "5"}
    assert result["invalid"] == 1
    assert result["preserved"] == 1
    assert "5" in caplog.text
    assert "invalid" in caplog.text


def test_more_than_twenty_percent_invalid_rejects_before_writes():
    table = FakeTable([1, 2, 3, 4])
    with pytest.raises(ValueError):
        sync.synchronize(
            table, [row(1), row(2), row(3), row(4, AddressInfo={})]
        )
    assert not any(c[0] in {"put", "delete"} for c in table.calls)


def test_all_invalid_cannot_replace_table():
    table = FakeTable([1])
    with pytest.raises(ValueError):
        sync.synchronize(table, [None])
    assert len(table.items) == 1


@pytest.mark.parametrize("failure", ["scan", "put", "delete"])
def test_partial_failures_are_visible_and_write_failure_never_deletes(failure):
    table = FakeTable(range(1, 6), fail=failure)
    with pytest.raises(RuntimeError):
        sync.synchronize(table, [row(i) for i in range(2, 6)])
    if failure != "delete":
        assert not any(c[0] == "delete" for c in table.calls)


def test_duplicates_choose_valid_then_latest_utc_then_smallest_json(caplog):
    base = row(1, DateLastStatusUpdate="2025-01-01T00:00:00Z")
    newest = row(1, DateLastStatusUpdate="2026-01-01T00:00:00+00:00")
    newest["AddressInfo"]["Title"] = "A"
    tie = copy.deepcopy(newest)
    tie["AddressInfo"]["Title"] = "B"
    invalid_date = row(1, DateLastStatusUpdate="tomorrow")
    broken = row(
        1, AddressInfo={}, DateLastStatusUpdate="2027-01-01T00:00:00Z"
    )
    rows = [base, newest, tie, invalid_date, broken]
    first = FakeTable()
    second = FakeTable()
    sync.synchronize(first, rows)
    sync.synchronize(second, rows[::-1])
    assert first.items == second.items
    assert first.items["1"]["title"] == "A"
    assert "duplicate" in caplog.text
    assert [c[0] for c in first.calls].count("put") == 1


def test_unknown_bad_id_is_counted_without_protecting_unrelated_item():
    table = FakeTable(range(1, 6))
    result = sync.synchronize(
        table, [row(i) for i in range(1, 5)] + [row(True)]
    )
    assert result["invalid"] == 1
    assert "5" not in table.items


def test_repeated_sync_is_idempotent():
    table = FakeTable()
    rows = [row(1), row(2)]
    sync.synchronize(table, rows)
    first = copy.deepcopy(table.items)
    sync.synchronize(table, rows)
    assert table.items == first


def test_fetch_uses_header_one_request_and_fifteen_second_timeout(monkeypatch):
    calls = []
    monkeypatch.setenv("OCM_API_KEY", "unit-test-placeholder")

    def open_request(request, timeout):
        calls.append(request)
        assert timeout == 15
        assert request.get_header("X-api-key") == "unit-test-placeholder"
        assert "key=" not in request.full_url.lower()
        assert "countrycode=RS" in request.full_url
        assert "maxresults=10000" in request.full_url
        assert request.get_header("User-agent")
        return io.BytesIO(json.dumps([row(1)]).encode())

    monkeypatch.setattr("urllib.request.urlopen", open_request)
    assert sync.fetch_chargers() == [row(1)]
    assert len(calls) == 1


@pytest.mark.parametrize(
    "error",
    [URLError("network"), HTTPError("url", 500, "error", {}, None)],
)
def test_fetch_errors_do_not_expose_request_details(monkeypatch, error):
    monkeypatch.setenv("OCM_API_KEY", "unit-test-placeholder")

    def failed_request(*args, **kwargs):
        raise error

    monkeypatch.setattr("urllib.request.urlopen", failed_request)
    with pytest.raises(RuntimeError, match="OCM download failed") as caught:
        sync.fetch_chargers()
    assert "unit-test-placeholder" not in str(caught.value)


def test_invalid_json_is_rejected(monkeypatch):
    monkeypatch.setenv("OCM_API_KEY", "unit-test-placeholder")
    monkeypatch.setattr(
        "urllib.request.urlopen", lambda *a, **kw: io.BytesIO(b"bad json")
    )
    with pytest.raises(RuntimeError, match="OCM download failed"):
        sync.fetch_chargers()


def test_handler_labels_scheduled_completion_and_raises_on_failure(
    monkeypatch, caplog,
):
    import sys
    import types

    table = FakeTable()
    monkeypatch.setitem(
        sys.modules, "functions.db", types.SimpleNamespace(table=table)
    )
    monkeypatch.setattr(sync, "fetch_chargers", lambda: [row(1)])
    assert sync.handler({"source": "aws.events"}, None)["count"] == 1
    assert "sync_complete trigger=scheduled" in caplog.text
    monkeypatch.setattr(sync, "fetch_chargers", lambda: [])
    with pytest.raises(RuntimeError, match="Charger sync failed"):
        sync.handler({}, None)
    assert "sync_failed trigger=manual" in caplog.text


def test_fresh_lambda_process_emits_completion_to_stdout():
    import subprocess
    import sys

    program = """
import sys
import types
from functions import sync_chargers as sync
sys.modules['functions.db'] = types.SimpleNamespace(table=object())
sync.fetch_chargers = lambda: []
sync.synchronize = lambda table, rows: {'count': 1}
sync.handler({'source': 'aws.events'}, None)
"""
    result = subprocess.run(
        [sys.executable, "-c", program], capture_output=True, text=True,
    )
    assert result.returncode == 0
    assert "sync_complete trigger=scheduled" in result.stdout
