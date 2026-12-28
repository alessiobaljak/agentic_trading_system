"""Prova 147: barre giornaliere grezze di Alpaca (solo lettura) attorno a ogni evento tenuto. Niente dal 2025. Uso: python3 -m stock.ricerca.prova_147.scarica_prezzi"""
import time
import pandas as pd, requests
from stock.ricerca import vault
from stock.ricerca.prova_147.eventi import D, QUI, calendario


def barre(sim, da, a, asof):
    par = {"timeframe": "1Day", "start": str(da.date()), "end": str(a.date()), "limit": 1000, "adjustment": "raw", "feed": "sip"}
    if asof is not None: par["asof"] = str(asof.date())
    for t in range(8):
        r = requests.get(f"https://data.alpaca.markets/v2/stocks/{sim}/bars", params=par, timeout=60)
        if r.status_code == 429 or r.status_code >= 500: time.sleep(5 * (t + 1)); continue
        if r.status_code in (400, 404, 422): return []
        r.raise_for_status(); return r.json().get("bars") or []
    raise RuntimeError("Alpaca non risponde")


def main():
    E = pd.read_csv(QUI / "eventi.csv", parse_dates=["efficacia", "ultimo_giorno"], keep_default_na=False, na_values=[""])
    L = pd.read_csv(D / "documenti_letti.csv", usecols=["cik", "sim_sec", "sim_testo"])
    cal = calendario(); righe, scelte = [], []
    for k, r in enumerate(E[E.esito == "tenuto"].itertuples()):
        x = L[L.cik == r.cik]
        cand = [r.sim] if isinstance(r.sim, str) else []
        cand += [s for c in ("sim_sec", "sim_testo") for v in x[c].dropna() for s in str(v).split(";") if s]
        cand = list(dict.fromkeys(c.replace("-", ".") for c in cand))[:4]
        i = cal.searchsorted(r.efficacia); fine = cal[min(i + 15, len(cal) - 1)]; da = r.efficacia - pd.Timedelta(days=40)
        preso = None; dopo = False
        for s in cand:
            for asof in (r.ultimo_giorno, None):
                b = [z for z in barre(s, da, fine, asof) if z["v"] > 0]
                g = [z["t"][:10] for z in b]
                if str(r.ultimo_giorno.date()) in g: preso = (s, asof is not None, b); break
                dopo = dopo or any(d >= str(r.efficacia.date()) for d in g)
            if preso: break
        if preso:
            righe += [dict(cik=r.cik, efficacia=str(r.efficacia.date()), data=z["t"][:10], open=z["o"], close=z["c"], volume=z["v"]) for z in preso[2]]
        scelte.append(dict(cik=r.cik, efficacia=str(r.efficacia.date()), sim_prezzo=preso[0] if preso else "", con_asof=preso[1] if preso else "", trovato=bool(preso), solo_dopo=not preso and dopo))
        if k % 50 == 49: print(k + 1, flush=True)
    d = pd.DataFrame(righe); d["data"] = pd.to_datetime(d.data); d = vault.taglia(d.set_index("data")); vault.controlla_serie(d, prova=147)
    d.to_csv(D / "barre.csv.gz"); pd.DataFrame(scelte).to_csv(QUI / "risultati" / "simboli_prezzi.csv", index=False)
    s = pd.DataFrame(scelte); print("eventi", len(s), "trovati", int(s.trovato.sum()), "solo dopo", int(s.solo_dopo.sum()), "con asof", int((s.con_asof == True).sum()))


if __name__ == "__main__": main()
