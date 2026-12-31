"""Prova 285, passo 2: simbolo di ogni evento, barre giornaliere (grezze e corrette) da Alpaca, filtro di prezzo e scambi. Nessun rendimento.
Alpaca al massimo 14 richieste al minuto, solo lettura, nessuna chiave letta dal codice. Niente dopo il 31/12/2024."""
import gzip, json, re, time
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.scarica_opzioni import chiedi
from stock.ricerca.prova_184.scarica import moduli

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_285")
RIC = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
D = RIC / "p285"
FINE = pd.Timestamp("2024-12-31")
NY = "America/New_York"
BUONO = re.compile(r"^[A-Z]{1,5}(\.[A-Z]{1,2})?$")
ULTIMA = [0.0]


def alpaca(percorso, par):
    time.sleep(max(0, ULTIMA[0] + 4.3 - time.time()))
    j = chiedi(percorso, par); ULTIMA[0] = time.time()
    return j


def calendario():
    s = pd.read_csv(RIC / "SPY.csv", parse_dates=["Date"])
    return pd.DatetimeIndex(s.Date[(s.Date >= "2016-01-01") & (s.Date <= FINE)])


def sedute(e, K):
    """g0: seduta del deposito (ora di New York, dalle 16 la seduta dopo)."""
    t = pd.to_datetime(e.accettato, utc=True).dt.tz_convert(NY)
    out = []
    for x, data in zip(t, e.data):
        if pd.isna(x):
            d, tardi = data, True                               # senza ora: prudente, seduta dopo
        else:
            d, tardi = pd.Timestamp(x.date()), x.hour >= 16
        i = K.searchsorted(d)
        if i < len(K) and K[i] == d and tardi:
            i += 1
        out.append(i)
    return out


def dal_testo(t):
    S = []
    q = r"[“”\"'‘’]"
    for m in re.finditer(r"(?i:symbols?)\b[^.;]{0,40}?" + q + r"\s*([A-Z]{1,5}(?:\.[A-Z])?)\s*[,.]?" + q, t):
        S.append(m.group(1))
        for m2 in re.finditer(q + r"\s*([A-Z]{1,5}(?:\.[A-Z])?)\s*[,.]?" + q, t[m.end():m.end() + 80]):
            S.append(m2.group(1))
    # Correzione unica (AMBIGUITA.md, punto 15): la forma «(NASDAQ: XYZ)» non vale, nelle biografie degli amministratori indica altre società
    for m in re.finditer(r"(?i:common stock|ordinary shares|common shares)[^•]{0,90}?\s([A-Z]{2,5})\s+(?:The )?(?:Nasdaq|NASDAQ|New York Stock|NYSE)", t):
        S.append(m.group(1))
    return S


def ordina(S):
    """Toglie doppioni, parole che non sono simboli, warrant, unità e diritti; i più citati per primi."""
    no = {"NONE", "SEC", "NYSE", "THE", "OTC", "PIPE", "LLC", "INC", "NA", "A", "I", "N", "CIK", "GAAP", "USA", "ET", "SPAC", "NEW", "OLD", "AND", "OR"}
    n = pd.Series([s for s in S if BUONO.match(s) and s not in no], dtype=str).value_counts()
    tutti = set(n.index)
    out = []
    for s in n.index:
        base = [s[:-k] for k in (1, 2) if len(s) > k]
        if (s.endswith(("W", "U", "R", "WS", ".WS", ".U", ".R")) and any(b.rstrip(".") in tutti for b in base)) or (len(s) == 5 and s[-1] in "WUR") or s.endswith((".WS", ".U", ".R", ".RT")):
            continue
        out.append(s)
    return out[:4]


def barre(simboli, inizio, asof):
    R = {}
    for agg in ("raw", "all"):
        tok = None
        while True:
            p = dict(symbols=",".join(simboli), timeframe="1Day", start=inizio, end="2024-12-31", limit=10000, adjustment=agg, feed="sip", asof=asof)
            if tok:
                p["page_token"] = tok
            j = alpaca("v2/stocks/bars", p)
            for s, L in (j.get("bars") or {}).items():
                for x in L:
                    R.setdefault((s, x["t"][:10]), {}).update({f"o_{agg}": x["o"], f"c_{agg}": x["c"], f"v_{agg}": x["v"], f"vw_{agg}": x.get("vw", x["c"])})
            tok = j.get("next_page_token")
            if not tok:
                break
    d = pd.DataFrame([dict(sim=k[0], g=k[1], **v) for k, v in R.items()], columns=["sim", "g", "o_raw", "c_raw", "v_raw", "vw_raw", "o_all", "c_all", "v_all", "vw_all"])
    d["g"] = pd.to_datetime(d.g)
    return d[(d.v_raw > 0) & (d.g <= FINE)].dropna(subset=["c_raw", "c_all"])


