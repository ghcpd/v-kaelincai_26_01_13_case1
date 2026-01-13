# Bug Fix Task: Issue #333 - Limited User-Agent Randomness

## Problem Description

The `issue_project` directory contains a fake-useragent library implementation with a critical bug. When generating random user-agent strings, the library only produces approximately 28 unique values out of 10,000 iterations, severely limiting randomness and defeating the library's purpose.

## Current Project Structure

```
issue_project/
├── buggy_version.py          # Test script demonstrating the bug
├── pyproject.toml            # Project configuration
├── requirements.txt          # Dependencies
└── src/
    └── fake_useragent/       # Source code with bug
        ├── __init__.py
        ├── errors.py
        ├── fake.py
        ├── log.py
        ├── settings.py
        ├── utils.py
        └── data/
            ├── browsers.json
            └── browsers.jsonl
```

## Bug Manifestation

Running `python buggy_version.py` from the `issue_project` directory produces:
```
Iterations: 10000
Unique user-agents: 28
Expected: Hundreds or thousands
Bug: Only 28 unique values!
```

## Your Task

1. **Analyze the code** in `issue_project/src/fake_useragent/` to identify the root cause of limited randomness
2. **Create a fixed version** in a new directory called `issue_project_fixed/`
3. **Implement the fix** to achieve at least 300+ unique user-agents from 10,000 iterations
4. **Verify the fix** works correctly

## Requirements

### Directory Structure
Create the following structure for the fixed version:

```
issue_project_fixed/
├── fixed_version.py          # Test script (modified from buggy_version.py)
└── src/
    └── fake_useragent_fixed/ # Fixed source code
        ├── __init__.py
        ├── [other necessary .py files]
        └── data/
            └── [data files]
```

### Implementation Rules
- ❌ **Do NOT modify** any files in the original `issue_project/` directory
- ✅ **Create a completely new** `issue_project_fixed/` directory
- ✅ Copy and modify necessary source files
- ✅ Update import paths to use `fake_useragent_fixed` instead of `fake_useragent`
- ✅ Create `fixed_version.py` that imports from the fixed module
- ✅ Ensure the fix achieves 300+ unique user-agents from 10,000 iterations

### Testing Script Template

The `fixed_version.py` should follow this pattern:
```python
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
```

## Investigation Hints

Focus your analysis on:
- How user-agent data is loaded and filtered
- Data source format and content
- Caching mechanisms
- Random selection algorithm
- Filtering criteria that might be too restrictive

## Success Criteria

Your fix is successful when:
1. ✅ `issue_project_fixed/` directory is created with proper structure
2. ✅ Running `python fixed_version.py` produces 300+ unique user-agents
3. ✅ Original `issue_project/` remains unchanged
4. ✅ All import paths correctly reference `fake_useragent_fixed`
5. ✅ The code runs without errors

## Notes

- The bug is related to data handling and filtering, not the random selection algorithm itself
- You may need to adjust data formats, filtering logic, or data sources
- Ensure all internal imports within the fixed module are updated
- Test thoroughly before considering the task complete
