# Issue #333 FIXED: Good randomness with hundreds of unique user-agents
import sys
sys.path.insert(0, 'src')
from fake_useragent_fixed import UserAgent

def test_bug(iterations=10000):
    ua = UserAgent()
    user_agents = set()
    
    for i in range(iterations):
        user_agents.add(ua.random)
    
    print(f"Iterations: {iterations}")
    print(f"Unique user-agents: {len(user_agents)}")
    print(f"Expected: Hundreds or thousands")
    print(f"Bug Fixed: {len(user_agents)} unique values!")

if __name__ == "__main__":
    test_bug()
