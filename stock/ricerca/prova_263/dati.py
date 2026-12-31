"""Prova 263: pannello giornaliero e universo (REGOLE.md, AMBIGUITA.md). Solo fino al 31/12/2024. Nessun rendimento di strategia qui.
Uso: python3 -m stock.ricerca.prova_263.dati        (costruisce dati/p263/barre.parquet e stampa i controlli dell'universo)"""
import glob, os, re
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.rettifiche import correggi

QUI = Path(__file__).parent; DATI = QUI.parent / "dati"; D = DATI / "p263"; RIS = QUI / "risultati"
FINE = pd.Timestamp("2024-12-31")
SCORPORI = [("IAC", "2020-07-01"), ("PPLI", "2020-07-01"), ("TNL", "2018-06-01"), ("UA", "2016-04-08"), ("UAA", "2016-04-08")]
# fondi ed obbligazioni quotate: parole intere (così «Ultragenyx» o «Ultra Clean» non escono)
FONDI = (r"\bETF\b|\bETFs\b|\bETN\b|\bETNs\b|\bFund\b|iShares|\bSPDR\b|ProShares|Direxion|\bInvesco (?!Ltd)|Vanguard|\b[23]X\b|\bLeveraged\b|\bUltraShort\b|\bUltraPro\b|"
         r"\bIndex\b|Select Sector|VelocityShares|\bTrust Series\b|\bNotes? due\b|\bClosed[- ]End\b|\bETP\b")
ALTRI = r"\bWarrants?\b|\bUnits?\b|\bRights?\b|\bPreferred\b|Depositary|\bADR\b|\bADS\b|New York Registry"


def cartella_lista(nome):
    f = QUI / nome
    return set(f.read_text().split()) if f.exists() else set()


def _leggi(f, cols):
    d = pd.read_csv(f, usecols=["ora"] + cols)
    d["data"] = pd.to_datetime(d.ora.str[:10])
    return d[d.data <= FINE].drop(columns="ora")


def file_alpaca(simboli):
    out = []
    for s in sorted(simboli):
        base = DATI / f"alpaca_{s}_1Day_2015-01-01_2024-12-31_"
        try:
            a = _leggi(f"{base}all.csv.gz", ["Open", "Close"]); r = _leggi(f"{base}raw.csv.gz", ["Close", "Volume", "PrezzoMedio"])
        except (FileNotFoundError, ValueError, pd.errors.EmptyDataError):
            continue
        r = r.rename(columns={"Close": "cr", "Volume": "v"}); j = a.merge(r, on="data")
        j["simbolo"] = s; out.append(j.rename(columns={"Open": "o", "Close": "c"}))
    return pd.concat(out, ignore_index=True)


def scaricati():
    if not (D / "giornalieri_all.parquet").exists(): return None
    a = pd.read_parquet(D / "giornalieri_all.parquet"); r = pd.read_parquet(D / "giornalieri_raw.parquet")
    j = a[["simbolo", "data", "o", "c"]].merge(r[["simbolo", "data", "c", "v", "vw"]].rename(columns={"c": "cr"}), on=["simbolo", "data"])
    return j.rename(columns={"vw": "PrezzoMedio"})


