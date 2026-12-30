"""Prova 230: percorsi comuni. Lancio di ogni script: python3 -I -B stock/ricerca/prova_230/<nome>.py"""
import sys
from pathlib import Path
RADICE = Path("/home/user/agentic_trading_system"); sys.path.insert(0, str(RADICE))
QUI = RADICE / "stock/ricerca/prova_230"; DATI = RADICE / "stock/ricerca/dati/p230"; FTD = RADICE / "stock/ricerca/prova_144/dati/ftd"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
