from app.money import format_try, present


def test_formats_large_and_negative_amounts():
    assert format_try(1_250_000) == "12.500,00 TL"
    assert format_try(-45_050) == "-450,50 TL"


def test_formats_small_amounts():
    assert format_try(5) == "0,05 TL"


def test_hides_minor_units_from_the_model():
    result = {"ok": True, "installments_minor": [33_333, 33_334]}
    assert present(result) == {"ok": True, "installments": ["333,33 TL", "333,34 TL"]}