def costruisci():
    p = pd.read_parquet(DATI / "p176d_barre.parquet", columns=["simbolo", "col", "data", "o_a", "c_a", "c_r", "v_a", "dollari"])
    p = p[(p.data <= FINE) & (p.v_a > 0) & (p.c_a > 0) & (p.c_r > 0) & (p.o_a > 0)]
    p = p.rename(columns={"col": "sid", "o_a": "o", "c_a": "c", "c_r": "cr", "dollari": "dl"})[["sid", "simbolo", "data", "o", "c", "cr", "dl"]]
    P = set(pd.read_parquet(DATI / "p176d_barre.parquet", columns=["simbolo"]).simbolo)
    F = {re.match(r"alpaca_(.+?)_1Day_", os.path.basename(f)).group(1) for f in glob.glob(str(DATI / "alpaca_*_1Day_2015-01-01_2024-12-31_raw.csv.gz"))}
    q = [file_alpaca(F - P)]
    s = scaricati()
    if s is not None: q.append(s)
    q = pd.concat(q, ignore_index=True)
    q = q[(q.v > 0) & (q.c > 0) & (q.cr > 0) & (q.o > 0)].copy()
    q["dl"] = q.v * q.PrezzoMedio.fillna(q.cr)
    q = q.sort_values(["simbolo", "data"]).drop_duplicates(["simbolo", "data"])
    salto = q.groupby("simbolo").data.diff().dt.days.fillna(0) > 20
    q["sid"] = q.simbolo + "#" + salto.groupby(q.simbolo).cumsum().astype(int).astype(str)
    q = q[["sid", "simbolo", "data", "o", "c", "cr", "dl"]]
    # la stessa serie sotto due nomi: stessa data, stessa chiusura grezza, dollari entro il 3%
    def chiave(d): return pd.MultiIndex.from_arrays([d.data, d.cr.round(4)])
    m = q.assign(cr4=q.cr.round(4)).reset_index().merge(p.assign(cr4=p.cr.round(4))[["data", "cr4", "dl"]], on=["data", "cr4"], suffixes=("", "_p"))
    doppie = m.loc[(m.dl / m.dl_p - 1).abs() < .03, "index"].unique()
    tolte = q.loc[doppie].groupby("simbolo").size()
    q = q.drop(index=doppie)
    # fra le aggiunte: chi ha la storia più lunga resta
    lung = q.groupby("sid").size(); q["n"] = q.sid.map(lung); q["cr4"] = q.cr.round(4); q["d3"] = q.dl.round(-3)
    q = q.sort_values(["n", "sid"], ascending=[False, True])
    q = q[~q.duplicated(["data", "cr4", "d3"])]
    t = pd.concat([p, q[p.columns]], ignore_index=True)
    assert not t.duplicated(["sid", "data"]).any()
    t.to_parquet(D / "barre.parquet", index=False)
    print(f"pannello: serie dal pannello lungo {p.sid.nunique()}, aggiunte {q.sid.nunique()}, giorni-titolo tolti perché doppi {len(doppie)} ({len(tolte)} simboli); righe {len(t)}")


def calendario():
    return pd.DatetimeIndex(_leggi(DATI / "alpaca_SPY_1Day_2016-01-01_2024-12-31_all.csv.gz", ["Close"]).data)


def nomi():
    a = pd.read_csv(D / "nomi.csv", keep_default_na=False)
    b = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False, dtype={"simbolo": str})
    return pd.concat([b[["simbolo", "nome"]], a[["simbolo", "nome"]]]).drop_duplicates("simbolo").set_index("simbolo").nome.astype(str)


def vietati(simboli):
    n = nomi(); x = n[n.index.isin(simboli)]
    v = set(x[x.str.contains(FONDI, case=False, regex=True) | x.str.contains(ALTRI, case=False, regex=True)].index)
    return (v | cartella_lista("fondi_a_mano.txt")) - cartella_lista("non_fondi.txt")


def tavole():
    """Tavole giorni x serie: o, c (corrette), cr, dl; r = rendimento giornaliero (mancante nei tre scorpori)."""
    t = pd.read_parquet(D / "barre.parquet")
    V = vietati(set(t.simbolo)); t = t[~t.simbolo.isin(V) & t.simbolo.str.fullmatch(r"[A-Z]{1,5}(\.[A-Z]{1,2})?")]
    # solo le serie che almeno un giorno entrano fra le prime 900 per dollari mediani: il resto non può stare nei 500
    cal = calendario()
    dl = t.pivot(index="data", columns="sid", values="dl").reindex(cal)
    med = dl.fillna(0).astype("float32").rolling(60).median()
    rango = med.rank(axis=1, ascending=False)
    tieni = rango.columns[(rango <= 1200).any()]
    t = t[t.sid.isin(tieni)]
    T = {k: t.pivot(index="data", columns="sid", values=k).reindex(cal) for k in ("o", "c", "cr")}
    T["med"] = med[T["c"].columns]; sim = t.drop_duplicates("sid").set_index("sid").simbolo
    O, C = T["o"], T["c"]
    elenco = pd.read_csv(QUI.parent / "rettifiche_sbagliate.csv", keep_default_na=False)
    for sid, s in sim.items():
        if s in set(elenco.simbolo):
            C2, O2 = correggi(C[[sid]].rename(columns={sid: s}), O[[sid]].rename(columns={sid: s}))
            C[sid], O[sid] = C2[s], O2[s]
    buchi = []
    for s, g in SCORPORI:
        g = pd.Timestamp(g)
        for sid in sim.index[sim == s]:
            prima = C[sid][:g - pd.Timedelta(days=1)].dropna()
            if len(prima) and C.at[g, sid] > 0:
                f = C.at[g, sid] / prima.iloc[-1]
                for X in (C, O): X.loc[X.index < g, sid] *= f
                O.at[g, sid] = C.at[g, sid]; buchi.append((sid, g))
    r = C / C.ffill().shift(1) - 1
    for sid, g in buchi: r.at[g, sid] = np.nan
    T["r"] = r; T["sim"] = sim
    return T


