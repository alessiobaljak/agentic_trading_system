"""Aspetta che lo scarico dei depositi lasci il blocco (cosi' le richieste alla SEC non si sommano) e poi chiede i settori per il segnale rimescolato."""
import fcntl, sys

sys.path.insert(0, "/home/user/agentic_trading_system")
from stock.ricerca.prova_356 import scarico as S
from stock.ricerca.prova_356 import settore_universo as U

blocco = open(S.P / "scarico.lock", "a")
fcntl.flock(blocco, fcntl.LOCK_EX)
if "SCARICO FINITO" in (S.P / "scarico.log").read_text():
    U.main()
else:
    S.dico("lo scarico si e' fermato prima della fine: riprenderlo (SCARICO.md), poi rilanciare poi.py")
