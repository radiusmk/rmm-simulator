#!/usr/bin/env python
"""
Comprehensive demo of RMM/RAT Simulation Toolkit with Cleanup
"""

from core.framework import SimulationFramework
from utils.cleanup import get_cleanup_manager
import os

print("="*80)
print("RMM/RAT BLUETEAM SIMULATION TOOLKIT - CLEANUP DEMO")
print("="*80)

# Initialize framework
framework = SimulationFramework()
loaded = framework.load_all_plugins()
print(f"\n[OK] {loaded} plugins loaded\n")

# Get cleanup manager
cleanup_mgr = get_cleanup_manager()

# Reset cleanup
cleanup_mgr.reset()
print("Cleanup tracking reset\n")

# ========== DEMO 1: Run TeamViewer ==========
print("=" * 80)
print("DEMO 1: Running TeamViewer plugin...")
print("=" * 80)

stats_before = cleanup_mgr.get_stats()
print(f"Before: Files={stats_before['files']}, Dirs={stats_before['directories']}")

result = framework.execute_plugin('teamviewer', duration=3)
print(f"[OK] TeamViewer executed: {result}")

stats_after = cleanup_mgr.get_stats()
print(f"After: Files={stats_after['files']}, Dirs={stats_after['directories']}\n")

# Show tracked artifacts
if stats_after['files'] > 0 or stats_after['directories'] > 0:
    print("Tracked artifacts:")
    cleanup_mgr.print_tracked_artifacts()
    
    # ========== DEMO 2: Dry-run cleanup ==========
    print("\n" + "=" * 80)
    print("DEMO 2: Dry-run cleanup (no actual deletion)...")
    print("=" * 80 + "\n")
    
    results = cleanup_mgr.clean_all(dry_run=True, ask_confirmation=False)
    print("\nDry-run results:")
    print(f"  Files: {results['files']['deleted']} deleted, {results['files']['failed']} failed")
    print(f"  Dirs: {results['directories']['deleted']} deleted, {results['directories']['failed']} failed")
    
    stats = cleanup_mgr.get_stats()
    print(f"\nAfter dry-run: Files={stats['files']}, Dirs={stats['directories']}")
    print("(Artifacts still tracked - nothing was actually deleted)")
    
    # ========== DEMO 3: Actual cleanup ==========
    print("\n" + "=" * 80)
    print("DEMO 3: Actual cleanup (deletion)...")
    print("=" * 80 + "\n")
    
    # Verify file exists before cleanup
    teamviewer_log = f"C:\\Users\\{os.getenv('USERNAME')}\\AppData\\Local\\Temp\\TeamViewer\\teamviewer.log"
    print(f"File exists before cleanup: {os.path.exists(teamviewer_log)}")
    
    results = cleanup_mgr.clean_all(dry_run=False, ask_confirmation=False)
    print("\nActual cleanup results:")
    print(f"  Files: {results['files']['deleted']} deleted, {results['files']['failed']} failed")
    print(f"  Dirs: {results['directories']['deleted']} deleted, {results['directories']['failed']} failed")
    
    # Verify cleanup
    print(f"File exists after cleanup: {os.path.exists(teamviewer_log)}")
    
    stats = cleanup_mgr.get_stats()
    print(f"\nAfter cleanup: Files={stats['files']}, Dirs={stats['directories']}")
    print("(All tracked artifacts have been cleaned)")

else:
    print("(No artifacts were tracked)")

print("\n" + "=" * 80)
print("DEMO COMPLETED SUCCESSFULLY")
print("=" * 80)
