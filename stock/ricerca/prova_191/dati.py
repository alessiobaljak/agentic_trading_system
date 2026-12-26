"""Prova 191: simboli, campione di controllo e prezzi. Uso: python3 -m stock.ricerca.prova_191.dati simboli | campione | prezzi"""
import sys, time
import pandas as pd, requests
from stock.ricerca.prova_184.scarica import moduli
from stock.ricerca.prova_070.bis_dati import scegli_simbolo
from stock.ricerca.prova_191.scarica import D

B = D / "barre"


def decisioni() -> pd.DataFrame:
    return pd.read_csv(D / "decisioni.csv.gz", parse_dates=["noto", "data", "data_prima"], keep_default_na=False, na_values={"farmaco": [""]})


def simboli():
    t = decisioni(); m = moduli(); m = m[m.cik.isin(set(t.cik))]
    per = {c: g for c, g in m.groupby("cik")}; vuoto = m.iloc[:0]
    r = [scegli_simbolo(per.get(c, vuoto), n.normalize()) for c, n in zip(t.cik, t.noto)]
    t["simbolo"], t["motivo_simbolo"] = [a for a, _ in r], [b for _, b in r]
    t[["id", "cik", "simbolo", "motivo_simbolo"]].to_csv(D / "simboli.csv", index=False)
    print("decisioni", len(t), "con simbolo", int((t.simbolo != "").sum()), "simboli", t.simbolo[t.simbolo != ""].nunique())


def con_simbolo() -> pd.DataFrame:
    s = pd.read_csv(D / "simboli.csv", keep_default_na=False, dtype={"simbolo": str})
    return decisioni().merge(s[["id", "simbolo"]], on="id")


def campione():
    t = con_simbolo(); t = t[(t.simbolo != "") & (t.data >= "2016-01-01")]
    c = t.sample(50, random_state=191).reset_index(drop=True)
    c[["id", "cik", "nome", "simbolo", "farmaco", "data", "noto", "acc", "file", "brano"]].to_csv(D / "campione50.csv", index=False)
    for i, x in c.iterrows():
        print(f"{i + 1}. [{x.nome[:28]} | {x.farmaco} | {x.data.date()} | dep {x.noto.date()}] {' '.join(x.brano.split())}")


def una(simbolo, asof, tipo):
    f = B / f"{simbolo}_{asof}_{tipo}.csv.gz"
    if f.exists():
        return 0
    righe, pagina = [], None
    while True:
        par = {"symbols": simbolo, "timeframe": "1Day", "start": "2016-01-01", "end": "2024-12-31", "limit": 10000, "adjustment": tipo, "feed": "sip", "asof": asof}
        if pagina:
            par["page_token"] = pagina
        time.sleep(1.1)
        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=60)
        if r.status_code == 429:
            time.sleep(20); continue
        if r.status_code in (400, 422):
            break
        r.raise_for_status(); j = r.json(); righe += (j.get("bars") or {}).get(simbolo, []); pagina = j.get("next_page_token")
        if not pagina:
            break
    d = pd.DataFrame(righe, columns=["t", "c", "v"]) if righe else pd.DataFrame(columns=["t", "c", "v"])
    d["g"] = d.t.astype(str).str[:10]
    assert not len(d) or d.g.max() <= "2024-12-31"
    d[["g", "c", "v"]].to_csv(f, index=False)
    return 1


def chiavi() -> pd.DataFrame:
    """Un asof per (società, simbolo): l'ultima data di annuncio."""
    t = con_simbolo(); t = t[(t.simbolo != "") & (t.data >= "2016-01-01")]
    return t.groupby(["cik", "simbolo"]).noto.max().dt.strftime("%Y-%m-%d").reset_index(name="asof")


def prezzi():
    B.mkdir(exist_ok=True); k = chiavi(); extra = pd.DataFrame([("XBI", "2024-12-31"), ("SPY", "2024-12-31")], columns=["simbolo", "asof"])
    lista = pd.concat([k[["simbolo", "asof"]], extra]).drop_duplicates()
    for n, x in enumerate(lista.itertuples()):
        for tipo in ("raw",):          # «all» solo se i controlli passano
            una(x.simbolo, x.asof, tipo)
        if n % 50 == 0:
            print(n, "/", len(lista), flush=True)
    print("FINITO", len(lista))


if __name__ == "__main__":
    {"simboli": simboli, "campione": campione, "prezzi": prezzi}[sys.argv[1]]()
