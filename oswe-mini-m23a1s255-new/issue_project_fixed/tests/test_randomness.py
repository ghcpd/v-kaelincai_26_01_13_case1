import sys
import pytest

sys.path.insert(0, 'src')
from fake_useragent_fixed import UserAgent


def test_smoke_diversity():
    """Quick smoke: 1k iterations should produce >=100 unique UAs."""
    ua = UserAgent()
    s = {ua.random for _ in range(1000)}
    assert len(s) >= 100, f"too few uniques: {len(s)}"


@pytest.mark.slow
def test_full_diversity():
    """Slow (10k): ensure we reach 300+ uniques as required by the issue."""
    ua = UserAgent()
    s = {ua.random for _ in range(10000)}
    assert len(s) >= 300, f"bug not fixed - uniques={len(s)}"