def main():
    K = calendario()
    e = pd.read_csv(D / "eventi_trust.csv", parse_dates=["data"], keep_default_na=False, na_values=[""])
    e["i0"] = sedute(e, K)
    m = moduli()
    m = m[m.cik.isin(set(e.cik))]
    L = pd.read_parquet(RIC / "legame_serie.parquet")
    cand = []
    for x in e.itertuples():
        f = D / "doc" / f"{x.cik}.txt.gz"
        t = gzip.decompress(f.read_bytes()).decode("utf-8", "ignore") if f.exists() else ""
        a = ordina(dal_testo(t))
        g = K[min(x.i0 + 4, len(K) - 1)]
        q = m[(m.cik == x.cik) & (m.data >= x.data - pd.Timedelta("5D")) & (m.data <= x.data + pd.Timedelta("120D"))]
        b = ordina([p for s in q.sim for p in re.split(r"[,;/ ()\[\]:]+", s)])
        c = ordina([s.split("~")[0] for s in L[(L.cik == x.cik) & (L.a >= g) & (L.da <= g + pd.Timedelta("400D"))].simbolo])
        d = ordina(str(x.tickers).split("|")) if isinstance(x.tickers, str) else []
        fonti = [(s, "modulo") for s in a] + [(s, "amministratori") for s in b] + [(s, "legame") for s in c] + [(s, "oggi") for s in d]
        visti, u = set(), []
        for s, fo in fonti:
            if s not in visti:
                visti.add(s); u.append((s, fo))
        cand.append(u)
    e["cand"] = cand
    (D / "barre").mkdir(exist_ok=True)
    pezzi = []
    for mese, g in e.groupby(e.data.dt.to_period("M")):
        f = D / "barre" / f"{mese}.parquet"
        S = sorted({s for u in g.cand for s, _ in u})
        if not f.exists():
            asof = str(min(mese.end_time.normalize() + pd.Timedelta("7D"), FINE).date())
            barre(S, str((mese.start_time - pd.Timedelta("20D")).date()), asof).to_parquet(f) if S else pd.DataFrame().to_parquet(f)
            print("barre", mese, len(g), len(S), flush=True)
    # scelta del primo candidato con la barra di g4; chi resta senza si riprova con asof = g4
    righe, serie = [], []
    for x in e.itertuples():
        mese = x.data.to_period("M")
        B = pd.read_parquet(D / "barre" / f"{mese}.parquet")
        g4 = K[x.i0 + 4] if x.i0 + 4 < len(K) else None
        scelto = None
        if g4 is not None:
            for s, fo in x.cand:
                if len(B) and ((B.sim == s) & (B.g == g4)).any():
                    scelto = (s, fo, B[B.sim == s], str(min(mese.end_time.normalize() + pd.Timedelta("7D"), FINE).date())); break
            if scelto is None and x.cand:
                f = D / "barre" / f"ri_{x.cik}.parquet"
                if not f.exists():
                    barre([s for s, _ in x.cand], str((x.data - pd.Timedelta("30D")).date()), str(g4.date())).to_parquet(f)
                C = pd.read_parquet(f)
                for s, fo in x.cand:
                    if ((C.sim == s) & (C.g == g4)).any():
                        scelto = (s, fo, C[C.sim == s], str(g4.date())); break
        r = dict(cik=x.cik, data=x.data, nome=x.nome, adsh=x.adsh, accettato=x.accettato, doc=x.doc, i0=x.i0, candidati="|".join(s for s, _ in x.cand))
        if scelto:
            s, fo, b, asof = scelto
            r.update(sim=s, fonte=fo, asof=asof)
            serie.append(b.assign(cik=x.cik))
        righe.append(r)
    r = pd.DataFrame(righe)
    r.to_csv(D / "eventi_simboli.csv", index=False)
    pd.concat(serie, ignore_index=True).to_parquet(D / "barre_eventi.parquet")
    print("eventi", len(r), "con prezzi", int(r.sim.notna().sum()), r.fonte.value_counts().to_dict())


if __name__ == "__main__":
    main()
