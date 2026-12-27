import math
from decimal import Decimal

import pytest

from functions import towns


@pytest.mark.parametrize(
    "text,expected",
    [
        ("  BEOGRAD ", "beograd"),
        ("Београд", "beograd"),
        ("Belgrade", "beograd"),
        ("  Novi   Sad ", "novi sad"),
        ("Нови Сад", "novi sad"),
        ("Niš", "nis"),
        ("Nis", "nis"),
        ("НИШ", "nis"),
        ("Čačak", "cacak"),
        ("Чачак", "cacak"),
        ("C\u030cac\u030cak", "cacak"),
        ("Inđija", "indjija"),
        ("Indjija", "indjija"),
        ("Indija", "indjija"),
        ("Инђија", "indjija"),
        ("Novi Sad Municipality", "novi sad"),
        ("Градска општина Гроцка", "beograd"),
        ("Sremčica", "beograd"),
        ("Futog", "novi sad"),
        ("Petrovaradin", "novi sad"),
        ("Nova Pazova", "stara pazova"),
        ("Врањска Бања", "vranje"),
        ("Sevojno", "uzice"),
        ("Kostolac", "pozarevac"),
        ("Шашинци", "sremska mitrovica"),
        ("Some Small Village", "some small village"),
        ("Stari grad", "beograd"),
        (None, ""),
        ("", ""),
        ("   ", ""),
        (123, ""),
        (False, ""),
        ("N/A", ""),
        ("Unknown", ""),
        ("-", ""),
        ("?", ""),
        ("x" * 101, ""),
    ],
)
def test_normalize_town_handles_realistic_input(text, expected):
    assert towns.normalize_town(text) == expected


@pytest.mark.parametrize(
    "name",
    [
        "Barajevo",
        "Voždovac",
        "Vračar",
        "Grocka",
        "Zvezdara",
        "Zemun",
        "Lazarevac",
        "Mladenovac",
        "Novi Beograd",
        "Obrenovac",
        "Rakovica",
        "Savski venac",
        "Sopot",
        "Stari grad",
        "Surčin",
        "Čukarica",
        "Барајево",
        "Вождовац",
        "Врачар",
        "Гроцка",
        "Звездара",
        "Земун",
        "Лазаревац",
        "Младеновац",
        "Нови Београд",
        "Обреновац",
        "Раковица",
        "Савски венац",
        "Сопот",
        "Стари град",
        "Сурчин",
        "Чукарица",
        "Palilula (Beograd)",
    ],
)
def test_belgrade_municipalities_share_one_key(name):
    assert towns.normalize_town(name) == "beograd"


@pytest.mark.parametrize(
    "name",
    [
        "Градска општина Црвени Крст",
        "Medijana",
        "Pantelej",
        "Niška Banja",
        "Палилула (Ниш)",
    ],
)
def test_nis_municipalities_share_one_key(name):
    assert towns.normalize_town(name) == "nis"


@pytest.mark.parametrize(
    "name,latitude,longitude",
    [
        ("paracin", 43.86083, 21.40778),
        ("sid", 45.12889, 19.22639),
        ("vrnjacka banja", 43.62725, 20.89634),
    ],
)
def test_small_municipal_seats_are_not_replaced_by_larger_neighbours(
    name, latitude, longitude
):
    assert towns.nearest_town(latitude, longitude)["town"] == name


def centre(geoid, key, lat=0, lon=0):
    return {
        "geonameId": geoid,
        "key": key,
        "name": key.title(),
        "latitude": lat,
        "longitude": lon,
    }


def test_distance_cutoff_uses_full_precision_and_includes_boundary():
    centres = [centre(1, "origin")]
    latitude = math.degrees(15 / 6371.0088)
    assert towns.nearest_town(latitude, 0, centres=centres)["town"] == "origin"
    assert (
        towns.nearest_town(
            math.degrees(15.0001 / 6371.0088), 0, centres=centres
        )
        is None
    )


def test_equal_distance_tie_does_not_depend_on_reference_order():
    a, b = centre(9, "alpha"), centre(3, "beta")
    assert towns.nearest_town(0, 0, centres=[a, b])["town"] == "beta"
    assert towns.nearest_town(0, 0, centres=[b, a])["town"] == "beta"


def test_distance_handles_longitude_wrap_and_decimal_input():
    result = towns.nearest_town(
        Decimal("0"),
        Decimal("-179.99"),
        centres=[centre(1, "island", 0, 179.99)],
    )
    assert result["town"] == "island"
    assert result["townDistanceKm"] == pytest.approx(2.224, abs=0.01)


@pytest.mark.parametrize(
    "lat,lon",
    [
        (None, 20),
        (True, 20),
        ("44.8", 20),
        (float("nan"), 20),
        (44, float("inf")),
        (91, 0),
        (0, -181),
    ],
)
def test_bad_coordinates_cannot_choose_a_town(lat, lon):
    assert towns.nearest_town(lat, lon) is None


def test_empty_reference_produces_no_guess():
    assert towns.nearest_town(44, 20, centres=[]) is None


def test_usable_text_has_priority_even_if_another_centre_is_closer():
    result = towns.resolve_town("  Novi Sad ", 45.04816, 20.08165)
    assert result == {
        "town": "novi sad",
        "townLabel": "Novi Sad",
        "townSource": "text",
        "townDistanceKm": None,
    }


def test_unknown_small_village_text_is_not_discarded():
    result = towns.resolve_town("My Village", 44.80401, 20.46513)
    assert result["town"] == "my village"
    assert result["townSource"] == "text"


def test_missing_text_uses_coordinates_and_exposes_its_origin():
    result = towns.resolve_town(None, 43.86083, 21.40778)
    assert result["town"] == "paracin"
    assert result["townSource"] == "coordinates"
    assert result["townLabel"] == "Paraćin"
    assert 0 <= result["townDistanceKm"] < 1


def test_remote_unknown_is_not_guessed_or_set_by_postcode():
    assert towns.resolve_town(None, 0, 0) == {
        "town": None,
        "townLabel": None,
        "townSource": "unknown",
        "townDistanceKm": None,
    }
    assert towns.town_from_address({"Postcode": "11000"}) == ""
    assert towns.town_from_address({"Postcode": "11300"}) == ""


@pytest.mark.parametrize(
    "latitude,longitude,key",
    [(44.80401, 20.46513, "beograd"), (43.32472, 21.90333, "nis")],
)
def test_bare_palilula_uses_coordinates(latitude, longitude, key):
    result = towns.resolve_town(
        "Palilula Urban Municipality", latitude, longitude
    )
    assert result["town"] == key
    assert result["townSource"] == "coordinates"


def test_palilula_without_nearby_coordinates_stays_unresolved():
    assert towns.normalize_town("Palilula") == "palilula"
    assert towns.resolve_town("Palilula")["town"] is None
    assert towns.resolve_town("Palilula", 44.01667, 20.91667)["town"] is None


def test_reference_has_no_separate_suburb_cities():
    keys = {c["key"] for c in towns.reference_centres()}
    assert {
        "paracin",
        "sid",
        "vrnjacka banja",
        "beograd",
        "nis",
        "novi sad",
    } <= keys
    assert (
        not {
            "futog",
            "sremcica",
            "novi beograd",
            "niska banja",
            "petrovaradin",
        }
        & keys
    )
