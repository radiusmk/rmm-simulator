#!/usr/bin/env python
"""Test cleanup functionality"""

from utils.cleanup import get_cleanup_manager
import tempfile
import os

# Create a temp file
temp_file = os.path.join(tempfile.gettempdir(), 'test_cleanup.txt')
with open(temp_file, 'w') as f:
    f.write('test')

# Track for cleanup
cleanup_mgr = get_cleanup_manager()
cleanup_mgr.track_file_created(temp_file)

# Show stats
stats = cleanup_mgr.get_stats()
print(f'Files tracked: {stats["files"]}')
print(f'File path: {temp_file}')
print(f'File exists: {os.path.exists(temp_file)}')

# Run cleanup with dry-run
print('\n--- Dry-run cleanup ---')
results = cleanup_mgr.clean_all(dry_run=True, ask_confirmation=False)
print(f'Cleanup results: {results}')

# Check file still exists
print(f'File still exists after dry-run: {os.path.exists(temp_file)}')

# Run actual cleanup
print('\n--- Actual cleanup ---')
results = cleanup_mgr.clean_all(dry_run=False, ask_confirmation=False)
print(f'Cleanup results: {results}')
print(f'File exists after cleanup: {os.path.exists(temp_file)}')
