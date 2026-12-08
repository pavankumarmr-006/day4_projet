import sys
from pathlib import Path

# Add the main day4 project folder to Python's import path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import unittest


from tools.business_tools import TOOL_INFO, TOOL_SCHEMAS

print("\nBUSINESS OPERATIONS AI AGENT")
print("SIX AVAILABLE TOOLS\n")

for tool in TOOL_INFO:
    print("-------------------------")
    print("Name:", tool["name"])
    print("Description:", tool["description"])
    print("Risk:", tool["risk"])

print("\nJSON schemas are available in business_tools.py")

print("\nRUNNING TOOL TESTS\n")

unittest.main(
    module="tests.test_tools",
    argv=["task1.py"],
    exit=False
)
