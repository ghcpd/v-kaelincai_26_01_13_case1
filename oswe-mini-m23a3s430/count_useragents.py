from collections import Counter
import json
p = r'issue_project/src/fake_useragent/data/browsers.json'
lines = open(p, encoding='utf-8').read().splitlines()
print('lines:', len(lines))
objs = [json.loads(l) for l in lines]
print('objects:', len(objs))
unique = set(o['useragent'] for o in objs)
print('unique useragent strings in file:', len(unique))
print('unique browsers:', sorted({o['browser'] for o in objs}))
print('counts per browser:', Counter(o['browser'] for o in objs))
# simulate FakeUserAgent filters
browsers = ["chrome", "firefox", "safari", "edge"]
os = ["win10", "macos", "linux"]
platforms = ["pc", "mobile", "tablet"]
filtered = [
    o
    for o in objs
    if o['browser'] in browsers and o['os'] in os and o['type'] in platforms
]
print('filtered entries:', len(filtered))
unique_after = {o['browser']: {o['useragent'] for o in filtered if o['browser'] == o['browser']} for o in filtered}
# unique_after currently builds wrong; compute properly
from collections import defaultdict
uniq_per_browser = defaultdict(set)
for o in filtered:
    uniq_per_browser[o['browser']].add(o['useragent'])
print('unique useragents after filtering (total):', sum(len(s) for s in uniq_per_browser.values()))
print('unique per browser after filtering:')
for k, v in uniq_per_browser.items():
    print(f'  {k}: {len(v)}')
print('counts per browser after filtering:', Counter(o['browser'] for o in filtered))