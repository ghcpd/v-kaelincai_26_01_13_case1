import sys

sys.path.insert(0, 'src')
from fake_useragent_fixed import UserAgent
from fake_useragent_fixed import utils


def test_loader_counts_and_schema():
    data = utils.load()
    assert isinstance(data, list)
    assert len(data) >= 200, "expected at least 200 records in the bundled dataset"

    sample = data[:20]
    for rec in sample:
        assert 'useragent' in rec and rec['useragent'], rec
        assert isinstance(rec.get('percent', 0.0), float)
        assert rec.get('browser') and isinstance(rec['browser'], str)
        assert rec.get('os') and isinstance(rec['os'], str)
        assert isinstance(rec.get('version', 0.0), float)
