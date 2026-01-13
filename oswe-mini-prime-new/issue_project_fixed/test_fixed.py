import sys
sys.path.insert(0,'src')
from fake_useragent_fixed.utils import load

data = load()
print('Total data rows (fixed):', len(data))
print('Unique UAs (fixed):', len(set(d['useragent'] for d in data)))
print('Unique browsers (fixed):', len(set(d['browser'] for d in data)))
print('Unique OS (fixed):', len(set(d['os'] for d in data)))
# Filter using default FakeUserAgent
from fake_useragent_fixed.fake import FakeUserAgent
ua = FakeUserAgent()
filtered = ua._filter_useragents()
print('Filtered rows (default):', len(filtered))
print('Unique UAs filtered:', len(set(d['useragent'] for d in filtered)))
