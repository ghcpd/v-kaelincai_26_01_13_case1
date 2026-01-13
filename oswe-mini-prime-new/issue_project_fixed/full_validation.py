import sys
import traceback
import time

sys.path.insert(0, 'src')

results = {
    'python_version': None,
    'original': {'iterations': 10000, 'unique': None, 'error': None},
    'fixed': {'iterations': 10000, 'unique': None, 'error': None},
    'api_checks': {'fixed': [], 'original': []},
}

import platform
results['python_version'] = platform.python_version()

# Helper to run a UA iterations
def run_iterations(ua_obj, iterations=10000):
    uas = set()
    for i in range(iterations):
        uas.add(ua_obj.random)
    return len(uas)

# Test original package
try:
    from fake_useragent import UserAgent as OrigUA
    ua_orig = OrigUA()
    unique_orig = run_iterations(ua_orig, results['original']['iterations'])
    results['original']['unique'] = unique_orig
    # API checks
    try:
        for p in ('chrome', 'firefox', 'safari', 'edge', 'random'):
            val = getattr(ua_orig, p)
            results['api_checks']['original'].append((p, True, type(val).__name__))
    except Exception as e:
        results['api_checks']['original'].append(('api_error', False, repr(e)))
except Exception as ex:
    results['original']['error'] = traceback.format_exc()

# Test fixed package
try:
    from fake_useragent_fixed import UserAgent as FixedUA
    ua_fixed = FixedUA()
    unique_fixed = run_iterations(ua_fixed, results['fixed']['iterations'])
    results['fixed']['unique'] = unique_fixed
    # API checks
    try:
        for p in ('chrome', 'firefox', 'safari', 'edge', 'random'):
            val = getattr(ua_fixed, p)
            results['api_checks']['fixed'].append((p, True, type(val).__name__))
    except Exception as e:
        results['api_checks']['fixed'].append(('api_error', False, repr(e)))
except Exception as ex:
    results['fixed']['error'] = traceback.format_exc()

# Extra sanity: call getBrowser methods
try:
    g = ua_fixed.getBrowser('random')
    results['fixed']['getBrowser_random_type'] = type(g).__name__
except Exception as e:
    results['fixed']['getBrowser_random_error'] = traceback.format_exc()

# timings
results['timed_at'] = time.strftime('%Y-%m-%d %H:%M:%S')

# Print a concise report
print('=== FULL VALIDATION REPORT ===')
print('Python version:', results['python_version'])
print('\n-- ORIGINAL PACKAGE --')
if results['original']['error']:
    print('Original package ERROR:')
    print(results['original']['error'])
else:
    print(f"Iterations: {results['original']['iterations']}")
    print(f"Unique UAs: {results['original']['unique']}")
    print('API checks:', results['api_checks']['original'])

print('\n-- FIXED PACKAGE --')
if results['fixed']['error']:
    print('Fixed package ERROR:')
    print(results['fixed']['error'])
else:
    print(f"Iterations: {results['fixed']['iterations']}")
    print(f"Unique UAs: {results['fixed']['unique']}")
    print('API checks:', results['api_checks']['fixed'])
    print('getBrowser(random) type/info:', results.get('fixed', {}).get('getBrowser_random_type', results.get('fixed', {}).get('getBrowser_random_error')))

# Pass criteria
fixed_ok = (results['fixed']['unique'] is not None and results['fixed']['unique'] >= 300)
orig_unchanged = (results['original']['unique'] is not None and results['original']['unique'] < 100)

print('\n-- SUMMARY --')
print('Fixed pass criteria (>=300 unique):', fixed_ok)
print('Original behavior unchanged (small unique pool):', orig_unchanged)

if results['original']['error'] or results['fixed']['error']:
    print('\nErrors occurred during validation. See above tracebacks.')

# Exit code style print
if fixed_ok and not results['fixed']['error']:
    print('\nALL VALIDATION CHECKS PASSED ✅')
else:
    print('\nVALIDATION FAILED ⚠️')

# Dump results to file for logs
import json
with open('validation_results.json','w') as f:
    json.dump(results, f, indent=2)

print('\nResults saved to validation_results.json')
