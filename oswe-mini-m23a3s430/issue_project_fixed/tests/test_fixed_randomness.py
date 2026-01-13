import sys
sys.path.insert(0, 'src')
from fake_useragent_fixed import UserAgent


def test_randomness_minimum_unique():
    """Ensure the fixed package returns at least 300 unique user-agent strings
    from 10k random requests. This validates the data normalization + expansion
    performed in the fixed implementation."""
    ua = UserAgent()
    seen = set()
    for _ in range(10000):
        seen.add(ua.random)
    # We expect hundreds of unique values in the fixed package
    assert len(seen) >= 300, f"Only {len(seen)} unique user-agents found; expected >= 300"