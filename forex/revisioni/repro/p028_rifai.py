"""Revisione 028/029: uso python3 p028_rifai.py 028|029"""
"""Rifà i calcoli delle due prove con i loro programmi, scrivendo in dati/revisione_028/rifatto_*."""
import sys, shutil; sys.path.insert(0, "/home/user/agentic_trading_system")
from pathlib import Path
T = Path("/home/user/agentic_trading_system/forex/ricerca/dati/revisione_028")
n = sys.argv[1]
if n == "028":
    from forex.ricerca.prova_028 import calcolo as C
    d = T / "rifatto_028"; d.mkdir(exist_ok=True); C.Q = d
else:
    from forex.ricerca.prova_029 import calcolo as C
    d = T / "rifatto_029"; d.mkdir(exist_ok=True)
    for f in ("varianti.csv", "orologio.csv"): shutil.copy(C.M.QUI / f, d / f)
    C.Q = d
C.principale()
