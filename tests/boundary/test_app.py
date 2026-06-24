import pytest

from src.cart import subtotal


@pytest.mark.boundary
def test_e_1_subtotal_none_raises_type_error():
    """E-1: items is None → TypeError"""
    with pytest.raises(TypeError):
        subtotal(None)


@pytest.mark.boundary
def test_e_2_negative_price_raises_value_error_with_index():
    """E-2: price 음수 → ValueError, 메시지에 인덱스 포함"""
    items = [{"price": -1000, "qty": 1}]
    with pytest.raises(ValueError, match=r"0"):
        subtotal(items)


@pytest.mark.boundary
def test_e_2_negative_qty_raises_value_error_with_index():
    """E-2: qty 음수 → ValueError, 메시지에 인덱스 포함"""
    items = [{"price": 1000, "qty": -1}]
    with pytest.raises(ValueError, match=r"0"):
        subtotal(items)
