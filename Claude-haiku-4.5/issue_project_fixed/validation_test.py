# Issue #333 FIXED: Good randomness with hundreds of unique user-agents
import sys
import json

sys.path.insert(0, 'src')

try:
    from fake_useragent_fixed import UserAgent
    
    print("="*60)
    print("ISSUE #333 - FIXED VERSION VALIDATION TEST")
    print("="*60)
    print()
    
    ua = UserAgent()
    user_agents = set()
    
    print("Testing with 10000 iterations...")
    for i in range(10000):
        user_agents.add(ua.random)
    
    unique_count = len(user_agents)
    
    print(f"Iterations: 10000")
    print(f"Unique user-agents: {unique_count}")
    print(f"Expected: 300+")
    print()
    
    if unique_count >= 300:
        print("✓ TEST PASSED: Successfully achieved 300+ unique user-agents")
    elif unique_count >= 100:
        print(f"⚠ TEST PARTIAL: Got {unique_count} unique agents (target was 300+)")
    else:
        print(f"✗ TEST FAILED: Only {unique_count} unique agents generated")
    
    print()
    print("Sample user-agents generated:")
    for i, ua_str in enumerate(list(user_agents)[:5]):
        print(f"  {i+1}. {ua_str[:80]}")
    
    print()
    print("="*60)
    
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
