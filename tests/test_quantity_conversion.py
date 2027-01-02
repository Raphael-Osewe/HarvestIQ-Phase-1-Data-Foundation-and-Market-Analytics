import pytest

from validation.quantity_conversion import convert_to_quintal


def test_bags_to_quintal():
    assert convert_to_quintal(10, "Bags") == 7.0


def test_kg_to_quintal():
    assert convert_to_quintal(500, "Kg") == 5.0


def test_qtl_remains_unchanged():
    assert convert_to_quintal(5, "Qtl") == 5.0


def test_unsupported_unit():
    with pytest.raises(ValueError):
        convert_to_quintal(10, "Ton")
