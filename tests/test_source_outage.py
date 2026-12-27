"""Source failures must preserve the previous cache and report only safe categories."""
import copy
import io
import sys
import types
from urllib.error import HTTPError, URLError

import pytest

from functions import sync_chargers as sync
from test_sync_chargers import FakeTable


@pytest.mark.parametrize('failure,reason', [
    (HTTPError('private-url', 503, 'private-secret', {}, None), 'http status=503'),
    (TimeoutError('private-secret'), 'timeout'),
    (URLError('private-secret'), 'network'),
    (None, 'invalid_json'),
])
def test_source_failure_keeps_cache_and_logs_safe_reason(failure, reason, monkeypatch, caplog):
    table = FakeTable([1, 2, 3])
    before = copy.deepcopy(table.items)
    monkeypatch.setitem(sys.modules, 'functions.db', types.SimpleNamespace(table=table))
    monkeypatch.setenv('OCM_API_KEY', 'private-secret')

    def download(*args, **kwargs):
        if failure is not None:
            raise failure
        return io.BytesIO(b'bad-json-private-secret')

    monkeypatch.setattr('urllib.request.urlopen', download)
    with pytest.raises(RuntimeError, match='Charger sync failed') as caught:
        sync.handler({'source': 'aws.events'}, None)
    assert table.items == before
    assert table.calls == []
    assert 'ocm_download_failed cause=' + reason in caplog.text
    assert 'sync_failed trigger=scheduled error_type=RuntimeError' in caplog.text
    for forbidden in ('private-secret', 'private-url', 'X-API-Key'):
        assert forbidden not in caplog.text + str(caught.value)
