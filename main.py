"""
main.py — Punto de entrada del intérprete.

Uso:
    python main.py              → inicia el REPL interactivo
    python main.py archivo.go   → analiza un archivo Go
"""

import sys
import os

# Agrega la carpeta del proyecto al path para encontrar los módulos
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from repl import run_repl

if __name__ == "__main__":
    run_repl()