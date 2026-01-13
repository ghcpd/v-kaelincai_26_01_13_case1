import sys
sys.path.insert(0, 'src')
from fake_useragent_fixed import UserAgent
ua = UserAgent()
print('loaded entries:', len(ua.data_browsers))
from collections import Counter
print('counts by browser:', Counter(d['browser'] for d in ua.data_browsers))
print('counts by os:', Counter(d['os'] for d in ua.data_browsers))
print('counts by type:', Counter(d['type'] for d in ua.data_browsers))
# filtered by default filters
filtered = ua._filter_useragents()
print('filtered entries:', len(filtered))
print('unique useragent strings after filtering:', len({d['useragent'] for d in filtered}))
print('unique per browser:')
from collections import defaultdict
uniq = defaultdict(set)
for d in filtered:
    uniq[d['browser']].add(d['useragent'])
for k,v in uniq.items():
    print(k, len(v))
