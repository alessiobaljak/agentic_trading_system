"""Prova 223: dati di GLD fino al 31/12/2024 in dati/p223/ e controlli, senza nessun rendimento di strategia."""
from pathlib import Path
import pandas as pd
from stock.ricerca import dati_comuni, vault
from stock.ricerca.scarica_opzioni import chiedi
from stock.ricerca.scarica_aste import scegli

DEST = Path(__file__).resolve().parents[1] / "dati" / "p223"
INIZIO, FINE, NY = "2016-01-01", "2024-12-31", "America/New_York"


def pagine(percorso, par):
    tok = None
    while True:
        j = chiedi(percorso, {**par, **({"page_token": tok} if tok else {})})
        yield j
        tok = j.get("next_page_token")
        if not tok:
            return


def giornaliere(agg):
    dati_comuni.DATI = DEST                              # il caricatore ufficiale, ma scrive solo in dati/p223/
    d = dati_comuni.barre_alpaca("GLD", "1Day", INIZIO, "2025-01-01", agg)
    d.index = d.index.tz_localize(None).normalize()
    return vault.taglia(d)


def yahoo():
    dati_comuni.DATI = DEST
    return dati_comuni.giornalieri_yahoo(["GLD"], INIZIO)["GLD"]


def aste():
    f = DEST / "aste.csv"
    if not f.exists():
        R = []
        for j in pagine("v2/stocks/auctions", dict(symbols="GLD", start=INIZIO, end=FINE + "T23:59:00Z", limit=10000, feed="sip")):
            for r in (j.get("auctions") or {}).get("GLD", []):
                a = scegli(r.get("o")); L = [x for x in (r.get("c") or []) if x["t"][:10] == r["d"] and x.get("p", 0) > 0]
                c = scegli(L); ora = max(L, key=lambda z: z.get("s", 0))["t"] if L else ""
                R.append((r["d"], a[0], a[2], c[0], c[2], ora))
        pd.DataFrame(R, columns=["g", "ap", "ap_x", "ch", "ch_x", "ora_ch"]).to_csv(f, index=False)
    d = pd.read_csv(f, parse_dates=["g"]).drop_duplicates("g", keep="last").set_index("g")
    return vault.taglia(d)


def minuti(cal, chiusura):
    """Per ogni seduta: apertura della prima barra dalle 09:31 in poi e dalle (chiusura - 10', entro 5 minuti), e il massimo fra le due."""
    f = DEST / "minuti.csv"
    if not f.exists():
        R = []
        for mese in pd.period_range(INIZIO[:7], FINE[:7], freq="M"):
            giorni = cal[(cal.year == mese.year) & (cal.month == mese.month)]
            bb = []
            par = dict(symbols="GLD", timeframe="1Min", start=f"{mese.start_time.date()}T00:00:00Z", end=f"{mese.end_time.date()}T23:59:00Z",
                       limit=10000, adjustment="raw", feed="sip")
            for j in pagine("v2/stocks/bars", par):
                bb += (j.get("bars") or {}).get("GLD", [])
            d = pd.DataFrame(bb)
            d.index = pd.DatetimeIndex(pd.to_datetime(d.t, utc=True)).tz_convert(NY).tz_localize(None)
            for g in giorni:
                a, u = g + pd.Timedelta("09:31:00"), chiusura[g] - pd.Timedelta(minutes=10)
                e = d[a:u - pd.Timedelta(minutes=1)]; x = d[u:u + pd.Timedelta(minutes=5)]
                corpo = d[a:u - pd.Timedelta(minutes=1)]
                R.append((g, e.o.iloc[0] if len(e) else None, x.o.iloc[0] if len(x) else None, corpo.h.max() if len(corpo) else None,
                          str(e.index[0].time()) if len(e) else "", str(x.index[0].time()) if len(x) else ""))
        pd.DataFrame(R, columns=["g", "p0931", "p1550", "massimo", "ora_e", "ora_u"]).to_csv(f, index=False)
    return vault.taglia(pd.read_csv(f, parse_dates=["g"]).set_index("g"))


def carica():
    DEST.mkdir(parents=True, exist_ok=True)
    B, T = giornaliere("raw"), giornaliere("all")
    cal = B.index
    A = aste().reindex(cal)
    ora = pd.to_datetime(A.ora_ch, utc=True, errors="coerce").dt.tz_convert(NY).dt.tz_localize(None)
    chiusura = pd.Series([o.floor("min") if pd.notna(o) else g + pd.Timedelta("16:00:00") for g, o in ora.items()], index=cal)
    M = minuti(cal, chiusura).reindex(cal)
    P = pd.DataFrame(dict(ap=A.ap.fillna(B.Open), ch=A.ch.fillna(B.Close), asta_ap=A.ap, asta_ch=A.ch, ap_x=A.ap_x, ch_x=A.ch_x,
                          bch=B.Close, adj=T.Close.reindex(cal), vol=B.Volume, p0931=M.p0931, p1550=M.p1550, massimo=M.massimo,
                          chiusura=chiusura), index=cal)
    return cal, P


def controlli():
    cal, P = carica()
    y = yahoo().reindex(cal)
    dap = (P.ap / y.Open - 1).abs(); dch = (P.ch / y.Close - 1).abs(); d931 = (P.p0931 / P.ap - 1).abs()
    n = dict(sedute=len(cal), dal=str(cal.min().date()), al=str(cal.max().date()), doppie=int(cal.duplicated().sum()), volume0=int((P.vol <= 0).sum()),
             aste_ap_mancanti=int(P.asta_ap.isna().sum()), aste_ch_mancanti=int(P.asta_ch.isna().sum()),
             grezze_corrette=float((P.bch / P.adj - 1).abs().max()), yahoo_ch=float(dch.max()), yahoo_ap=float(dap.max()),
             yahoo_mancanti=int(y.Close.isna().sum()), manca0931=int(P.p0931.isna().sum()), manca1550=int(P.p1550.isna().sum()),
             d931=float(d931.max()), chiusure_anticipate=int((P.chiusura.dt.hour < 15).sum()))
    err = []
    if n["sedute"] != 2264 or n["doppie"] or n["volume0"]: err.append("sedute")
    if max(n["aste_ap_mancanti"], n["aste_ch_mancanti"]) > 5: err.append("aste mancanti")
    if n["grezze_corrette"] > 1e-9: err.append("grezze diverse dalle corrette")
    if n["yahoo_mancanti"] or n["yahoo_ch"] > .005: err.append("chiusure lontane da Yahoo")
    if dap.drop(pd.Timestamp("2016-08-12")).max() > .01: err.append("aperture lontane da Yahoo")   # 12/8/2016: REGOLE.md «Aggiunta sui dati»
    if n["manca0931"] or n["manca1550"]: err.append("barre al minuto mancanti")
    if n["d931"] > .03: err.append("09:31 lontana dall'asta")
    n["yahoo_ap_media_pb"] = float(dap.mean() * 1e4); n["yahoo_ch_media_pb"] = float(dch.mean() * 1e4)
    n["peggiori_ap"] = {str(k.date()): round(float(v), 4) for k, v in dap.nlargest(3).items()}
    n["peggiori_ch"] = {str(k.date()): round(float(v), 4) for k, v in dch.nlargest(3).items()}
    return n, err


if __name__ == "__main__":
    n, e = controlli()
    for k, v in n.items(): print(k, v)
    print("CONTROLLI:", "tutti passati" if not e else e)
