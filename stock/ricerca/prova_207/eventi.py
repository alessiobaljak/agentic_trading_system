"""Prova 207: eventi di uscita dalla procedura fallimentare dai depositi 8-K in casa, e simbolo nuovo dai moduli 3/4/5. Nessun prezzo.
Uso: python3 -m stock.ricerca.prova_207.eventi"""
import re
from pathlib import Path
import pandas as pd
from stock.ricerca.prova_184.scarica import moduli
from stock.ricerca.prova_070.bis_dati import NON_SIMBOLI

DATI = Path(__file__).resolve().parent.parent / "dati"; D = DATI / "p207"; NY = "America/New_York"


def uscite(d: pd.DataFrame) -> pd.DataFrame:
    """d: depositi 8-K (cik, items, acc, utc). 8-K con 3.03 e 5.03 e una fra 3.02/5.01/5.02, con un 1.03 nei 1.095 giorni prima
    o nello stesso deposito (mai accettato dopo); uno per società ogni 730 giorni; 2016-2024 (ora di New York)."""
    d = d.assign(accettato=d.utc.dt.tz_localize("UTC").dt.tz_convert(NY).dt.tz_localize(None), voci=d["items"].fillna(""))
    voci = d.voci.str.split(",").map(set)
    fall = {c: g.accettato.tolist() for c, g in d[voci.map(lambda s: "1.03" in s)].groupby("cik")}
    q = d[voci.map(lambda s: {"3.03", "5.03"} <= s and bool(s & {"3.02", "5.01", "5.02"}))].sort_values(["accettato", "acc"])
    R, ultimo = [], {}
    for r in q.itertuples():
        g = r.accettato.normalize()
        if not any(x <= r.accettato and (g - x.normalize()).days <= 1095 for x in fall.get(r.cik, [])): continue
        if r.cik in ultimo and (g - ultimo[r.cik]).days < 730: continue
        ultimo[r.cik] = g; R.append(dict(cik=r.cik, acc=r.acc, voci=r.voci, accettato=r.accettato))
    e = pd.DataFrame(R)
    return e[(e.accettato >= "2016-01-01") & (e.accettato < "2025-01-01")].reset_index(drop=True)


def valido(s: str) -> bool:
    """Simbolo di un titolo nuovo: leggibile, non il simbolo di fallimento (cinque lettere con Q) né fuori borsa estero (cinque con F)."""
    return bool(re.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?", s)) and s not in NON_SIMBOLI and s not in {"NONE", "NA", "N.A"} and not (len(s) == 5 and s[-1] in "QF")


def nella_finestra(f: pd.DataFrame, giorno: pd.Timestamp) -> pd.DataFrame:
    return f[(f.data >= giorno - pd.Timedelta(days=5)) & (f.data <= giorno + pd.Timedelta(days=120))]


def simbolo_nuovo(f: pd.DataFrame, giorno: pd.Timestamp) -> str:
    """Il più frequente fra i validi nei moduli da 5 giorni prima a 120 dopo; a parità il depositato più tardi."""
    x = nella_finestra(f, giorno); x = x[x.sim.map(valido)]
    if not len(x): return ""
    g = x.groupby("sim").data.agg(["size", "max"]).sort_values(["size", "max"], ascending=False, kind="stable")
    return str(g.index[0])


def main():
    D.mkdir(parents=True, exist_ok=True)
    d = pd.read_parquet(DATI / "p184" / "depositi.parquet"); e = uscite(d[d.form == "8-K"])
    m = moduli(); m = m[m.cik.isin(set(e.cik))]; per = {c: g for c, g in m.groupby("cik")}; vuoto = m.iloc[:0]
    R = []
    for r in e.itertuples():
        g = r.accettato.normalize(); f = per.get(r.cik, vuoto)
        R.append(dict(simbolo=simbolo_nuovo(f, g), visti=" ".join(f"{k}:{v}" for k, v in nella_finestra(f, g).sim.value_counts().items())))
    e = pd.concat([e, pd.DataFrame(R)], axis=1); e.to_csv(D / "eventi_base.csv", index=False)
    print("eventi", len(e), e.accettato.dt.year.value_counts().sort_index().tolist(), "senza simbolo", int((e.simbolo == "").sum()))
    print(e[e.simbolo == ""][["cik", "accettato", "visti"]].to_string(index=False))


if __name__ == "__main__": main()
