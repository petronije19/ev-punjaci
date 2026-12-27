"""Pure conversion of one OCM location into a DynamoDB-compatible item."""

import math
import re
from decimal import Decimal

from functions.towns import resolve_town, valid_coordinates


def _text(value):
    return value.strip() or None if isinstance(value, str) else None


def _count(value):
    return (
        value
        if isinstance(value, int)
        and not isinstance(value, bool)
        and value >= 0
        else None
    )


def _decimal(value):
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        return None
    return Decimal(str(value)) if math.isfinite(value) and value >= 0 else None


def parse_charger_id(value):
    if isinstance(value, str) and re.fullmatch(r"[0-9]+", value.strip()):
        value = int(value.strip())
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError("Charger ID must be a positive integer")
    return str(value)


def _connection(connection):
    if not isinstance(connection, dict):
        connection = {}
    kind = connection.get("ConnectionType")
    return {
        "connectionTypeId": _count(connection.get("ConnectionTypeID")),
        "type": _text(kind.get("Title")) if isinstance(kind, dict) else None,
        "powerKw": _decimal(connection.get("PowerKW")),
        "quantity": _count(connection.get("Quantity")),
    }


def to_item(charger):
    if not isinstance(charger, dict):
        raise ValueError("Charger must be an object")
    identifier = parse_charger_id(charger.get("ID"))
    address = charger.get("AddressInfo")
    if not isinstance(address, dict) or not valid_coordinates(
        address.get("Latitude"), address.get("Longitude")
    ):
        raise ValueError("Charger coordinates are missing or invalid")
    raw_town = address.get("Town")
    town = resolve_town(raw_town, address["Latitude"], address["Longitude"])
    raw_connections = charger.get("Connections")
    connections = (
        [_connection(c) for c in raw_connections]
        if isinstance(raw_connections, list)
        else []
    )
    # A partial connector sum would look precise while silently losing sockets.
    complete = bool(connections) and all(
        c["quantity"] is not None for c in connections
    )
    provider = charger.get("DataProvider")
    provider = provider if isinstance(provider, dict) else {}
    verified = charger.get("IsRecentlyVerified")
    result = {
        "chargerId": identifier,
        "townRaw": raw_town if isinstance(raw_town, str) else None,
        "townLabel": town["townLabel"],
        "townSource": town["townSource"],
        "townDistanceKm": (
            Decimal(str(town["townDistanceKm"]))
            if town["townDistanceKm"] is not None
            else None
        ),
        "title": _text(address.get("Title")),
        "addressLine1": _text(address.get("AddressLine1")),
        "postcode": _text(address.get("Postcode")),
        "latitude": Decimal(str(address["Latitude"])),
        "longitude": Decimal(str(address["Longitude"])),
        "numberOfConnectors": (
            sum(c["quantity"] for c in connections) if complete else None
        ),
        "numberOfPoints": _count(charger.get("NumberOfPoints")),
        "isRecentlyVerified": verified if isinstance(verified, bool) else None,
        "connections": connections,
        "usageCost": _text(charger.get("UsageCost")),
        "dataProviderId": _count(charger.get("DataProviderID")),
        "dataProviderName": _text(provider.get("Title")),
        "dataProviderLicense": _text(provider.get("License")),
        "dataProviderUrl": _text(provider.get("WebsiteURL")),
    }
    # DynamoDB rejects an empty string as a secondary-index key.
    if town["town"]:
        result["town"] = town["town"]
    return result
