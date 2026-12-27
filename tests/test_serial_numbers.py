from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SERIES = ROOT / "static/series"


def decode(**values):
    script = """
const fs = require('node:fs');
const decoder = require(process.argv[1]);
const reference = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const result = decoder.analyse(JSON.parse(fs.readFileSync(0, 'utf8')), reference);
process.stdout.write(JSON.stringify(result));
"""
    run = subprocess.run(
        ["node", "-e", script, str(SERIES / "decoder.js"), str(SERIES / "reference.json")],
        input=json.dumps(values), text=True, capture_output=True, check=True, timeout=10,
    )
    return json.loads(run.stdout)


def fields(result):
    return [field for group in result["groups"] for field in group["fields"]]


def field(result, label):
    return next(row for row in fields(result) if row["label"] == label)


@pytest.mark.parametrize("chassis,expected", [
    ("93-1535504", "GT 1100"), ("94 1854379", "GT 1900"),
    ("77-2560567", "type 77"), ("79 2560567", "type européen 79"),
    ("0Y07NC3146079", "américaine 1973"),
])
def test_complete_classic_chassis_identifies_the_family_without_certifying_authenticity(chassis, expected):
    result = decode(chassis=chassis)
    assert not result["errors"]
    assert expected in field(result, "Famille indiquée par le préfixe")["value"]
    assert field(result, "Couleurs réellement montées en usine")["status"] == "unavailable"
    assert field(result, "Date exacte, moteur d’origine et options")["status"] == "unavailable"
    assert field(result, "Phase 1 / phase 2")["status"] == "unavailable"


@pytest.mark.parametrize("chassis", ["1854379", "W0L000043T1234567", "9418543799", "GT941854379", "42-1854379"])
def test_incomplete_modern_or_other_chassis_does_not_invent_a_vehicle(chassis):
    result = decode(chassis=chassis)
    assert not result["identified"]
    assert result["warnings"]
    assert not any(row["label"] == "Famille indiquée par le préfixe" for row in fields(result))


@pytest.mark.parametrize("chassis,year", [
    ("94-1535504", "1969"), ("94-1888187", "1969"),
    ("94-1888188", "1969 ou 1970"), ("94-1888817", "1969 ou 1970"), ("94-1888818", "1970"),
    ("77-2265862", "1971"), ("77-2560566", "1971"),
    ("77-2560567", "1972"), ("77-2944585", "1972"), ("77-2944586", "1973"),
])
def test_year_transition_boundaries_are_estimates_and_disagreement_is_preserved(chassis, year):
    row = field(decode(chassis=chassis), "Repère de millésime")
    assert row["status"] == "estimated"
    assert row["value"].startswith(year)
    if year == "1969 ou 1970":
        assert "1 888 188 / 1 888 818" in row["value"]


@pytest.mark.parametrize("chassis", ["93-1888818", "79-2560567"])
def test_us_year_thresholds_are_not_applied_to_other_types(chassis):
    assert field(decode(chassis=chassis), "Millésime individuel")["status"] == "unavailable"


def test_plate_alone_decodes_labels_vin_and_both_colour_codes():
    result = decode(plate="ADAM OPEL A.G.\nTYP GT-A-L\nFahrgestell-Nr. 94 1854379\nFARBE / COLOUR ENAMEL 235 751")
    assert "GT 1900" in field(result, "Famille indiquée par le préfixe")["value"]
    assert "Bleu Monza" in field(result, "Peinture indiquée par la plaque")["value"]
    assert "Noir" in field(result, "Sellerie indiquée par la plaque")["value"]
    assert field(result, "Peinture indiquée par la plaque")["status"] == "specialist"


@pytest.mark.parametrize("plate", ["451", "235 751", "NUMERO 94266", "POIDS 960 KG\nAV 440 KG\nAR 560 KG"])
def test_unlabelled_or_weight_numbers_do_not_become_paint_or_trim(plate):
    result = decode(plate=plate)
    assert field(result, "Peinture indiquée par la plaque")["status"] == "unavailable"
    assert field(result, "Sellerie indiquée par la plaque")["status"] == "unavailable"


def test_same_number_451_has_different_meanings_for_paint_and_trim():
    result = decode(plate="FARBE 451\nPOLSTER 451")
    assert "Blanc brillant" in field(result, "Peinture indiquée par la plaque")["value"]
    assert "Noir" in field(result, "Sellerie indiquée par la plaque")["value"]


def test_colours_are_not_inferred_from_an_engine_or_chassis_number():
    result = decode(chassis="94-1854379", engine="19S-0348029")
    for label in ["Peinture indiquée par la plaque", "Sellerie indiquée par la plaque"]:
        assert field(result, label)["status"] == "unavailable"


def test_two_codes_with_explicit_labels_on_one_line():
    result = decode(plate="COLOR: 235 TRIM: 751")
    assert field(result, "Peinture indiquée par la plaque")["value"].startswith("235")
    assert field(result, "Sellerie indiquée par la plaque")["value"].startswith("751")