def chiave_societa(sim, nom, leg, data):
    x = leg.get(sim)
    if x is not None:
        k = x[(x.da <= data) & (x.a >= data)]
        if len(k): return f"cik{int(k.sort_values('n').cik.iloc[-1])}"
    n = nom.get(sim, "")
    n = re.sub(r"\b(Class|Series) [A-K]\b.*|\bCommon (Stock|Shares)\b.*|\bCapital Stock\b.*|\bOrdinary Shares\b.*", "", n).strip(" ,.-").lower()
    return n or sim


def universo(T):
    """Per ogni mese t (dicembre 2016 .. novembre 2024): i 500 con PRET, ID, dollari, posizione per dollari."""
    cal = T["c"].index; sim = T["sim"]; nom = nomi()
    l = pd.read_parquet(DATI / "legame.parquet"); l["sim"] = l.sim.astype(str).str.split("#").str[0]; leg = dict(tuple(l.groupby("sim")))
    r = T["r"]; cr = T["cr"]; med = T["med"]; cols = r.columns
    fine = pd.Series(cal, index=cal.to_period("M")).groupby(level=0).max()
    out, fusi = [], {}
    for t in pd.period_range("2016-12", "2024-11", freq="M"):
        gt, inizio, stop = fine[t], (fine[t - 12] if t - 12 in fine.index else cal[0]), fine[t - 1]
        w = r[(r.index > inizio) & (r.index <= stop)]
        n = w.notna().sum(); pos = (w > 0).sum(); neg = (w < 0).sum(); pret = (1 + w.fillna(0)).prod() - 1
        ok = (n >= 200) & (cr.loc[gt] >= 5) & (med.loc[gt] > 0)
        scelti, viste = [], set()
        for sid in med.loc[gt][ok].sort_values(ascending=False).index:
            k = chiave_societa(sim[sid], nom, leg, gt)
            if k in viste:
                fusi[(sim[sid], k)] = fusi.get((sim[sid], k), 0) + 1; continue
            viste.add(k); scelti.append(sid)
            if len(scelti) == 500: break
        u = pd.DataFrame({"t": str(t), "sid": scelti, "simbolo": sim[scelti].values, "pret": pret[scelti].values,
                          "id": (np.sign(pret[scelti]) * (neg[scelti] - pos[scelti]) / n[scelti]).values, "sedute": n[scelti].values,
                          "med": med.loc[gt][scelti].values, "rango": np.arange(1, len(scelti) + 1)})
        out.append(u)
    return pd.concat(out, ignore_index=True), fusi


def gruppi(u):
    """Dentro un mese: le 100 vincenti, le 50 «continue», le 50 perdenti «continue»."""
    v = u.sort_values(["pret", "sid"], ascending=[False, True])
    alti, bassi = v.head(100), v.tail(100)
    return (alti, alti.sort_values(["id", "pret"], ascending=[True, False]).head(50), bassi.sort_values(["id", "pret"], ascending=[True, True]).head(50))


if __name__ == "__main__":
    RIS.mkdir(exist_ok=True); costruisci()
    T = tavole(); U, fusi = universo(T); U.to_parquet(D / "universo.parquet", index=False)
    g = [(t, len(u), *(len(x) for x in gruppi(u)), u.med.min()) for t, u in U.groupby("t")]
    g = pd.DataFrame(g, columns=["mese", "universo", "vincenti", "paniere", "perdenti", "mediana_500esimo"]); g.to_csv(RIS / "universo_per_mese.csv", index=False)
    print(f"mesi {len(g)}; universo {g.universo.min()}-{g.universo.max()}; vincenti {g.vincenti.min()}-{g.vincenti.max()}; paniere {g.paniere.min()}-{g.paniere.max()}; perdenti {g.perdenti.min()}-{g.perdenti.max()}")
    print(f"mediana dei dollari del 500esimo: {g.mediana_500esimo.min()/1e6:.0f}-{g.mediana_500esimo.max()/1e6:.0f} milioni; serie in tavola {T['c'].shape[1]}")
    n = nomi(); S = U.simbolo.value_counts()
    pd.DataFrame({"mesi": S, "nome": n.reindex(S.index).fillna("")}).to_csv(RIS / "simboli_scelti.csv")
    pd.Series(fusi).to_csv(RIS / "societa_una_volta.csv")
    print("simboli distinti", len(S), "senza nome", int((n.reindex(S.index).fillna("") == "").sum()), "; unioni «una società»", len(fusi))
