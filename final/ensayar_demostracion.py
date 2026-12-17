from pathlib import Path
import subprocess
import sys

RUTA_PROYECTO = Path(__file__).resolve().parents[1]

subprocess.run(
    [sys.executable, '-X', 'utf8', str(RUTA_PROYECTO / 'final/verificar_defensa.py')],
    cwd=RUTA_PROYECTO,
    check=True,
)
subprocess.run(
    [sys.executable, '-X', 'utf8', str(RUTA_PROYECTO / 'scripts/verificar.py')],
    cwd=RUTA_PROYECTO,
    check=True,
)
