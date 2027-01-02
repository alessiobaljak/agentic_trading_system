"""Domanda 1 (riproducibilita') e lettura: si rilancia il codice della prova com'e', scrivendo nella cartella di passaggio, e si confronta con i file salvati. Uso: versioni | caso | parita"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
R = Path('/home/user/agentic_trading_system'); sys.path.insert(0, str(R)); USC = R / 'stock/ricerca/dati/rev346' / 'rilancio'; USC.mkdir(parents=True, exist_ok=True)
from stock.insieme import calcolo_346 as K
K.QUI = USC; K.RIS = USC
cosa = sys.argv[1]
if cosa == 'parita': K.parita(K.dati())
else: {'versioni': K.versioni, 'caso': K.caso}[cosa](K.dal_2018(K.dati()))
