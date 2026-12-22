"""Prova 143: l'elenco finale delle offerte in contanti (lettura automatica + correzioni a mano) e le barre grezze di Alpaca.
Uso: python3 offerte.py. Niente dopo il 31/12/2024 senza --chiuso."""
from __future__ import annotations
import sys, time
from pathlib import Path
import pandas as pd
import requests

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI.parents[2]))
from stock.ricerca import vault  # noqa: E402

CHIUSO = "--chiuso" in sys.argv
D = QUI / ("dati_chiuso" if CHIUSO else "dati")
FINE = "2026-12-11" if CHIUSO else "2024-12-31"
SOLO_OTC = "otc"


def elenco(d=D) -> pd.DataFrame:
    u = pd.read_csv(d / "offerte_lette.csv", keep_default_na=False, dtype=str)
    u["escludi"] = ""
    u["valuta"] = "USD"
    c = pd.read_csv(QUI / "correzioni.csv", keep_default_na=False, dtype=str)
    for r in c.itertuples():
        u.loc[u.id.str.endswith(r.id_finale), r.campo] = r.valore
    q = u[(u.tipo == "contanti") & (u.precedenza == "si") & (u.simbolo != "") & (u.escludi == "")].copy()
    q = q[~((q.otc == "1") & ~q.nome.str.startswith("Advanced Emissions"))]          # fuori borsa
    q = q[~q.nome.str.startswith(("MSC INCOME", "Elevai", "DELAWARE INV", "NEUBERGER", "BLACKROCK"))]   # non quotate o a valore del patrimonio
    for col in ("prezzo_min", "prezzo_max"):
        q[col] = pd.to_numeric(q[col], errors="coerce")
    q["simbolo"] = q["simbolo"].str.upper().where(~q.simbolo.str.startswith("CDR"), q.simbolo)
    return q.sort_values(["accettato"]).drop_duplicates(["cik", "data"]).reset_index(drop=True)


def cambio(d=D) -> pd.Series:
    """Dollari canadesi per un dollaro (Yahoo CAD=X), portati avanti nei giorni senza valore."""
    x = pd.read_csv(d / "cambio_CAD.csv")
    s = pd.to_numeric(x.iloc[:, 1], errors="coerce")
    s.index = pd.to_datetime(x.iloc[:, 0])
    s = s.dropna()
    return s if CHIUSO else s[s.index <= "2024-12-31"]


def barre(simbolo, inizio, fine, asof=None, aggiustamento="raw") -> pd.DataFrame:
    fine = min(pd.Timestamp(fine), pd.Timestamp(FINE)).strftime("%Y-%m-%d")
    inizio = max(pd.Timestamp(inizio), pd.Timestamp("2016-01-01")).strftime("%Y-%m-%d")
    (D / "barre").mkdir(exist_ok=True)
    f = D / "barre" / f"{simbolo}_{inizio}_{fine}_{asof or 'x'}_{aggiustamento}.csv"
    if f.exists():
        return pd.read_csv(f, index_col=0, parse_dates=True)
    righe, pagina = [], None
    while True:
        par = {"timeframe": "1Day", "start": inizio, "end": fine, "limit": 10000, "adjustment": aggiustamento, "feed": "sip"}
        if asof:
            par["asof"] = asof
        if pagina:
            par["page_token"] = pagina
        r = requests.get(f"https://data.alpaca.markets/v2/stocks/{simbolo}/bars", params=par, timeout=60)
        if r.status_code == 429:
            time.sleep(3); continue
        if r.status_code in (400, 404, 422):
            break
        r.raise_for_status()
        j = r.json(); righe += j.get("bars") or []; pagina = j.get("next_page_token")
        if not pagina:
            break
    d = pd.DataFrame(righe, columns=["t", "o", "h", "l", "c", "v", "n", "vw"])
    d.index = pd.to_datetime(pd.to_datetime(d["t"], utc=True).dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d"))
    d = d[["o", "h", "l", "c", "v"]]
    if not CHIUSO:
        d = vault.taglia(d)
    d.to_csv(f)
    return d


def barre_offerta(r) -> pd.DataFrame:
    d0 = pd.Timestamp(r.data)
    return barre(r.simbolo, d0 - pd.Timedelta(days=260), d0 + pd.Timedelta(days=200), asof=r.data)


def spy_giorni():
    return barre("SPY", "2016-01-01", FINE).index


def main():
    q = elenco()
    giorni = spy_giorni()
    fx = cambio()
    righe = []
    for r in q.itertuples():
        d = barre_offerta(r)
        dopo = d[d.index > pd.Timestamp(r.data)]
        prossima = giorni[giorni > pd.Timestamp(r.data)]
        ap = None
        if len(prossima) and len(dopo) and dopo.index[0] == prossima[0]:
            ap = float(dopo.o.iloc[0])
        # prezzo dell'offerta in dollari americani con il cambio noto prima dell'ordine (ultimo valore fino al giorno d)
        k = 1.0 if r.valuta == "USD" else 1.0 / float(fx[fx.index <= pd.Timestamp(r.data)].iloc[-1])
        righe.append({"valuta": r.valuta, "id": r.id, "cik": r.cik, "nome": r.nome, "data": r.data, "simbolo": r.simbolo, "prezzo_min": r.prezzo_min * k,
                      "prezzo_max": r.prezzo_max * k, "scadenza": r.scadenza, "barre": len(d), "apertura_d1": ap,
                      "giorno_d1": str(prossima[0].date()) if len(prossima) else ""})
    t = pd.DataFrame(righe)
    t["sconto"] = (t.prezzo_min - t.apertura_d1) / t.prezzo_min
    t["guadagno_al_minimo"] = 99 * (t.prezzo_min - t.apertura_d1)
    t.to_csv(D / "offerte_prezzi.csv", index=False)
    print(len(t), "offerte; senza barre a d+1:", int(t.apertura_d1.isna().sum()), "; senza prezzo minimo:", int(t.prezzo_min.isna().sum()))
    print(t[t.apertura_d1.isna()][["nome", "data", "simbolo", "barre"]].to_string())
    s = t[(t.sconto >= 0.01) & (t.guadagno_al_minimo > 100)]
    print("con sconto >=1% e guadagno al minimo > 100 $:", len(s), "; >=3%:", int((s.sconto >= 0.03).sum()))


if __name__ == "__main__":
    main()
