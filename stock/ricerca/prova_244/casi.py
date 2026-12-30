"""Prova 244, passo 1: indici dei moduli SEC 2015-2024, NT 10-K/10-Q, primo avviso in 365 giorni, società con serie di prezzi (legame)."""
import gzip, io, re, time
from pathlib import Path
import pandas as pd, requests

QUI = Path(__file__).parent; D = QUI.parent / "dati" / "p244"; DATI = QUI.parent / "dati"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}


def sec(url, prova=5):
    for k in range(prova):
        time.sleep(1.05)                                             # al massimo 1 richiesta al secondo (limite diviso con un altro calcolo)
        r = requests.get(url, headers=UA, timeout=120)
        if r.status_code == 200: return r
        if r.status_code in (403, 429): raise RuntimeError(f"SEC ferma le richieste: {r.status_code} {url}")
        time.sleep(3 * (k + 1))
    r.raise_for_status()


def indici():
    f = D / "nt.csv"
    if f.exists(): return pd.read_csv(f, parse_dates=["depositato"])
    R = []; riga = re.compile(r"^(NT 10-[KQ])\s{2,}(.+?)\s+(\d{1,10})\s+(\d{4}-\d{2}-\d{2})\s+(edgar/\S+)\s*$")
    for a in range(2015, 2025):
        for q in range(1, 5):
            t = sec(f"https://www.sec.gov/Archives/edgar/full-index/{a}/QTR{q}/form.idx").content.decode("latin-1")
            n = 0
            for x in t.splitlines():
                m = riga.match(x)
                if m: R.append(m.groups()); n += 1
            assert n > 200, (a, q, n)
    d = pd.DataFrame(R, columns=["modulo", "nome", "cik", "depositato", "file"]); d["cik"] = d.cik.astype("int64"); d["depositato"] = pd.to_datetime(d.depositato)
    d = d.drop_duplicates(["cik", "file"]).sort_values(["depositato", "cik"]); d.to_csv(f, index=False); return d


def primi(d):
    d = d.sort_values(["cik", "depositato", "file"]).copy(); g = d.groupby("cik").depositato
    d["prima"] = g.shift(1); d["primo"] = d.prima.isna() | ((d.depositato - d.prima).dt.days > 365)
    return d


if __name__ == "__main__":
    d = primi(indici()); p = d[d.primo & (d.depositato.dt.year >= 2016)]
    print("moduli", len(d), "primi 2016-2024", len(p), p.groupby(p.depositato.dt.year).size().to_dict())


def legame_pulito():
    L = pd.read_parquet(DATI / "legame.parquet")
    L["serie"] = L.sim.str.upper().str.strip("'\"()[] ").str.replace("-", ".", regex=False)
    L["serie"] = L.serie.str.split("#").str[0]
    return L[L.serie.str.match(r"^[A-Z]{1,5}(\.[A-Z]{1,2})?$") & ~L.serie.isin(["NONE", "NA", "N.A"])]


def candidati():
    """Primo avviso 2016-2024 x serie del legame al giorno del deposito (giorno dopo compreso)."""
    d = primi(indici()); p = d[d.primo & (d.depositato.dt.year >= 2016)].reset_index(drop=True); p["caso"] = p.index
    x = p.merge(legame_pulito()[["cik", "serie", "da", "a", "tipo"]], on="cik", how="inner")
    x = x[(x.da <= x.depositato + pd.Timedelta(days=1)) & (x.a >= x.depositato)]
    return p, x.drop_duplicates(["caso", "serie"])