def test_conflicting_chassis_numbers_do_not_pick_the_first_model():
    result = decode(chassis="94-1854379", plate="Fahrgestell Nr 93-1535504")
    assert field(result, "Numéros incompatibles")["status"] == "conflict"
    assert not any(row["label"] in {"Famille indiquée par le préfixe", "Repère de millésime"} for row in fields(result))


def test_equivalent_us_chassis_representations_and_zero_o_normalisation():
    result = decode(chassis="77-3146079", plate="VIN OYO7NC-3146079")
    assert not any(row["status"] == "conflict" for row in fields(result))
    assert any("zéros" in warning for warning in result["warnings"])
    assert field(result, "Famille indiquée par le préfixe")


@pytest.mark.parametrize("engine,type_name,capacity", [
    ("*11SR-0348029*", "11SR", "1 078"), ("19S 0348029", "19S", "1 897"),
    ("1.9US-0348029", "19US", "1 897"),
])
def test_engine_types_are_read_independently_of_chassis(engine, type_name, capacity):
    result = decode(engine=engine)
    assert field(result, "Type moteur")["value"].startswith(type_name)
    assert capacity in field(result, "Cylindrée")["value"]
    assert field(result, "Provenance du bloc")["status"] == "unavailable"


@pytest.mark.parametrize("engine", ["0348029", "19SH1234567", "19E1234567", "C20XE1234567", "11S1234567"])
def test_numeric_or_other_engine_types_do_not_match_a_short_prefix(engine):
    result = decode(engine=engine)
    assert not any(row["label"] == "Cylindrée" for row in fields(result))
    assert result["warnings"]


def test_engine_and_chassis_mismatch_is_visible_but_no_fraud_or_matching_claim_is_made():
    result = decode(chassis="93-1535504", engine="19S-0348029")
    assert field(result, "Rapprochement châssis / moteur")["status"] == "conflict"
    assert "remplacé" in field(result, "Rapprochement châssis / moteur")["value"]


def test_plate_engine_and_type_only_field_can_complete_each_other():
    result = decode(engine="19S", plate="MOTOR: 19S-0348029")
    assert field(result, "Numéro de série du moteur")["value"] == "0348029"
    assert not any(row["status"] == "conflict" for row in fields(result))


def test_contradictory_engine_and_colour_inputs_remain_conflicts():
    result = decode(engine="19S1234567", paint="451", trim="741", plate="MOTOR: 11SR1234567\nFARBE 235 751")
    for label in ["Numéros moteur incompatibles", "Peinture indiquée par la plaque", "Sellerie indiquée par la plaque"]:
        assert field(result, label)["status"] == "conflict"
    assert not any(row["label"] == "Cylindrée" for row in fields(result))


def test_type_79_is_not_a_gtj_certificate_and_gtal_plate_does_not_exclude_gtj():
    result = decode(chassis="79-2560567", plate="TYP GT-A-L")
    assert field(result, "Variante GT/J")["status"] == "unavailable"
    result = decode(chassis="79-2560567", plate="TYP GT-A-L\nTRIM 451")
    assert field(result, "Variante GT/J")["status"] == "estimated"
    assert not any(row["status"] == "conflict" for row in fields(result))


def test_two_letter_paint_code_does_not_silently_choose_one_market():
    row = field(decode(paint="CC"), "Peinture indiquée par la plaque")
    assert row["status"] == "estimated"
    assert all(code in row["value"] for code in ["451", "416", "446"])


@pytest.mark.parametrize("plate", ["FARBE / COLOUR ENAMEL CC 751", "PAINT CC\nTRIM 751", "COLOR: CC TRIM: 751"])
def test_legacy_plate_paint_code_and_numeric_trim_remain_separate(plate):
    result = decode(plate=plate)
    assert field(result, "Peinture indiquée par la plaque")["status"] == "estimated"
    assert "Noir" in field(result, "Sellerie indiquée par la plaque")["value"]


def test_gtj_inscription_and_1100_chassis_are_not_combined_as_a_verified_variant():
    result = decode(chassis="93-1535504", plate="TYP GT/J")
    assert field(result, "Variante déclarée sur la plaque")["status"] == "conflict"


def test_unknown_codes_and_script_markup_remain_unidentified_text():
    result = decode(paint="999", trim="<script>alert(1)</script>")
    assert not result["identified"]
    assert all(row["status"] == "unavailable" for row in fields(result))


@pytest.mark.parametrize("values", [{}, {"chassis": "x" * 81}, {"plate": "x" * 1601}])
def test_empty_or_overlong_input_is_rejected_without_partial_analysis(values):
    result = decode(**values)
    assert result["errors"]
    assert not result["groups"]


def test_reference_is_self_contained_sourced_and_version_aligned():
    reference = json.loads((SERIES / "reference.json").read_text())
    assert reference["bundle_version"] == (ROOT / "VERSION").read_text().strip()
    for section in ["models", "engines", "paint", "trim"]:
        for entry in reference[section].values():
            assert entry["sources"]
            assert all(source in reference["sources"] for source in entry["sources"])
    assert len(reference["paint"]) == 20
    assert len(reference["trim"]) == 13
