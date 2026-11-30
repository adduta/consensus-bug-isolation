import subprocess, sys
from pathlib import Path

def test_help_flag():
    result = subprocess.run(
        [sys.executable, 'scripts/run_analysis.py', '--help'],
        cwd=Path(__file__).resolve().parents[1],
        capture_output=True, text=True
    )
    assert result.returncode == 0
    assert '--protocol' in result.stdout

def test_unknown_protocol_exits():
    result = subprocess.run(
        [sys.executable, 'scripts/run_analysis.py', '--protocol', 'unknown'],
        cwd=Path(__file__).resolve().parents[1],
        capture_output=True, text=True
    )
    assert result.returncode != 0