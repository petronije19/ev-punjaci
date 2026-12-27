"""Read one cached charger by its primary key, without external requests."""
import logging
import sys

from functions.charger_data import parse_charger_id
from functions.responses import json_response

LOGGER = logging.getLogger(__name__)
if not LOGGER.hasHandlers():
    LOGGER.addHandler(logging.StreamHandler(sys.stdout))


def handler(event, context):
    parameters = event.get("pathParameters") or {}
    try:
        if not isinstance(parameters, dict):
            raise ValueError("Invalid path parameters")
        identifier = parse_charger_id(parameters.get("id"))
    except ValueError:
        return json_response(400, {"message": "Unesite pozitivan ceo ID punjača."})
    try:
        from functions.db import table

        result = table.get_item(
            Key={"chargerId": identifier}, ConsistentRead=True,
        )
        if "Item" not in result:
            return json_response(404, {"message": "Punjač nije pronađen."})
        return json_response(200, {"charger": result["Item"]})
    except Exception as error:
        LOGGER.error("detail_failed error_type=%s", type(error).__name__)
        return json_response(500, {"message": "Greška pri čitanju detalja punjača."})
