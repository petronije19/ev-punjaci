"""Equal coordinates do not identify a charger: each OCM ID must survive."""
from functions.charger_data import to_item


def test_equal_coordinates_preserve_separate_ids():
    items = [to_item({
        "ID": identifier,
        "AddressInfo": {"Latitude": 44.81, "Longitude": 20.46},
    }) for identifier in (901, 902, 903)]
    assert {item["chargerId"] for item in items} == {"901", "902", "903"}
    assert len({(item["latitude"], item["longitude"]) for item in items}) == 1
