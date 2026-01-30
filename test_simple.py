#!/usr/bin/env python
"""Simple test to check if plugins load"""

from core.framework import SimulationFramework
from utils.cleanup import get_cleanup_manager
from pathlib import Path

framework = SimulationFramework()

print("=== Loading plugins ===")
loaded = framework.load_all_plugins()
print(f"Plugins loaded: {loaded}")

cleanup_mgr = get_cleanup_manager()

print("\n=== Before execution ===")
stats = cleanup_mgr.get_stats()
print(f"Tracked files: {stats['files']}")
print(f"Tracked directories: {stats['directories']}")

# Try to execute
print("\n=== Executing teamviewer for 5 seconds ===")
result = framework.execute_plugin('teamviewer', duration=5)
print(f"Result: {result}")

print("\n=== After execution ===")
stats = cleanup_mgr.get_stats()
print(f"Tracked files: {stats['files']}")
print(f"Tracked directories: {stats['directories']}")

if stats['files'] > 0:
    print("\n=== Running cleanup (dry-run) ===")
    cleanup_mgr.clean_all(dry_run=True, ask_confirmation=False)
    
    print("\n=== Running cleanup (actual) ===")
    cleanup_mgr.clean_all(dry_run=False, ask_confirmation=False)
    
    print("\n=== After cleanup ===")
    stats = cleanup_mgr.get_stats()
    print(f"Tracked files: {stats['files']}")
    print(f"Tracked directories: {stats['directories']}")
