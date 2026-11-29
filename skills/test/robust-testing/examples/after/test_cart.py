import pytest

from cart import Cart


def test_total_includes_tax():
    cart = Cart(tax=0.1)
    cart.add("plugin", 30000)
    cart.add("preset pack", 5000, qty=2)
    assert cart.total() == 44000


def test_empty_cart_costs_nothing():
    assert Cart().total() == 0


@pytest.mark.parametrize("price, qty", [(-1, 1), (1000, 0)])
def test_rejects_invalid_lines(price, qty):
    with pytest.raises(ValueError):
        Cart().add("x", price, qty)
