import copy
from decimal import Decimal

import pytest

from functions.charger_data import to_item


@pytest.fixture
def charger():
    return {
        "ID": 123,
        "AddressInfo": {
            "Title": "Station",
            "Town": " Novi Sad ",
            "AddressLine1": "Street 1",
            "Postcode": "21000",
            "Latitude": 45.25,
            "Longitude": 19.84,
        },
        "Connections": [
            {"ConnectionTypeID": 33, "Quantity": 2, "PowerKW": 50.5}
        ],
        "NumberOfPoints": 1,
        "IsRecentlyVerified": False,
        "UsageCost": "Free",
    }


def test_converter_preserves_raw_town_and_distinguishes_connectors_from_places(
    charger,
):
    before = copy.deepcopy(charger)
    result = to_item(charger)
    assert charger == before
    assert result["chargerId"] == "123"
    assert result["townRaw"] == " Novi Sad "
    assert result["town"] == "novi sad"
    assert result["townSource"] == "text"
    assert result["numberOfConnectors"] == 2
    assert result["numberOfPoints"] == 1
    assert result["isRecentlyVerified"] is False
    assert result["latitude"] == Decimal("45.25")
    assert result["longitude"] == Decimal("19.84")
    assert isinstance(result["latitude"], Decimal)


@pytest.mark.parametrize(
    "quantities,expected",
    [
        ([2, 4], 6),
        ([0], 0),
        ([2, None], None),
        ([False], None),
        ([1.5], None),
        ([-1], None),
        ([], None),
    ],
)
def test_connector_count_requires_complete_valid_quantities(
    charger, quantities, expected
):
    charger["Connections"] = [{"Quantity": q} for q in quantities]
    assert to_item(charger)["numberOfConnectors"] == expected


def test_missing_optionals_are_explicit_nulls_not_fake_values(charger):
    for field in [
        "Connections",
        "NumberOfPoints",
        "IsRecentlyVerified",
        "UsageCost",
    ]:
        charger.pop(field, None)
    for field in ["Title", "AddressLine1", "Postcode"]:
        charger["AddressInfo"].pop(field, None)
    result = to_item(charger)
    for field in [
        "numberOfConnectors",
        "numberOfPoints",
        "isRecentlyVerified",
        "usageCost",
        "title",
        "addressLine1",
        "postcode",
    ]:
        assert result[field] is None


def test_coordinate_town_and_distance_are_serializable_without_float(charger):
    charger["AddressInfo"].update(
        Town=None, Latitude=43.86083, Longitude=21.40778
    )
    result = to_item(charger)
    assert result["town"] == "paracin"
    assert result["townRaw"] is None
    assert result["townSource"] == "coordinates"
    assert isinstance(result["townDistanceKm"], Decimal)
    assert result["connections"][0]["powerKw"] == Decimal("50.5")

    def inspect(value):
        assert not isinstance(value, float)
        if isinstance(value, dict):
            for item in value.values():
                inspect(item)
        elif isinstance(value, list):
            for item in value:
                inspect(item)

    inspect(result)


def test_unknown_town_does_not_create_empty_index_attribute(charger):
    charger["AddressInfo"].update(
        Town=None, Latitude=0, Longitude=0, Postcode="11000"
    )
    result = to_item(charger)
    assert "town" not in result
    assert result["townSource"] == "unknown"
    assert result["townLabel"] is None


@pytest.mark.parametrize(
    "identifier", [None, True, False, 0, -1, 1.5, "abc", {}, []]
)
def test_invalid_id_is_reported_as_value_error(charger, identifier):
    charger["ID"] = identifier
    with pytest.raises(ValueError):
        to_item(charger)


def test_numeric_string_id_is_canonicalized(charger):
    charger["ID"] = " 000123 "
    assert to_item(charger)["chargerId"] == "123"


@pytest.mark.parametrize(
    "latitude,longitude",
    [
        (None, 20),
        (True, 20),
        ("44.8", 20),
        (91, 20),
        (44, 181),
        (float("nan"), 20),
        (44, float("inf")),
    ],
)
def test_bad_coordinates_are_rejected_without_fabricating_a_location(
    charger, latitude, longitude
):
    charger["AddressInfo"].update(Latitude=latitude, Longitude=longitude)
    with pytest.raises(ValueError):
        to_item(charger)


@pytest.mark.parametrize("address", [None, [], 1, "address"])
def test_malformed_address_is_rejected(charger, address):
    charger["AddressInfo"] = address
    with pytest.raises(ValueError):
        to_item(charger)


def test_false_and_zero_are_not_missing(charger):
    charger["NumberOfPoints"] = 0
    charger["Connections"] = [{"Quantity": 0}]
    result = to_item(charger)
    assert result["numberOfPoints"] == 0
    assert result["numberOfConnectors"] == 0
    assert result["isRecentlyVerified"] is False


def test_details_are_kept_instead_of_requiring_an_ocm_call(charger):
    charger["Connections"][0]["ConnectionType"] = {"Title": "CCS"}
    charger["DataProviderID"] = 1
    charger["DataProvider"] = {
        "Title": "Provider",
        "License": "CC BY 4.0",
        "WebsiteURL": "https://example.org",
    }
    result = to_item(charger)
    assert result["usageCost"] == "Free"
    assert result["connections"][0]["type"] == "CCS"
    assert result["dataProviderName"] == "Provider"
    assert result["dataProviderLicense"] == "CC BY 4.0"
    assert result["dataProviderId"] == 1
