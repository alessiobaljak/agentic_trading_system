"""Prezzi (barre_tutte, volume zero scartato) e operazioni societarie di Alpaca fino al 31/12/2024."""
import pandas as pd
from stock.ricerca.prova_311.comune import DATI, RICERCA, alpaca

TIPI = "cash_dividend,forward_split,reverse_split,stock_dividend,spin_off,unit_split,worthless_removal"


def barre():
    p = pd.read_parquet(RICERCA / "dati" / "barre_tutte.parquet")
    p = p[(p.dollari > 0) & (p.c_r > 0) & (p.c_a > 0) & (p.data <= "2024-12-31")]
    return p.sort_values(["col", "data"])


def azioni(simboli):
    """Operazioni societarie dei simboli, con memoria su file: {tipo, symbol, ex_date, rate, new_rate, old_rate}."""
    f, fatti_f = DATI / "operazioni.parquet", DATI / "operazioni_fatti.txt"
    fatti = set(fatti_f.read_text().split()) if fatti_f.exists() else set()
    nuovi = sorted(set(simboli) - fatti)
    righe = []
    for i in range(0, len(nuovi), 80):
        par = {"symbols": ",".join(nuovi[i:i + 80]), "types": TIPI, "start": "2016-01-01", "end": "2024-12-31", "limit": 1000}
        while True:
            j = alpaca("/v1/corporate-actions", par)
            for tipo, lista in (j.get("corporate_actions") or {}).items():
                for x in lista:
                    righe.append(dict(tipo=tipo, symbol=x.get("symbol") or x.get("source_symbol"), ex_date=x.get("ex_date") or x.get("process_date"),
                                      rate=x.get("rate"), new_rate=x.get("new_rate"), old_rate=x.get("old_rate") or x.get("source_rate"), special=x.get("special")))
            if not j.get("next_page_token"):
                break
            par["page_token"] = j["next_page_token"]
    d = pd.DataFrame(righe, columns=["tipo", "symbol", "ex_date", "rate", "new_rate", "old_rate", "special"])
    d["ex_date"] = pd.to_datetime(d.ex_date)
    d = d[d.ex_date <= "2024-12-31"]
    if f.exists():
        d = pd.concat([pd.read_parquet(f), d], ignore_index=True)
    d = d.drop_duplicates(["tipo", "symbol", "ex_date", "rate", "new_rate", "old_rate"])
    d.to_parquet(f)
    fatti_f.write_text(" ".join(sorted(fatti | set(nuovi))))
    return d[d.symbol.isin(set(simboli))]
