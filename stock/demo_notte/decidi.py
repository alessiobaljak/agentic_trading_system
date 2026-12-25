"""Quali titoli comprare e vendere stasera: la 176 versione V2 (stock/ricerca/prova_176/RISULTATI_V2.md) calcolata in diretta. Nessun ordine qui dentro.

Due tempi, perché lo scarico è lungo e la decisione no:
* `prepara` (11:30 di New York; alle 14:00 riprova se non è riuscita): universo del mese, barre e aste di 285 sedute, prezzi delle 15:40-15:44 delle 32 sedute prima, apertura di oggi. Salva tutto in un file.
* `decidi` (dalle 15:45:20): prezzi in diretta della borsa IEX 15:30-15:44, mosse a 15 e 30 minuti, titoli da non vendere allo scoperto, modello, 25 e 25.
Le funzioni sono quelle del paper (stock/paper/notte_t5.py) e delle prove (170, 172, 175), senza modifiche. Due differenze, tutte e due già misurate nella prova 176:
prezzi dalla sola IEX (`iex_v2.py`: titoli uguali al 95%) e solo titoli che stanno in una fetta da 1/50 del conto (`conto_finale.py`)."""
import pickle, warnings
from datetime import datetime
from pathlib import Path
import joblib
import numpy as np, pandas as pd
from stock.paper import notte_t5 as N
from stock.ricerca import aste, dati_comuni as dc
from stock.ricerca.prova_170 import prova as M0
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_175 import prova as T

PER_LATO, MARGINE = 25, 1.01                                  # come conto_finale: la fetta deve bastare anche con il prezzo più alto dell'1%
TITOLI_MIN = 1300                                             # sotto questo numero di titoli con un prezzo la decisione non si prende
GRUPPI = {"grandi": slice(0, 500), "medie": slice(500, None)}
MODELLI = Path(N.__file__).parent / "modelli"


class DatiMancanti(RuntimeError):
    """La decisione di oggi non si può prendere: nessun ordine."""


def cartelle(base: Path) -> None:
    """Tutto quello che si scarica o si salva va nella cartella dello stato: quella del codice sulla macchina è di sola lettura."""
    base = Path(base); (base / "dati").mkdir(parents=True, exist_ok=True); N.F_UNI, N.F_PRE, N.CART, dc.DATI = base / "universo_1500.csv", base / "non_prestabili.csv", base / "dati", base / "dati"


def f_pronto(g) -> Path: return N.CART / f"pronto_{pd.Timestamp(g):%Y-%m-%d}.pkl"


def modello(anno: int):
    f = MODELLI / f"v2_{anno}.joblib"
    if not f.exists(): raise DatiMancanti(f"manca il modello del {anno} (si rifà ogni gennaio: prova_176.insieme anni {anno})")
    with warnings.catch_warnings():
        warnings.simplefilter("error"); return joblib.load(f)          # un modello salvato con un'altra versione della libreria è un errore, non un avviso


