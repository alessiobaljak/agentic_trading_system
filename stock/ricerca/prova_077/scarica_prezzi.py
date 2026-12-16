"""Prova 77: prezzi Alpaca (raw e all, 2015-2024, tagliati dal vault) dei simboli candidati per nome che non sono ancora in dati/. Solo prezzi, nessuna richiesta alla SEC.
Lancio: python3 -I /home/user/agentic_trading_system/stock/ricerca/prova_077/scarica_prezzi.py"""
import sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
sys.path.insert(0, "/home/user/agentic_trading_system")
from stock.ricerca import dati_comuni as dc
from stock.ricerca.prova_077 import simboli as S
from stock.ricerca.prova_070 import prova as P70

RIS = Path("/home/user/agentic_trading_system/stock/ricerca/prova_077/risultati")


def candidati_tutti():
    el = S.elenco_alpaca(); ix, ins = S.indice_parole(el)
    cal = P70.calendario(); ev, _, _ = P70.tutti_gli_eventi(cal)
    sims = set()
    for e in ev:
        for s, _ in S.candidati_nome(e["nome"], el, ix, ins):
            sims.add(s)
    return sorted(sims)


def main():
    senza_prima = set(pd.read_csv(S.DATI / "p70_sec/prezzi_senza_barre.csv", dtype=str, keep_default_na=False)["simbolo"])
    serve = [s for s in candidati_tutti() if not P70.ha_prezzi(s) and s not in senza_prima]
    print("da scaricare", len(serve), flush=True)
    senza, errori = [], []
    def due(s):
        for t in range(3):
            try:
                a = dc.barre_alpaca(s, "1Day", "2015-01-01", "2024-12-31", "all")
                r = dc.barre_alpaca(s, "1Day", "2015-01-01", "2024-12-31", "raw")
                return s, (len(a) > 0 and len(r) > 0)
            except Exception as e:
                print("errore", s, str(e)[:100], flush=True); time.sleep(5)
        return s, None
    with ThreadPoolExecutor(3) as ex:
        for s, ok in ex.map(due, serve):
            if ok is None: errori.append(s)
            elif not ok: senza.append(s)
    pd.DataFrame({"simbolo": senza}).to_csv(RIS / "prezzi_senza_barre.csv", index=False)
    pd.DataFrame({"simbolo": errori}).to_csv(RIS / "prezzi_errori.csv", index=False)
    print("FINITO; senza barre", len(senza), "errori", len(errori))

if __name__ == "__main__":
    main()
