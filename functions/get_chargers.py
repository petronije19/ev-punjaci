"""Read cached chargers by canonical town through TownIndex."""

import logging
import sys

from functions.responses import json_response
from functions.towns import normalize_town, resolve_town

LOGGER = logging.getLogger(__name__)
if not LOGGER.hasHandlers():
    LOGGER.addHandler(logging.StreamHandler(sys.stdout))


def query_chargers(table, town):
    arguments = {
        "IndexName": "TownIndex",
        "KeyConditionExpression": "#town = :town",
        "ExpressionAttributeNames": {"#town": "town"},
        "ExpressionAttributeValues": {":town": town},
    }
    items = []
    while True:
        page = table.query(**arguments)
        items.extend(page["Items"])
        key = page.get("LastEvaluatedKey")
        if not key:
            return sorted(items, key=lambda item: item["chargerId"])
        arguments["ExclusiveStartKey"] = key


def handler(event, context):
    parameters = event.get("queryStringParameters") or {}
    if not isinstance(parameters, dict) or set(parameters) != {"town"}:
        return json_response(400, {"message": "Unesite samo parametar town."})
    town = normalize_town(parameters["town"])
    if not town:
        return json_response(400, {
            "message": "Unesite naziv grada (najviše 100 znakova).",
        })
    if town == "palilula":
        return json_response(400, {
            "code": "AMBIGUOUS_TOWN",
            "message": (
                "Palilula postoji u Beogradu i Nišu. "
                "Upišite Beograd ili Niš."
            ),
        })
    try:
        # db's module-level client is cached after this first import.
        from functions.db import table

        items = query_chargers(table, town)
        return json_response(200, {
            "chargers": items, "count": len(items), "town": town,
            "townLabel": resolve_town(parameters["town"])["townLabel"],
        })
    except Exception as error:
        LOGGER.error("query_failed error_type=%s", type(error).__name__)
        return json_response(500, {"message": "Greška pri čitanju punjača."})