def prepara(g, adesso: datetime) -> dict:
    g = pd.Timestamp(g); fine = N._limite(adesso); modello(g.year); spy = N.calendario(fine); cal = spy.index
    if cal[-1] != g: raise DatiMancanti(f"l'ultima seduta nei dati è {cal[-1].date()}, non {g.date()}")
    for f in N.CART.glob("pronto_*.pkl"):
        if f < f_pronto(g): f.unlink()                                                         # solo i giorni passati: una prova a mano non cancella i dati di oggi
    vecchie = {f"{x:%Y-%m-%d}" for x in cal[-45:]}
    for f in N.CART.glob("20*_*.parquet"):
        if f.name[:10] not in vecchie: f.unlink()
    K = cal[-(N.SEDUTE + 1):]; ultime = K[-(N.SEDUTE_P1 + 1):]; mesi = sorted({x.to_period("M").to_timestamp() for x in ultime})
    if not N.F_UNI.exists() or not (pd.read_csv(N.F_UNI, parse_dates=["mese"]).mese == mesi[-1]).any(): (dc.DATI / "titoli_alpaca.csv").unlink(missing_ok=True)      # mese nuovo: elenco dei titoli fresco
    U = {m: N.universo(m) for m in mesi}; out = {"g": g, "spy": spy, "K": K, "gruppi": {}}
    for nome, fetta in GRUPPI.items():
        u = pd.concat([x.iloc[fetta] for x in U.values()], ignore_index=True); S = sorted(set(u.simbolo)); D = N.giornaliere(S, K[0].strftime("%Y-%m-%d"), fine)
        P = {c: D["all"].pivot(index="ora", columns="simbolo", values=c).reindex(K) for c in ("Open", "Close", "Volume")}; G = D["raw"].pivot(index="ora", columns="simbolo", values="Close").reindex(index=K, columns=P["Close"].columns)
        R = {}
        for x in ultime[:-1]: s = sorted(u.simbolo[u.mese == x.to_period("M").to_timestamp()]); R[x] = N.media(N.finestra(x, s, "15:40", "15:44", x in N.CORTE), 40, 44, 2)
        out["gruppi"][nome] = dict(u=u, P=P, G=G, A0=N.aste_giorni(S, K[0].strftime("%Y-%m-%d"), fine), R=R, oggi=sorted(u.simbolo[u.mese == mesi[-1]]))
    aperti = sum(int(x["A0"]["ap"].reindex(index=[g], columns=x["oggi"]).notna().sum().sum()) for x in out["gruppi"].values()); out["aperti"] = aperti
    if aperti < TITOLI_MIN: raise DatiMancanti(f"apertura di oggi nota solo per {aperti} titoli su 1.500")
    tmp = f_pronto(g).with_suffix(".tmp")
    with open(tmp, "wb") as h: pickle.dump(out, h)
    tmp.replace(f_pronto(g))                                      # intero o niente: una preparazione uccisa a metà non lascia dati a metà
    return out


def iex(g, simboli, corta) -> pd.Series:
    """Prezzo alle 15:45 dalla sola borsa IEX, in diretta e gratis: media delle 15:40-15:44, altrimenti l'ultimo minuto con scambi dalle 15:30 (come prova_176/iex.py)."""
    da, fi = ((pd.Timestamp(f"{g:%Y-%m-%d} {h}", tz=N.NY) - pd.Timedelta(hours=3 if corta else 0)).isoformat() for h in ("15:30", "15:44")); R = []
    for i in range(0, len(simboli), 500):
        for p in N._pagine("v2/stocks/bars", "bars", dict(symbols=",".join(simboli[i:i + 500]), timeframe="1Min", start=da, end=fi, limit=10000, adjustment="raw", feed="iex")):
            for s, L in p.items(): R += [(s, pd.Timestamp(x["t"]).minute, x["vw"], x["v"]) for x in L]
    d = pd.DataFrame(R, columns=["sim", "m", "vw", "v"]).sort_values("m"); a = d[d.m >= 40].assign(pv=lambda x: x.vw * x.v).groupby("sim")[["pv", "v"]].sum(); return (a.pv / a.v).reindex(d.sim.unique()).fillna(d.groupby("sim").vw.last())


