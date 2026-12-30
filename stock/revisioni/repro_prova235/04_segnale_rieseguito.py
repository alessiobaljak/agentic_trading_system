"""Passo 4: riesegue segnale.py com'e' (otto partenze piu' rifinitura) in una cartella a parte e confronta con segnale.csv. Circa mezz'ora: OMP_NUM_THREADS=1."""
import sys; sys.dont_write_bytecode = True
sys.path.insert(0, "/home/user/agentic_trading_system")
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_235 import segnale as S
if __name__ == "__main__":
    vera = S.QUI; S.QUI = Path(sys.argv[1]); S.QUI.mkdir(parents=True, exist_ok=True); S.main()
    a, b = pd.read_csv(vera / "segnale.csv"), pd.read_csv(S.QUI / "segnale.csv")
    print("previsione diff max", np.abs(a.previsione - b.previsione).max(), "stati diversi", int(((a.p < 0) != (b.p < 0)).sum()), "F e h uguali", (a.F == b.F).all() and (a.h == b.h).all())
