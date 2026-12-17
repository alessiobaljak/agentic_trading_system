"""Prova 15, periodo chiuso 2025-2026 (17 dicembre 2026): solo rendimenti_variante_2 = variante 2 («solo pagatori regolari, 2 anni»).
Codice di prova.py con DUE sole sostituzioni di testo, controllate (come fa la prova 39): in costruisci la fine del ciclo dei mesi
(dicembre 2024 -> dicembre 2026) e in prepara il nome del file dei dividendi (rifatto fino all'11 dicembre 2026 con la stessa fonte e lo
stesso metodo di scarica.py). Uso: python3 -m stock.ricerca.prova_015.chiuso_2025_2026"""
import inspect
import time

import pandas as pd
import requests

from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca import dati_comuni as dc
from stock.ricerca.prova_015 import prova as p15

QUI = p15.QUI
FILE_DIV = "chiuso_p15_dividendi_alpaca.csv.gz"


def scarica_dividendi():
    out = dc.DATI / FILE_DIV
    if out.exists():
        return
    simboli = sorted(dc.universo_mensile(500)["simbolo"].unique())
    righe = []
    for i in range(0, len(simboli), 50):
        pagina = None
        while True:
            par = {"symbols": ",".join(simboli[i:i + 50]), "types": "cash_dividend", "start": "2015-01-01", "end": "2026-12-11", "limit": 1000}
            if pagina:
                par["page_token"] = pagina
            r = requests.get("https://data.alpaca.markets/v1/corporate-actions", params=par, timeout=90)
            if r.status_code == 429:
                time.sleep(5); continue
            if r.status_code == 400:
                print("400", r.text[:200]); break
            r.raise_for_status(); j = r.json()
            righe += j["corporate_actions"].get("cash_dividends", [])
            pagina = j.get("next_page_token")
            if not pagina:
                break
    d = pd.DataFrame(righe)[["symbol", "ex_date", "process_date", "rate", "special", "foreign"]]
    d["ex_date"] = pd.to_datetime(d["ex_date"]); d = d[d["ex_date"] <= cg.FINE]
    d.to_csv(out, index=False)
    print(len(simboli), "simboli;", len(d), "stacchi;", d.symbol.nunique(), "simboli con almeno uno", flush=True)


def sostituisci(funzione, vecchio, nuovo, nome_nuovo):
    src = inspect.getsource(funzione)
    assert src.count(vecchio) == 1, vecchio
    src = src.replace(vecchio, nuovo).replace(f"def {funzione.__name__}(", f"def {nome_nuovo}(")
    exec(src, p15.__dict__)
    return p15.__dict__[nome_nuovo]


def main():
    cg.apri(15)
    cg.attiva()
    scarica_dividendi()
    prepara = sostituisci(p15.prepara, '"p15_dividendi_alpaca.csv.gz"', f'"{FILE_DIV}"', "prepara_c")
    costruisci = sostituisci(p15.costruisci, 'mi(pd.Timestamp("2024-12-01"))', 'mi(pd.Timestamp("2026-12-01"))', "costruisci_c")
    C, spy, cal, u, div = prepara()
    pesi, st = costruisci("2", C, cal, u, div)
    x, lordo, costi = p15.simula(pesi, C, cal)
    st2 = {k: (v if not isinstance(v, list) else len(v)) for k, v in st.items()}
    print("ultimo giorno", x.index[-1].date(), "st", st2)
    r = cg.scrivi(QUI, "15", "rendimenti_variante_2 · netto (solo pagatori regolari, 2 anni)", x, "E", note=f"Mesi: {st2}. Costo medio giornaliero 2025-26: "
                  f"{float(costi[costi.index >= cg.INIZIO].mean() * 1e4):.2f} punti base.")
    print(r)


if __name__ == "__main__":
    main()
