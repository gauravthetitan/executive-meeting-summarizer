"""Check environment for Whisper, PyTorch, and ffmpeg.

Runs quick import/version checks and prints guidance for missing pieces.
"""
import subprocess
import shutil
import sys

def check_module(name):
    try:
        mod = __import__(name)
        ver = getattr(mod, '__version__', None)
        return True, ver
    except Exception as e:
        return False, str(e)

print('Checking Python environment')

ok, v = check_module('whisper')
if ok:
    print(f'whisper: installed, version={v}')
else:
    print(f'whisper: NOT installed ({v})')

ok, v = check_module('torch')
if ok:
    try:
        import torch
        cuda = torch.cuda.is_available()
    except Exception as e:
        cuda = f'error checking cuda: {e}'
    print(f'torch: installed, version={v}, cuda_available={cuda}')
else:
    print(f'torch: NOT installed ({v})')

# ffmpeg
ff = shutil.which('ffmpeg')
if ff:
    try:
        out = subprocess.check_output(['ffmpeg', '-version'], stderr=subprocess.STDOUT, text=True)
        first = out.splitlines()[0]
        print(f"ffmpeg: found at {ff} -> {first}")
    except Exception as e:
        print(f'ffmpeg: found at {ff} but failed to run: {e}')
else:
    print('ffmpeg: NOT found on PATH')

# Extra: show pip-installed whisper-related packages
print('\nInstalled packages (whisper, torch, openai-whisper entries) from pip list:')
try:
    out = subprocess.check_output([sys.executable, '-m', 'pip', 'list', '--format=columns'], text=True)
    for line in out.splitlines():
        if any(k in line.lower() for k in ('whisper', 'torch', 'openai-whisper')):
            print(line)
except Exception as e:
    print('Could not run pip list:', e)