def righe(pronto: dict, dopo, corta: bool, prezzi=iex) -> pd.DataFrame:
    """Una riga per titolo con i dati d'ingresso del modello, calcolati come in notte_t5.decidi. `dopo` = la seduta dopo: nei dati di oggi non c'è ancora, e il modello usa i giorni che mancano.
    `rif` = l'ultimo prezzo di oggi di tutte le borse quando si sono preparati i dati: un prezzo IEX sotto la metà o sopra il doppio è un errore, e il titolo esce."""
    g, spy, K, out = pronto["g"], pronto["spy"], pronto["K"], []
    for x in pronto["gruppi"].values():
        u, P, G, A0 = x["u"], x["P"], x["G"], x["A0"]; col = P["Close"].columns; vecchio = aste.leggi; aste.leggi = lambda c, A0=A0: A0
        try: A = aste.pannelli(P, (), grezze=G)
        finally: aste.leggi = vecchio
        ins = pd.DataFrame(False, index=K, columns=col); me = K.to_period("M").to_timestamp()
        for m, y in u.groupby("mese"): ins.loc[me == m, [s for s in y.simbolo if s in ins.columns]] = True
        px, rif = prezzi(g, x["oggi"], corta), G.loc[g]; px = px[(px / rif.reindex(px.index)).between(.5, 2)]
        elig = ins & (G >= 5) & (P["Close"].notna().cumsum() >= 60) & P["Close"].notna(); P1 = pd.DataFrame({**x["R"], g: px}).T.reindex(index=K, columns=col)
        Z, _ = M0.pannello(P, spy, elig, P1, A); Z = Z[Z.g == g].reset_index(drop=True); riga = lambda s: s.reindex(Z.sim).to_numpy(); posto = lambda s: s.rank(pct=True) - .5
        Z["giorni"] = (pd.Timestamp(dopo) - g).days; Z["lungo"] = int((pd.Timestamp(dopo) - g).days > 3); Z["rif"] = riga(rif)
        Z["giu"] = riga(P1.loc[g] / (A["ch"].shift(1).loc[g] / A["k"].loc[g]) - 1); Z["giu_r"] = posto(Z.giu); Z["prezzo"] = posto(Z.P1); w = N.finestra(g, x["oggi"], "15:13", "15:29", corta)
        for k, (a, b) in {15: (28, 29), 30: (13, 14)}.items():
            q = N.media(w, a, b, 1)
            if q.reindex(Z.sim).notna().mean() < .7: raise DatiMancanti(f"prezzi di {k} minuti fa per meno del 70% dei titoli")
            Z[f"q{k}"] = posto(pd.Series(-(Z.P1.to_numpy() / riga(q) - 1), index=Z.index)).fillna(0)
        out.append(Z)
    return pd.concat(out, ignore_index=True)


def scegli(Z: pd.DataFrame, no: set, valore: float, modelli) -> pd.DataFrame:
    """25 da comprare (lato 1) e 25 da vendere allo scoperto (lato -1), azioni intere, ognuna in una fetta da 1/50 del valore."""
    if len(Z) < TITOLI_MIN - 100: raise DatiMancanti(f"solo {len(Z)} titoli con tutti i dati")
    fetta = valore / (2 * PER_LATO); Z = Z.assign(V2=sum(m.predict(Z[T.F].to_numpy("float32")) for m in modelli) / len(modelli)); Z.loc[Z.sim.isin(no), "giu"] = -1.0
    f = Q.posizioni(Z[Z.P1 * MARGINE <= fetta].copy(), Z.V2, PER_LATO); f = f.assign(qta=np.floor(fetta / (f.P1 * MARGINE)).astype(int)); f = f[f.qta > 0]; n = f.lato.value_counts()
    if n.get(1, 0) != PER_LATO or n.get(-1, 0) != PER_LATO: raise DatiMancanti(f"scelti {n.get(1, 0)} da comprare e {n.get(-1, 0)} da vendere, non 25 e 25")
    return f[["sim", "lato", "qta", "P1", "rif", "V2"]].sort_values("V2", ascending=False).reset_index(drop=True)


def decidi(g, dopo, valore: float, corta: bool) -> pd.DataFrame:
    g = pd.Timestamp(g)
    if not f_pronto(g).exists(): raise DatiMancanti("la preparazione di oggi non c'è")
    with open(f_pronto(g), "rb") as h: pronto = pickle.load(h)
    Z = righe(pronto, dopo, corta); no = N.non_prestabili(g, set(Z.sim)); return scegli(Z, no, valore, modello(g.year))
