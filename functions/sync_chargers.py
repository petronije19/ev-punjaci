"""Download, validate and replace the cached Serbian charger set."""

import json
import logging
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

from functions.charger_data import parse_charger_id, to_item

LOGGER = logging.getLogger(__name__)
LOGGER.setLevel(logging.INFO)
if not LOGGER.hasHandlers():
    LOGGER.addHandler(logging.StreamHandler(sys.stdout))
OCM_URL = "https://api.openchargemap.io/v3/poi/"
MAX_RESULTS = 10000


def fetch_chargers():
    query = urllib.parse.urlencode({
        "countrycode": "RS", "maxresults": MAX_RESULTS,
        "compact": "false", "verbose": "false", "output": "json",
    })
    request = urllib.request.Request(
        f"{OCM_URL}?{query}",
        headers={
            "X-API-Key": os.environ["OCM_API_KEY"],
            "User-Agent": "EV-Punjaci-Serbia/1.0 (university project)",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        LOGGER.error("ocm_download_failed cause=http status=%d", error.code)
    except TimeoutError:
        LOGGER.error("ocm_download_failed cause=timeout")
    except urllib.error.URLError as error:
        cause = "timeout" if isinstance(error.reason, TimeoutError) else "network"
        LOGGER.error("ocm_download_failed cause=%s", cause)
    except OSError:
        LOGGER.error("ocm_download_failed cause=network")
    except ValueError:
        LOGGER.error("ocm_download_failed cause=invalid_json")
    # External error messages and headers may contain credentials.
    raise RuntimeError("OCM download failed") from None


def _updated_at(row):
    value = row.get("DateLastStatusUpdate")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if (
            parsed.utcoffset() is None
            or parsed.utcoffset().total_seconds() != 0
        ):
            return datetime.min.replace(tzinfo=timezone.utc)
        return parsed
    except (AttributeError, TypeError, ValueError):
        return datetime.min.replace(tzinfo=timezone.utc)


def _select_rows(rows):
    known_ids = set()
    selected = {}
    invalid = 0
    for row in rows:
        try:
            identifier = (
                parse_charger_id(row.get("ID")) if isinstance(row, dict) else None
            )
        except ValueError:
            identifier = None
        if identifier is not None:
            if identifier in known_ids:
                LOGGER.warning("duplicate row id=%s", identifier)
            known_ids.add(identifier)
        try:
            item = to_item(row)
        except ValueError as error:
            invalid += 1
            LOGGER.warning("invalid row id=%s reason=%s", identifier, error)
            continue
        candidate = (_updated_at(row), json.dumps(
            row, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        ), item)
        old = selected.get(identifier)
        if old is None or candidate[0] > old[0] or (
            candidate[0] == old[0] and candidate[1] < old[1]
        ):
            selected[identifier] = candidate
    return known_ids, {i: c[2] for i, c in selected.items()}, invalid


def _existing_ids(table):
    ids = set()
    arguments = {"ProjectionExpression": "chargerId", "ConsistentRead": True}
    while True:
        page = table.scan(**arguments)
        ids.update(item["chargerId"] for item in page["Items"])
        key = page.get("LastEvaluatedKey")
        if not key:
            return ids
        arguments["ExclusiveStartKey"] = key


def synchronize(table, rows):
    if not isinstance(rows, list) or not rows or len(rows) >= MAX_RESULTS:
        LOGGER.error("sync_rejected reason=empty_invalid_or_limit")
        raise ValueError("Download empty, invalid or possibly truncated")
    known_ids, valid, invalid = _select_rows(rows)
    if not valid or invalid * 5 > len(rows):
        LOGGER.error(
            "sync_rejected reason=invalid_rows received=%s invalid=%s",
            len(rows), invalid,
        )
        raise ValueError("Too many invalid rows or no valid chargers")
    existing = _existing_ids(table)
    protected = (known_ids - valid.keys()) & existing
    target_count = len(valid) + len(protected)
    if target_count * 5 < len(existing) * 4:
        LOGGER.error(
            "sync_rejected reason=count_drop previous=%s target=%s",
            len(existing), target_count,
        )
        raise ValueError("Target count dropped by more than 20 percent")
    # Exiting the first writer flushes every upsert before any deletion starts.
    with table.batch_writer(overwrite_by_pkeys=["chargerId"]) as writer:
        for identifier in sorted(valid):
            writer.put_item(Item=valid[identifier])
    absent = existing - known_ids
    with table.batch_writer(overwrite_by_pkeys=["chargerId"]) as writer:
        for identifier in sorted(absent):
            writer.delete_item(Key={"chargerId": identifier})
    return {
        "received": len(rows), "invalid": invalid, "previous": len(existing),
        "written": len(valid), "preserved": len(protected),
        "deleted": len(absent), "count": target_count,
    }


def handler(event, context):
    # db caches its client on first import; pure tests need no AWS dependency.
    from functions.db import table

    trigger = "scheduled" if event.get("source") == "aws.events" else "manual"
    try:
        result = synchronize(table, fetch_chargers())
    except Exception as error:
        LOGGER.error(
            "sync_failed trigger=%s error_type=%s",
            trigger, type(error).__name__,
        )
        raise RuntimeError(
            "Charger sync failed; inspect validation logs"
        ) from None
    LOGGER.info(
        "sync_complete trigger=%s summary=%s", trigger, json.dumps(result)
    )
    return result
