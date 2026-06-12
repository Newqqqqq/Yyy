import pytest
from termux_info import get_system_info, get_battery_info, get_storage_info, get_network_info

def test_get_system_info():
    info = get_system_info()
    assert isinstance(info, dict)
    assert "OS" in info
    assert "Architecture" in info
    assert "Hostname" in info

def test_get_battery_info():
    info = get_battery_info()
    # It can be a dict or a string message if no battery is found
    assert isinstance(info, (dict, str))
    if isinstance(info, dict):
        assert "Percent" in info

def test_get_storage_info():
    info = get_storage_info()
    assert isinstance(info, dict)
    assert "Total (GB)" in info
    assert "Used (GB)" in info
    assert "Free (GB)" in info
    assert "Percentage" in info

def test_get_network_info():
    info = get_network_info()
    assert isinstance(info, dict)
    assert "Local IP" in info
    assert "Public IP" in info
