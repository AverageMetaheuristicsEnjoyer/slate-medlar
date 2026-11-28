"""Print available bytes and inodes only; never read directory contents."""
import os
import subprocess
import sys

if len(sys.argv) != 1:
    raise SystemExit(2)
failed = False
for label in ('HOME', 'NFS2', 'NFS3', 'LOGS', 'SCRATCH'):
    path = os.environ.get('DF_ONLY_' + label, '')
    if not os.path.isabs(path):
        print('DF_ONLY', label, 'missing_path', flush=True)
        failed = True
        continue
    try:
        result = subprocess.run(['/bin/df', '-B1', '--output=avail,iavail', '--', path],
                                capture_output=True, text=True, timeout=15, check=True)
        fields = result.stdout.splitlines()[-1].split()
        if len(fields) != 2 or not all(field.isdecimal() for field in fields):
            raise ValueError('invalid counters')
        print('DF_ONLY', label, *fields, flush=True)
    except (OSError, ValueError, IndexError, subprocess.SubprocessError):
        print('DF_ONLY', label, 'unavailable', flush=True)
        failed = True
raise SystemExit(int(failed))
