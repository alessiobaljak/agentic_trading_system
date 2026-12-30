import sys; sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,'/home/user/agentic_trading_system')
from stock.insieme import calcolo_224 as K, lettura_224 as L
S=Path('/tmp/claude-0/s/783908924507/scratchpad/rif'); K.QUI=S; K.RIS=S/'risultati_224'; L.RIS=K.RIS
D=K.carica()
if sys.argv[1]=='parita': K.parita(D)
else: L.esegui(sys.argv[1],D)
