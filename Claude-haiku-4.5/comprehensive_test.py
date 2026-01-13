# COMPREHENSIVE TEST SUITE - Bug #333 Validation
import sys
import os

print("=" * 80)
print("BUG FIX VALIDATION - Issue #333: Limited User-Agent Randomness")
print("=" * 80)
print()

# TEST 1: Verify buggy version exhibits the bug
print("TEST 1: BUGGY VERSION - Demonstrating the original bug")
print("-" * 80)

sys.path.insert(0, os.path.join(os.getcwd(), '..', 'issue_project', 'src'))
try:
    from fake_useragent import UserAgent as BuggyUserAgent
    
    ua_buggy = BuggyUserAgent()
    buggy_agents = set()
    
    for i in range(10000):
        buggy_agents.add(ua_buggy.random)
    
    buggy_count = len(buggy_agents)
    print(f"Iterations: 10000")
    print(f"Unique user-agents generated: {buggy_count}")
    print(f"Status: {'BUG PRESENT - LIMITED RANDOMNESS' if buggy_count < 100 else 'OK'}")
    print()
except Exception as e:
    print(f"ERROR in buggy version: {e}")
    buggy_count = 0
    print()

# Remove buggy import
if 'fake_useragent' in sys.modules:
    del sys.modules['fake_useragent']
sys.path.pop(0)

# TEST 2: Verify fixed version resolves the bug
print("TEST 2: FIXED VERSION - Demonstrating the fix")
print("-" * 80)

sys.path.insert(0, os.path.join(os.getcwd(), 'src'))
try:
    from fake_useragent_fixed import UserAgent as FixedUserAgent
    
    ua_fixed = FixedUserAgent()
    fixed_agents = set()
    
    for i in range(10000):
        fixed_agents.add(ua_fixed.random)
    
    fixed_count = len(fixed_agents)
    print(f"Iterations: 10000")
    print(f"Unique user-agents generated: {fixed_count}")
    print(f"Status: {'FIX SUCCESSFUL - GOOD RANDOMNESS' if fixed_count >= 300 else 'Needs improvement' if fixed_count >= 100 else 'FAILED'}")
    print()
except Exception as e:
    print(f"ERROR in fixed version: {e}")
    import traceback
    traceback.print_exc()
    fixed_count = 0
    print()

# TEST 3: Summary and Comparison
print("TEST 3: COMPARISON SUMMARY")
print("-" * 80)
print(f"Buggy version unique agents:  {buggy_count:4d}")
print(f"Fixed version unique agents:  {fixed_count:4d}")

if fixed_count >= 300:
    improvement = fixed_count / max(buggy_count, 1)
    print(f"Improvement factor:           {improvement:.1f}x")
    print()
    print("✓ ALL TESTS PASSED - Issue #333 has been successfully fixed!")
elif fixed_count >= 100:
    print()
    print("⚠ PARTIAL SUCCESS - Fixed version shows improvement but not at 300+ target")
else:
    print()
    print("✗ TEST FAILED - Fixed version did not improve randomness")

print()
print("=" * 80)
print("VALIDATION COMPLETE")
print("=" * 80)
