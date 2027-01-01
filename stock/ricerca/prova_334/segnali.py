"""Prova 334: universo, annunci, segnale e candidati delle tre versioni (nessun rendimento delle operazioni), poi le aste di Alpaca.
Uso: python3 -m stock.ricerca.prova_334.segnali candidati | aste"""
import sys, time
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca import rettifiche, serie_complete
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.scarica_opzioni import chiedi

DATI = Path(__file__).parents[1] / "dati"; CASA = DATI / "p334"
FONDO = r"\bETF\b|\bETN\b|\bFund\b|\bIndex\b|iShares|SPDR|ProShares|Direxion"
PAUSA = 1.6                                                              # secondi fra due richieste: al massimo 40 al minuto


def spy_yahoo():
    s = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    return s[(s.index >= "2015-01-01") & (s.index <= "2024-12-31")]


def prezzi():
    """Barre con volume, senza titoli di prova, con le rettifiche applicate."""
    p = pd.read_parquet(DATI / "barre_tutte.parquet")
    p = p[(p.dollari > 0) & (p.data <= "2024-12-31")]
    finti = p.simbolo.isin(["CBX", "IGZ", "ZBZX"]) | ((p.simbolo == "IBO") & (p.data <= "2018-12-31"))
    p = p[~finti].sort_values(["col", "data"]).reset_index(drop=True)
    E = pd.read_csv(rettifiche.ELENCO, keep_default_na=False)
    q = p[p.simbolo.isin(set(E.simbolo))]
    q = q.merge(E[["simbolo", "giorno"]].assign(data=pd.to_datetime(E.giorno)), on=["simbolo", "data"])
    rest = list(dict.fromkeys(q.col))                                    # serie che hanno un giorno sbagliato
    giro = 0
    while rest:                                                          # due serie con lo stesso simbolo: giri separati
        nome = p[p.col.isin(rest)].groupby("col").simbolo.first()
        ora = nome.drop_duplicates(); rest = [c for c in rest if c not in ora.index]; giro += 1
        x = p[p.col.isin(ora.index)]
        C = x.pivot(index="data", columns="simbolo", values="c_a"); O = x.pivot(index="data", columns="simbolo", values="o_a")
        C2, O2 = rettifiche.correggi(C, O)
        for colonna, T in (("c_a", C2), ("o_a", O2)):
            v = T.stack()
            chiave = pd.MultiIndex.from_arrays([x.data, x.simbolo])
            p.loc[x.index, colonna] = v.reindex(chiave).to_numpy()
    return p


def universo(p):
    p = p.assign(mese=p.data.dt.to_period("M"))
    ultimo = p.groupby("mese").data.max()
    u = p.groupby(["mese", "col", "simbolo"], as_index=False, sort=False).agg(dol=("dollari", "median"), n=("data", "size"), data=("data", "max"), prezzo=("c_r", "last"))
    u = u[(u.n >= 10) & (u.data == u.mese.map(ultimo)) & (u.prezzo >= 5)].reset_index(drop=True)
    u = serie_complete.attacca_serie(u, L=pd.read_parquet(DATI / "legame_tutte.parquet")).dropna(subset=["cik"])
    u["cik"] = u.cik.astype("int64")
    A = pd.read_parquet(CASA / "annunci.parquet", columns=["cik"])
    nomi = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    fondo = u.simbolo.map(nomi).fillna("").str.contains(FONDO, regex=True) & ~u.cik.isin(set(A.cik))
    print("righe universo tolte perché fondi", int(fondo.sum()))
    u = u[~fondo].sort_values(["mese", "dol"], ascending=[True, False]).drop_duplicates(["mese", "cik"])
    u["posto"] = u.groupby("mese").cumcount() + 1
    u["vale"] = u.mese + 1
    return u[["vale", "col", "simbolo", "cik", "posto"]]


