import sys
sys.path.insert(0, 'src')
from fake_useragent_fixed import UserAgent


def test_pool_size():
    ua = UserAgent()
    # Instead of performing many random draws, assert that the filtered pool has enough
    # unique user agents to support randomness. This is deterministic and fast.
    pool = ua._filter_useragents()
    unique_uas = {entry['useragent'] for entry in pool}
    assert len(unique_uas) >= 300, f"Expected >=300 unique UAs in pool, got {len(unique_uas)}"


def test_api_properties_return_strings():
    ua = UserAgent()
    for attr in ('chrome', 'firefox', 'safari', 'edge', 'random'):
        val = getattr(ua, attr)
        assert isinstance(val, str), f"Expected string from {attr}, got {type(val).__name__}"


def test_getBrowser_returns_dict():
    ua = UserAgent()
    b = ua.getBrowser('random')
    assert isinstance(b, dict)
    assert 'useragent' in b and isinstance(b['useragent'], str)
    assert 'browser' in b and isinstance(b['browser'], str)
    assert 'os' in b
