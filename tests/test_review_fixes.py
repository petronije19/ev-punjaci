import io
import subprocess
import sys
from urllib.error import HTTPError, URLError

import pytest

from functions import charger_data, sync_chargers


@pytest.mark.parametrize("failure,expected", [
    (HTTPError("private-url", 401, "private-message", {}, None), "http status=401"),
    (HTTPError("private-url", 403, "private-message", {}, None), "http status=403"),
    (HTTPError("private-url", 500, "private-message", {}, None), "http status=500"),
    (TimeoutError("private-message"), "timeout"),
    (URLError(TimeoutError("private-message")), "timeout"),
    (URLError("private-message"), "network"),
    (None, "invalid_json"),
])
def test_fetch_logs_only_safe_error_category(
    failure, expected, monkeypatch, caplog,
):
    secret = "unit-test-placeholder"
    monkeypatch.setenv("OCM_API_KEY", secret)

    def download(*args, **kwargs):
        if failure is not None:
            raise failure
        return io.BytesIO(b"not json; unit-test-placeholder")

    monkeypatch.setattr("urllib.request.urlopen", download)
    with pytest.raises(RuntimeError, match="OCM download failed"):
        sync_chargers.fetch_chargers()
    assert "ocm_download_failed cause=" + expected in caplog.text
    for forbidden in (secret, "private-url", "private-message", "X-API-Key"):
        assert forbidden not in caplog.text


@pytest.mark.parametrize("module", ["sync_chargers", "get_chargers"])
def test_existing_root_handler_receives_exactly_one_event(module):
    program = f"""
import logging
import sys
logging.basicConfig(stream=sys.stdout, level=logging.INFO)
from functions import {module} as module
module.LOGGER.error('one-unique-event')
"""
    result = subprocess.run(
        [sys.executable, "-c", program], capture_output=True, text=True,
    )
    assert result.returncode == 0
    assert result.stdout.count("one-unique-event") == 1


def test_charger_id_parser_is_public_and_shared():
    parse = getattr(charger_data, "parse_charger_id", None)
    assert callable(parse)
    assert parse("00123") == "123"
    with pytest.raises(ValueError):
        parse(True)