def annunci(sedute):
    """Tutti i 2.02 con il giorno R (indice della seduta) e l'elenco dei primi entro 40 giorni."""
    a = pd.read_parquet(CASA / "annunci.parquet")
    a = a[~a.cik.between(1068125, 1068128)]
    ny = a.ny.dt.tz_localize(None)
    giorno = ny.dt.normalize()
    i = sedute.searchsorted(giorno)
    seduta = (i < len(sedute)) & (sedute[np.minimum(i, len(sedute) - 1)] == giorno.to_numpy())
    i = np.where(seduta & (ny.dt.hour >= 16).to_numpy(), i + 1, i)
    a = a.assign(ny=ny, iR=i)
    a = a[a.iR < len(sedute)].sort_values(["cik", "ny"]).reset_index(drop=True)
    a["R"] = sedute[a.iR.to_numpy()]
    primo, ult, cik = [], None, None
    for c, r in zip(a.cik.to_numpy(), a.R):
        ok = c != cik or (r - ult).days > 40
        if ok: cik, ult = c, r
        primo.append(ok)
    return a, a[primo]


def candidati():
    y = spy_yahoo(); sedute = y.index[y.index >= "2015-01-01"]
    p = prezzi()
    u = universo(p)
    tutti, primi = annunci(sedute)
    inizio = sedute.searchsorted(pd.Timestamp("2016-01-04"))
    pos = pd.Series(np.arange(len(sedute)), index=sedute)
    C = {}                                                               # serie -> (indici di seduta, chiusure)
    p = p[p.col.isin(set(u.col))]
    for col, x in p.groupby("col", sort=False):
        s = np.full(len(sedute), np.nan); s[pos.reindex(x.data).to_numpy().astype(int)] = x.c_a.to_numpy(); C[col] = s
    spy = y["Adj Close"].to_numpy()
    date_di = {c: g.ny.to_numpy() for c, g in tutti.groupby("cik")}
    # previsione
    P = primi.assign(iP=sedute.searchsorted(primi.R + pd.Timedelta(364, "D")))
    P = P[P.iP < len(sedute)].copy()
    ann = []
    for c, i in zip(P.cik.to_numpy(), P.iP.to_numpy()):
        d = date_di[c]
        da = np.datetime64(sedute[i] - pd.Timedelta(45, "D")); fino = np.datetime64(sedute[i - 1] + pd.Timedelta("09:28:00"))
        ann.append(bool(((d >= da) & (d < fino)).any()))
    P["annullato"] = ann
    print("previsioni", len(P), "annullate", int(P.annullato.sum()))
    vere = {c: g.iR.to_numpy() for c, g in primi.groupby("cik")}
    usc, conteggi = [], {}
    for ver, lo, hi, base in (("V1", 1, 1000, P[~P.annullato]), ("V2", 501, 2000, P[~P.annullato]), ("V3", 1, 1000, primi.assign(iP=primi.iR))):
        e = base[["cik", "iP"]].copy(); e = e[(e.iP >= inizio + 5)]
        e["vale"] = sedute[e.iP.to_numpy() - 2].to_period("M")
        e = e.merge(u[(u.posto >= lo) & (u.posto <= hi)], on=["vale", "cik"]).drop_duplicates(["cik", "iP"])
        seg, giu = [], []
        for col, i in zip(e.col, e.iP):
            s = C[col]
            seg.append(s[i - 2] / s[i - 5] - 1 - (spy[i - 2] / spy[i - 5] - 1))
            giu.append(s[i - 2] / s[i - 3] - 1)
        e["seg"], e["ieri"] = seg, giu
        e = e.dropna(subset=["seg"]).sort_values("iP").reset_index(drop=True)
        t = e.iP.to_numpy() - 2; v = e.seg.to_numpy()
        lato = np.zeros(len(e), int); soglie = {}
        for g in np.unique(t):
            a, b = np.searchsorted(t, g - 63), np.searchsorted(t, g)
            if b - a >= 200:
                q = np.quantile(v[a:b], [.2, .8]); m = t == g
                lato[m & (v < q[0])] = 1; lato[m & (v > q[1])] = -1
        e["lato"] = lato; e["ver"] = ver
        # quante volte la R vera cade fra P-1 e P+2
        e["centro"] = [bool(((vere[c] >= i - 1) & (vere[c] <= i + 2)).any()) for c, i in zip(e.cik, e.iP)]
        entro = e.iP + 2 < len(sedute)
        conteggi[ver] = dict(casi=len(e), candidati=int(((e.lato != 0) & entro).sum()), comprati=int(((e.lato == 1) & entro).sum()), venduti=int(((e.lato == -1) & entro).sum()),
                             R_vera_dentro=round(float(e.centro.mean()), 3))
        usc.append(e[(e.lato != 0) & entro])
    d = pd.concat(usc, ignore_index=True)
    d["in_"], d["out"] = sedute[d.iP.to_numpy() - 1], sedute[d.iP.to_numpy() + 2]
    d["prima"] = sedute[d.iP.to_numpy() - 2]
    p[p.col.isin(set(d.col))][["col", "simbolo", "data", "o_a", "c_a", "c_r"]].to_parquet(CASA / "prezzi_casi.parquet", index=False, compression="zstd")
    d[["ver", "col", "simbolo", "cik", "prima", "in_", "out", "seg", "ieri", "lato", "centro"]].to_parquet(CASA / "candidati.parquet", index=False)
    print(conteggi)


