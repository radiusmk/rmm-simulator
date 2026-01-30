#!/usr/bin/env python
"""Test cleanup functionality - without dry-run first"""

from utils.cleanup import get_cleanup_manager
import tempfile
import os

# Create a temp file
temp_file = os.path.join(tempfile.gettempdir(), 'test_cleanup2.txt')
with open(temp_file, 'w') as f:
    f.write('test')

print(f'Created file: {temp_file}')
print(f'File exists: {os.path.exists(temp_file)}')

# Track for cleanup
cleanup_mgr = get_cleanup_manager()
cleanup_mgr.track_file_created(temp_file)

# Show stats
stats = cleanup_mgr.get_stats()
print(f'Files tracked: {stats["files"]}')

# Run cleanup
print('\n--- Actual cleanup ---')
results = cleanup_mgr.clean_all(dry_run=False, ask_confirmation=False)
print(f'Cleanup results: {results}')
print(f'File exists after cleanup: {os.path.exists(temp_file)}')
