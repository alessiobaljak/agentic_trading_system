"""Prova 340, passo 3: i dividendi in contanti dei titoli dei casi (Alpaca, sola lettura, al massimo 15 richieste al minuto).
Servono per lo stacco (V3) e per controllare che i prezzi corretti non perdano né contino due volte la cedola straordinaria.
    python3 -m stock.ricerca.prova_340.dividendi"""
import time
import pandas as pd, requests

from stock.ricerca import vault
from stock.ricerca.prova_340.scarica import DATI, diario

FILE = DATI / "dividendi.csv"


def simboli_dei_casi(casi):
    """Simbolo della serie, senza il numero, e simbolo scritto dalla SEC accanto al nome."""
    s = set(casi.col.str.split("~").str[0])
    for n in casi.nome:
        m = pd.Series([n]).str.extract(r"\(([A-Z][A-Z0-9.\- ]*(?:, [A-Z0-9.\-]+)*)\)\s+\(CIK")[0][0]
        if isinstance(m, str):
            s.add(m.split(",")[0].strip().replace("-", "."))
    return sorted(x for x in s if x and x.replace(".", "").isalnum())


def chiedi(par):
    for k in range(10):
        time.sleep(4.2)
        r = requests.get("https://data.alpaca.markets/v1/corporate-actions", params=par, timeout=90)
        if r.status_code == 400:
            return None
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(10 * (k + 1))
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError("Alpaca non risponde")


def lotto(simboli, righe):
    tok = None
    while True:
        par = {"symbols": ",".join(simboli), "types": "cash_dividend", "start": "2015-09-01", "end": str(vault.FINE_SVILUPPO.date()), "limit": 1000}
        if tok:
            par["page_token"] = tok
        j = chiedi(par)
        if j is None:
            if len(simboli) == 1:
                diario("simbolo rifiutato", simboli[0])
                return
            m = len(simboli) // 2
            lotto(simboli[:m], righe)
            lotto(simboli[m:], righe)
            return
        righe += j["corporate_actions"].get("cash_dividends", [])
        tok = j.get("next_page_token")
        if not tok:
            return


def main():
    casi = pd.read_csv(DATI / "casi.csv")
    s = simboli_dei_casi(casi[casi.motivo.isna()])
    righe = []
    for i in range(0, len(s), 40):
        lotto(s[i:i + 40], righe)
        diario("dividendi", i, "di", len(s), len(righe))
    d = pd.DataFrame(righe)[["symbol", "ex_date", "rate", "special"]]
    d["ex_date"] = pd.to_datetime(d.ex_date)
    d = d[d.ex_date <= vault.FINE_SVILUPPO].drop_duplicates()
    d.to_csv(FILE, index=False)
    print("simboli", len(s), "dividendi", len(d), "straordinari", int(d.special.sum()))


if __name__ == "__main__":
    main()