ultima = [0.0]


def pagine(sim, da, a, asof=None):
    R, tok = [], None
    while True:
        par = dict(symbols=",".join(sim), start=da, end=a + "T23:59:00Z", limit=10000, feed="sip")
        if asof: par["asof"] = asof
        if tok: par["page_token"] = tok
        time.sleep(max(0.0, PAUSA - (time.time() - ultima[0]))); ultima[0] = time.time()
        j = chiedi("v2/stocks/auctions", par)
        for s, L in (j.get("auctions") or {}).items():
            for r in L:
                R.append((s, r["d"], scegli(r.get("o"))[0], scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])[0]))
        tok = j.get("next_page_token")
        if not tok: return R


def tavola(R):
    d = pd.DataFrame(R, columns=["sim", "g", "ap", "ch"]); d["g"] = pd.to_datetime(d.g)
    return d.astype({"ap": float, "ch": float})


def aste():
    d = pd.read_parquet(CASA / "candidati.parquet")
    serve = pd.concat([d[["col", "simbolo", "in_"]].rename(columns={"in_": "g"}).assign(q="ap"), d[["col", "simbolo", "out"]].rename(columns={"out": "g"}).assign(q="ch")]).drop_duplicates()
    R, n = [], 0
    mesi = serve.groupby(serve.g.dt.to_period("M"))
    for k, (m, x) in enumerate(mesi):
        S = sorted(set(x.simbolo))
        for j in range(0, len(S), 150):
            R += pagine(S[j:j + 150], str(x.g.min().date()), str(x.g.max().date())); n += 1
        if k % 12 == 0: print("mese", str(m), k + 1, "di", mesi.ngroups, "richieste", n, flush=True)
    a = tavola(R).drop_duplicates(["sim", "g"])
    tavola(pagine(["SPY"], "2016-01-01", "2024-12-31")).drop_duplicates("g").to_parquet(CASA / "aste_spy.parquet", index=False)
    a.merge(serve[["simbolo", "g"]].drop_duplicates().rename(columns={"simbolo": "sim"}), on=["sim", "g"]).to_parquet(CASA / "aste.parquet", index=False)
    # controllo contro la barra; chi non torna si richiede col nome alla data del caso
    p = pd.read_parquet(CASA / "prezzi_casi.parquet").rename(columns={"data": "g"})
    z = serve.merge(p.drop(columns="simbolo"), on=["col", "g"]).merge(a.rename(columns={"sim": "simbolo"}), on=["simbolo", "g"], how="left")
    storto = lontana(z)
    print("prezzi che servono", len(z), "senza asta o lontani dalla barra al primo giro", int(storto.sum()), flush=True)
    R = []
    gruppi = z[storto].groupby("g")
    for k, (g, x) in enumerate(gruppi):
        S = sorted(set(x.simbolo))
        for j in range(0, len(S), 150):
            R += pagine(S[j:j + 150], str(g.date()), str(g.date()), asof=str(g.date()))
        if k % 300 == 0: print("secondo giro", k + 1, "di", gruppi.ngroups, flush=True)
    tavola(R).drop_duplicates(["sim", "g"]).to_parquet(CASA / "aste_alla_data.parquet", index=False)
    print("fatto")


def lontana(z):
    """Vero dove l'asta manca o è lontana più del 5% dalla barra grezza."""
    barra = np.where(z.q == "ap", z.o_a * z.c_r / z.c_a, z.c_r)
    asta = np.where(z.q == "ap", z.ap, z.ch)
    return pd.Series(~(np.abs(asta / barra - 1) <= 0.05), index=z.index)


if __name__ == "__main__":
    {"candidati": candidati, "aste": aste}[sys.argv[1]]()
