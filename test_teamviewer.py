#!/usr/bin/env python
"""Test TeamViewer plugin execution and artifact tracking"""

import sys
from pathlib import Path
from core.framework import SimulationFramework
from utils.cleanup import get_cleanup_manager

# Setup framework
config = {
    'plugins_dir': Path(__file__).parent / 'plugins',
    'log_level': 'DEBUG'
}

framework = SimulationFramework()
framework.discover_plugins()

# Get cleanup manager
cleanup_mgr = get_cleanup_manager()
cleanup_mgr.verbose = True

print("=== Before execution ===")
stats = cleanup_mgr.get_stats()
print(f"Tracked files: {stats['files']}")
print(f"Tracked dirs: {stats['directories']}")

# Execute TeamViewer plugin
print("\n=== Executing TeamViewer ===")
framework.execute_plugin('teamviewer', duration=5)

# Check artifacts
print("\n=== After execution ===")
stats = cleanup_mgr.get_stats()
print(f"Tracked files: {stats['files']}")
print(f"Tracked dirs: {stats['directories']}")

# Show artifacts
print("\n=== Tracked artifacts ===")
cleanup_mgr.print_tracked_artifacts()
