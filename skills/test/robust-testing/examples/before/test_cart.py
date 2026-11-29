import time
from unittest import mock

from cart import Cart


def test_add_calls_append():
    cart = Cart()
    cart._items = mock.MagicMock()
    cart.add("plugin", 30000)
    cart._items.append.assert_called_once()


def test_total_runs():
    cart = Cart()
    cart.add("plugin", 30000)
    time.sleep(0.5)
    cart.total()


def test_items_are_stored():
    cart = Cart()
    cart.add("plugin", 30000)
    assert cart._items[0][0] == "plugin"
