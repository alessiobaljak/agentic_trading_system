"""Paper a tavolino della notte fra azioni con il modello ad alberi (prove 175 e 176, stock/ricerca/prova_176/RISULTATI_V2.md). Solo calcoli, nessun ordine.

Ogni sera di borsa: decisione con i prezzi fino alle 15:45 di New York (12:45 nelle sedute corte), 25 titoli comprati e 25 venduti allo scoperto all'asta di chiusura, tutto chiuso
all'asta d'apertura della seduta dopo. Prezzi: aste ufficiali di Alpaca. Fattore di dividendi e frazionamenti: chiusura aggiustata / non aggiustata.
Linee: **176-notte** (la principale: modello V2 su tutti i 1.500, 25 per lato) e 176-notte-1pb (la stessa con 0,01% di scarto per lato); di controllo 175-T5 (i 500 piu' scambiati), 176-T5-medie (dal 501 al 1.500), 175-176-meta. Rendimenti oltre gli interessi a leva 1; accanto la notte dello SPY.
Corti: solo titoli facili da prendere in prestito quel giorno (elenco di Alpaca, salvato in non_prestabili.csv), mai sotto -7% dalla chiusura di ieri.
Modelli: modelli/v2_<anno>.joblib e t5_<anno>.joblib, allenati dal 2016 alla fine dell'anno prima; per l'anno nuovo vanno rifatti (prova_176.insieme anni <anno>, prova_176.prova modelli <anno>), mai dentro l'anno.
Uso: python3 -m stock.paper.notte_t5            (aggiunge solo le notti concluse, dopo INIZIO)
     python3 -m stock.paper.notte_t5 controllo 2026-12-08     (confronto con la ricerca su una notte gia' vista: non scrive niente)
File: notte_t5.csv (una riga per notte e linea), notte_t5_titoli.csv (titoli e lati di ogni notte). Dati scaricati in ricerca/dati/paper_t5/ (fuori da git, si rifanno da soli)."""
import re, sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import joblib
import numpy as np, pandas as pd
from stock.paper import ordine
from stock.ricerca import aste, dati_comuni as dc, vault
from stock.ricerca.scarica_opzioni import chiedi
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.prova_170 import prova as M0
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_175 import prova as T

QUI = Path(__file__).parent; CART = Q.DATI / "paper_t5"; NY = ZoneInfo("America/New_York")
INIZIO = pd.Timestamp("2026-12-24")                      # prima chiusura decisa: niente rendimenti prima (stock/VAULT.md)
N, SEDUTE, SEDUTE_P1 = 25, 285, 32
F_PAGINA = QUI / "paper_176.csv"                       # la linea principale nella forma di paper_60_61.csv, per la dashboard (dashboard/strumenti/azioni_dati.py)
F_NOTTI, F_TITOLI, F_UNI, F_PRE = QUI / "notte_t5.csv", QUI / "notte_t5_titoli.csv", QUI / "universo_1500.csv", QUI / "non_prestabili.csv"
F_SERA, F_GRATIS = QUI / "non_prestabili_sera.csv", QUI / "notte_gratis.csv"
GRUPPI = {"175-T5": "grandi", "176-T5-medie": "medie"}


def _limite(adesso):                                     # il piano gratuito non da' gli ultimi 15 minuti
    return (adesso.astimezone(ZoneInfo("UTC")) - timedelta(minutes=16)).strftime("%Y-%m-%dT%H:%M:%SZ")


def _pagine(percorso, chiave, par):
    tok = None
    while True:
        j = chiedi(percorso, {**par, **({"page_token": tok} if tok else {})}); yield j.get(chiave) or {}; tok = j.get("next_page_token")
        if not tok: return


def universo(mese: pd.Timestamp, salva=True) -> pd.DataFrame:
    """I 1.500 titoli piu' scambiati nel mese prima, in ordine di scambi: si calcola una volta al mese e non cambia piu'."""
    u = pd.read_csv(F_UNI, parse_dates=["mese"], dtype={"simbolo": str}, keep_default_na=False) if F_UNI.exists() else pd.DataFrame(columns=["mese", "simbolo"])
    if (u.mese == mese).any(): return u[u.mese == mese].reset_index(drop=True)
    prima = (mese.to_period("M") - 1).to_timestamp(); simboli = [s for s in dc.elenco_titoli()["simbolo"] if re.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?", s)]; R = []
    for i in range(0, len(simboli), 100): R += dc._barre_molti(simboli[i:i + 100], "1Month", prima.strftime("%Y-%m-%d"), mese.strftime("%Y-%m-%d"))
    b = pd.DataFrame(R); b["ora"] = pd.to_datetime(b["ora"], utc=True).dt.tz_localize(None); b = b[b["ora"].dt.to_period("M") == prima.to_period("M")]; vecchi = (dc.mensili_tutti, vault.FINE_SVILUPPO)
    try: dc.mensili_tutti = lambda *a, **k: b.copy(); vault.FINE_SVILUPPO = mese; nu = dc.universo_mensile(1500)
    finally: dc.mensili_tutti, vault.FINE_SVILUPPO = vecchi
    nu = nu[pd.to_datetime(nu.mese) == mese].reset_index(drop=True)
    if len(nu) < 1500: raise RuntimeError(f"universo di {mese:%Y-%m} con {len(nu)} titoli: barre mensili incomplete?")
    if salva: nu.to_csv(F_UNI, mode="a", header=not F_UNI.exists(), index=False, date_format="%Y-%m-%d")
    return nu.assign(mese=mese)


def giornaliere(simboli, da, fine):
    R = {"all": [], "raw": []}
    def uno(a):
        corr, S = a; out = []
        for p in _pagine("v2/stocks/bars", "bars", dict(symbols=",".join(S), timeframe="1Day", start=da, end=fine, limit=10000, adjustment=corr, feed="sip")):
            for s, L in p.items(): out += [(s, x["t"][:10], x["o"], x["c"], x["v"]) for x in L]
        return corr, out
    L = [(c, simboli[i:i + 50]) for c in R for i in range(0, len(simboli), 50)]
    with ThreadPoolExecutor(5) as ex:
        for c, o in ex.map(uno, L): R[c] += o
    D = {}
    for c, r in R.items(): d = pd.DataFrame(r, columns=["simbolo", "ora", "Open", "Close", "Volume"]); d["ora"] = pd.to_datetime(d["ora"]); D[c] = d.drop_duplicates(["ora", "simbolo"], keep="last")
    return D


def aste_giorni(simboli, da, fine):
    def uno(S):
        out = []
        for p in _pagine("v2/stocks/auctions", "auctions", dict(symbols=",".join(S), start=da, end=fine, limit=10000, feed="sip")):
            for s, L in p.items():
                for r in L: out.append((s, r["d"], scegli(r.get("o"))[0], scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])[0]))
        return out
    with ThreadPoolExecutor(5) as ex: R = [x for o in ex.map(uno, [simboli[i:i + 20] for i in range(0, len(simboli), 20)]) for x in o]
    d = pd.DataFrame(R, columns=["sim", "g", "ap", "ch"]); d["g"] = pd.to_datetime(d["g"]); d = d.drop_duplicates(["sim", "g"], keep="last"); return {k: d.pivot(index="g", columns="sim", values=k) for k in ("ap", "ch")}


def finestra(g, simboli, h1, h2, corta):
    """Barre al minuto non aggiustate; nelle sedute corte tutto tre ore prima."""
    f = CART / f"{g:%Y-%m-%d}_{h1.replace(':', '')}_{len(simboli)}.parquet"
    if f.exists(): return pd.read_parquet(f)
    da, fi = ((pd.Timestamp(f"{g:%Y-%m-%d} {h}", tz=NY) - pd.Timedelta(hours=3 if corta else 0)) for h in (h1, h2)); R = []
    for p in _pagine("v2/stocks/bars", "bars", dict(symbols=",".join(simboli), timeframe="1Min", start=da.isoformat(), end=fi.isoformat(), limit=10000, adjustment="raw", feed="sip")):
        for s, L in p.items(): R += [(s, pd.Timestamp(x["t"]).minute, x["vw"], x["v"]) for x in L]
    d = pd.DataFrame(R, columns=["sim", "m", "vw", "v"]); CART.mkdir(parents=True, exist_ok=True); d.to_parquet(f); return d


def media(d, a, b, minimo):
    x = d[(d.m >= a) & (d.m <= b)]; x = x.assign(pv=x.vw.astype(float) * x.v).groupby("sim").agg(pv=("pv", "sum"), v=("v", "sum"), n=("v", "size")); x = x[x.n >= minimo]; return x.pv / x.v


def non_prestabili(giorno, simboli, salva=True) -> set:
    """Titoli che oggi Alpaca non da' in prestito facile. Se l'elenco non risponde vale l'ultimo salvato."""
    try:
        import requests
        r = requests.get("https://paper-api.alpaca.markets/v2/assets", params=dict(status="active", asset_class="us_equity"), timeout=60); r.raise_for_status(); no = {x["symbol"] for x in r.json() if not x.get("easy_to_borrow")} & set(simboli)
        if salva: pd.DataFrame({"giorno": f"{giorno:%Y-%m-%d}", "simbolo": sorted(no)}).to_csv(F_PRE, mode="a", header=not F_PRE.exists(), index=False)
        return no
    except Exception as e:                                # noqa: BLE001 - si va avanti con l'ultimo elenco e lo si dice
        if not F_PRE.exists(): raise
        d = pd.read_csv(F_PRE, dtype=str, keep_default_na=False); print("elenco dei prestabili non disponibile, uso quello del", d.giorno.max(), type(e).__name__); return set(d.simbolo[d.giorno == d.giorno.max()])


def fotografa(adesso) -> int:
    """L'elenco dei titoli non prestabili nel pomeriggio stesso della decisione (revisore, prova 197, Alto 1): i venduti in cima alla classifica sono spesso i piu' difficili. Fuori dalle ore 12-16 di New York di un giorno feriale non fa niente; nello stesso giorno vale l'ultima foto."""
    if adesso.weekday() > 4 or not 12 <= adesso.hour < 16 or not F_UNI.exists(): return 0
    import requests
    u = pd.read_csv(F_UNI, dtype={"simbolo": str}, keep_default_na=False); S = set(u.simbolo[u.mese == u.mese.max()]); r = requests.get("https://paper-api.alpaca.markets/v2/assets", params=dict(status="active", asset_class="us_equity"), timeout=60); r.raise_for_status(); si = {x["symbol"] for x in r.json() if x.get("easy_to_borrow") and x.get("shortable")}
    oggi = f"{adesso:%Y-%m-%d}"; d = pd.DataFrame({"giorno": oggi, "ora": f"{adesso:%H:%M}", "simbolo": sorted(S - si)}); v = pd.read_csv(F_SERA, dtype=str, keep_default_na=False) if F_SERA.exists() else d.iloc[:0]; pd.concat([v[v.giorno != oggi], d]).to_csv(F_SERA, index=False); return len(d)


def della_sera(g):
    """I non prestabili della foto del giorno g, o None se quel giorno non c'e' la foto."""
    if not F_SERA.exists(): return None
    d = pd.read_csv(F_SERA, dtype=str, keep_default_na=False); d = d[d.giorno == f"{g:%Y-%m-%d}"]; return set(d.simbolo) if len(d) else None


def calendario(fine):
    j = chiedi("v2/stocks/bars", dict(symbols="SPY", timeframe="1Day", start="2025-06-01", end=fine, limit=10000, adjustment="all", feed="sip"))["bars"]["SPY"]; d = pd.DataFrame([(x["t"][:10], x["o"], x["c"]) for x in j], columns=["g", "Open", "Close"]); d["g"] = pd.to_datetime(d["g"]); return d.set_index("g")


CORTE = {pd.Timestamp(x) for x in ("2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24", "2027-07-02", "2027-11-26", "2027-12-23")}   # chiusura alle 13:00


def decidi(notti, adesso, salva=True, tavola=None):
    """Titoli e rendimenti delle notti richieste (date della chiusura; la seduta dopo dev'essere gia' aperta). `tavola`: elenco dove mettere anche tutte le righe con i dati d'ingresso (serve a riaddestra.py)."""
    fine = _limite(adesso); spy = calendario(fine); cal = spy.index; ultime = [g for g in notti if g in cal and g != cal[-1]]
    if not ultime: return None
    da = cal[max(0, cal.get_loc(min(ultime)) - SEDUTE)]; K = cal[(cal >= da)]; mesi = sorted({g.to_period("M").to_timestamp() for g in K[-(len(K[K >= min(ultime)]) + SEDUTE_P1):]}); U = {m: universo(m, salva) for m in mesi}; out, tutti = [], []; no = non_prestabili(max(ultime), set(pd.concat(U.values()).simbolo), salva); dopo = dict(zip(cal[:-1], cal[1:]))
    for linea, gruppo in GRUPPI.items():
        u = pd.concat([x.iloc[:500] if gruppo == "grandi" else x.iloc[500:] for x in U.values()], ignore_index=True); S = sorted(set(u.simbolo)); D = giornaliere(S, da.strftime("%Y-%m-%d"), fine)
        P = {c: D["all"].pivot(index="ora", columns="simbolo", values=c).reindex(K) for c in ("Open", "Close", "Volume")}; G = D["raw"].pivot(index="ora", columns="simbolo", values="Close").reindex(index=K, columns=P["Close"].columns)
        A0 = aste_giorni(S, da.strftime("%Y-%m-%d"), fine); vecchio = aste.leggi; aste.leggi = lambda c: A0
        try: A = aste.pannelli(P, (), grezze=G)
        finally: aste.leggi = vecchio
        ins = pd.DataFrame(False, index=K, columns=P["Close"].columns); me = K.to_period("M").to_timestamp()
        for m, x in u.groupby("mese"): ins.loc[me == m, [s for s in x.simbolo if s in ins.columns]] = True
        # 60 sedute di storia, come la 13; prezzo minimo sul prezzo non aggiustato (correzione del revisore, 24/12/2026)
        elig = ins & (G >= 5) & (P["Close"].notna().cumsum() >= 60) & P["Close"].notna(); i0 = K.get_loc(min(ultime)); R = {}
        for g in K[max(0, i0 - SEDUTE_P1):]:
            if g == K[-1] and g not in ultime: continue
            s = sorted(u.simbolo[u.mese == g.to_period("M").to_timestamp()]); R[g] = media(finestra(g, s, "15:40", "15:44", g in CORTE), 40, 44, 2)
        P1 = pd.DataFrame(R).T.reindex(index=K, columns=P["Close"].columns); Z, _ = M0.pannello(P, spy, elig, P1, A); Z = Z[Z.g.isin(ultime)].copy(); mi = pd.MultiIndex.from_frame(Z[["g", "sim"]]); pr = lambda X: X.stack().reindex(mi).to_numpy(); posto = lambda s: s.groupby(Z.g).rank(pct=True) - .5
        Z["giu"] = pr(P1 / (A["ch"].shift(1) / A["k"]) - 1); Z["giu_r"] = posto(Z.giu); Z["prezzo"] = posto(Z.P1); q = {15: {}, 30: {}}
        for g in ultime: w = finestra(g, sorted(u.simbolo[u.mese == g.to_period("M").to_timestamp()]), "15:13", "15:29", g in CORTE); q[15][g], q[30][g] = media(w, 28, 29, 1), media(w, 13, 14, 1)
        for k in (15, 30): Z[f"q{k}"] = posto(pd.Series(-(Z.P1.to_numpy() / pr(pd.DataFrame(q[k]).T.reindex(columns=P["Close"].columns)) - 1), index=Z.index)).fillna(0)
        Z["T5"] = Z["V2"] = 0.0
        for a in Z.g.dt.year.unique():
            r = Z.g.dt.year == a
            for c, nome in (("T5", "t5"), ("V2", "v2")): L = joblib.load(QUI / "modelli" / f"{nome}_{a}.joblib"); Z.loc[r, c] = sum(m.predict(Z.loc[r, T.F].to_numpy("float32") if c == "V2" else Z.loc[r, T.F].astype("float32")) for m in L) / len(L)
        sera = {g: della_sera(g) for g in ultime}; Z.loc[[k in (no if sera[g] is None else sera[g]) for g, k in zip(Z.g, Z.sim)], "giu"] = -1.0; tutti.append(Z.assign(gruppo=gruppo)); out.append(Q.posizioni(Z, Z.T5, N).assign(linea=linea, previsione=lambda x: x.T5))
    W = pd.concat(tutti, ignore_index=True)
    if tavola is not None: tavola.append(W)
    out.append(Q.posizioni(W, W.V2, N).assign(linea="176-notte", previsione=lambda x: x.V2)); out += [dieci(W, netta).assign(linea=l, previsione=lambda x: x.V2) for l, netta in DIECI.items()]; f = pd.concat(out, ignore_index=True)
    f["r"] = f.lato * f.y.fillna(0) - Q.SEC - np.where(f.lato < 0, Q.PRESTITO / 360 * f.giorni, 0); f["dopo"] = f.g.map(dopo); return f


COMMISSIONE = .0043        # dollari per azione per lato: 0,0040 di commissione piu' le piccole tasse per azione
DIECI = {"197-dieci": False, "197-dieci-netta": True}      # solo misura in avanti (LETTURA_NOTTE.md): 10 per lato invece di 25; «netta» toglie la commissione dal punteggio. Uguale a prova_197/prova.py (test)


def dieci(W, netta, n=10, fetta=1500):
    z = W[(W.P1 * 1.01 <= fetta) & W.V2.notna()]
    if not netta: return Q.posizioni(z, z.V2, n)
    z = z[z.groupby("g").V2.transform("size") >= 2 * n + 20]; c = 2 * COMMISSIONE / z.P1; k = (z.V2 - c).groupby(z.g).rank(ascending=False, method="first"); v = (z.V2 + c).where(~(z.giu < Q.SSR)).groupby(z.g).rank(ascending=True, method="first")
    z = z.assign(lato=np.where(k <= n, 1, np.where(v <= n, -1, 0))); return z[z.lato != 0].copy()


def righe(f):
    R = []
    for g, x in f.groupby("g"):
        v = {}
        for l, y in x.groupby("linea"): v[l] = .5 * (y.r[y.lato > 0].mean() + y.r[y.lato < 0].mean()); R.append(dict(chiusura=g.date(), apertura=x.dopo.iloc[0].date(), linea=l, netto=v[l], lunghi=y.r[y.lato > 0].mean(), corti=y.r[y.lato < 0].mean(), titoli=len(y), senza_prezzo=int(y.y.isna().sum()), notte_spy=x.nspy.iloc[0]))
        if {"175-T5", "176-T5-medie"} <= set(v): R.append(dict(chiusura=g.date(), apertura=x.dopo.iloc[0].date(), linea="175-176-meta", netto=(v["175-T5"] + v["176-T5-medie"]) / 2, titoli=100, notte_spy=x.nspy.iloc[0]))
        if "176-notte" in v:
            R.append(dict(chiusura=g.date(), apertura=x.dopo.iloc[0].date(), linea="176-notte-1pb", netto=v["176-notte"] - 2e-4, titoli=50, notte_spy=x.nspy.iloc[0]))
        for l in ("176-notte", *DIECI):                               # le spese vere del piano di Alpaca con le aste (prova 193)
            if l not in v: continue
            y = x[x.linea == l]; c = 2 * COMMISSIONE / y.P1; com = .5 * (c[y.lato > 0].mean() + c[y.lato < 0].mean())
            R.append(dict(chiusura=g.date(), apertura=x.dopo.iloc[0].date(), linea=l + "-spese", netto=v[l] - 2e-4 - com, titoli=len(y), notte_spy=x.nspy.iloc[0]))
    return pd.DataFrame(R)


def lettera_denaro(sim, g):
    """Prima quotazione valida dalle 15:58 di New York (12:58 nelle sedute corte): denaro e lettera di tutta la borsa."""
    t = pd.Timestamp(f"{g:%Y-%m-%d} {'12:58' if g in CORTE else '15:58'}", tz=NY).tz_convert("UTC")
    for x in chiedi(f"v2/stocks/{sim}/quotes", dict(start=t.isoformat(), end=(t + pd.Timedelta(30, "s")).isoformat(), limit=50, feed="sip")).get("quotes") or []:
        if x["bp"] > 0 and x["ap"] > x["bp"] and x["ap"] / x["bp"] - 1 < .2: return x["bp"], x["ap"]
    return np.nan, np.nan


def gratis(f, prezzi=lettera_denaro):
    """La linea 197-dieci come si farebbe sul conto senza commissioni: entrata a mercato alle 15:58 (lettera per chi compra, denaro per chi vende), uscita al prezzo ufficiale d'apertura con un ordine mandato la sera (regola scritta di Alpaca, misura 198). Senza quotazione: asta peggiorata dello 0,03%."""
    x = f[f.linea == "197-dieci"].copy(); R = []
    if x.empty: return pd.DataFrame(), pd.DataFrame()
    q = [prezzi(s, g) for s, g in zip(x.sim, x.g)]; x["denaro"], x["lettera"] = [a for a, _ in q], [b for _, b in q]; e = np.where(x.lato > 0, x.lettera, x.denaro); x["entrata"] = np.where(np.isfinite(e), e, x.ch * (1 + 3e-4 * x.lato)); x["senza"] = ~np.isfinite(e)
    x["r"] = x.r - x.lato * x.y.fillna(0) + x.lato * ((1 + x.y.fillna(0)) * x.ch / x.entrata - 1)
    for g, y in x.groupby("g"):
        R.append(dict(chiusura=g.date(), apertura=y.dopo.iloc[0].date(), linea="197-dieci-gratis", netto=.5 * (y.r[y.lato > 0].mean() + y.r[y.lato < 0].mean()), lunghi=y.r[y.lato > 0].mean(), corti=y.r[y.lato < 0].mean(), titoli=len(y), senza_prezzo=int(y.senza.sum()), notte_spy=y.nspy.iloc[0]))
        l = y[y.lato > 0]; R.append(dict(chiusura=g.date(), apertura=y.dopo.iloc[0].date(), linea="208-soli-comprati", netto=.5 * l.r.mean(), lunghi=l.r.mean(), titoli=len(l), senza_prezzo=int(l.senza.sum()), notte_spy=y.nspy.iloc[0]))          # meta' del conto, senza vendite allo scoperto (misura 208)
    return pd.DataFrame(R), x[["g", "sim", "lato", "ch", "denaro", "lettera", "entrata", "y", "r"]]


def pagina(notti: pd.DataFrame) -> pd.DataFrame:
    """La linea 176-notte come le altre linee del paper: una partenza e un giorno per notte (data = giorno dell'uscita), valore da 100."""
    x = notti[notti.linea == "176-notte"].sort_values("chiusura"); q = "lunghi=25|corti=25"; v = 100.0; R = [dict(data=f"{INIZIO:%Y-%m-%d}", linea="176-notte", tipo="partenza", quota=q, lordo="", costi="", rendimento_netto="", valore="100.000000")]
    for r in x.itertuples(): v *= 1 + r.netto; R.append(dict(data=str(r.apertura)[:10], linea="176-notte", tipo="giorno", quota=q, lordo=f"{r.netto:.8f}", costi="0.00000000", rendimento_netto=f"{r.netto:.8f}", valore=f"{v:.6f}"))
    return pd.DataFrame(R)


def main(adesso=None):
    adesso = adesso or datetime.now(NY)
    try: n = fotografa(adesso); print("non prestabili salvati:", n) if n else None
    except Exception as e: print("foto dei prestabili non riuscita:", type(e).__name__)          # noqa: BLE001 - e' una misura: non ferma il paper
    fatte = set(pd.to_datetime(pd.read_csv(F_NOTTI).chiusura)) if F_NOTTI.exists() else set(); cal = calendario(_limite(adesso)).index; da_fare = [g for g in cal[:-1] if g >= INIZIO and g not in fatte]
    if cal[-1].date() == adesso.date() and (adesso.hour, adesso.minute) < (10, 5): da_fare = [g for g in da_fare if g != cal[-2]]          # l'asta d'apertura di oggi non e' ancora nei dati gratuiti
    if not F_PAGINA.exists(): pagina(pd.DataFrame(columns=["linea", "chiusura"])).to_csv(F_PAGINA, index=False)
    if not da_fare: print("notte T5: nessuna notte nuova"); return
    f = decidi(da_fare, adesso); r = righe(f); gr, dett = gratis(f); r = pd.concat([r, gr], ignore_index=True); ordine.controlla(r.linea); dett.to_csv(F_GRATIS, mode="a", header=not F_GRATIS.exists(), index=False, float_format="%.6f")
    r.to_csv(F_NOTTI, mode="a", header=not F_NOTTI.exists(), index=False, float_format="%.8f"); f[["g", "linea", "sim", "lato", "previsione", "P1", "ch", "y"]].to_csv(F_TITOLI, mode="a", header=not F_TITOLI.exists(), index=False, float_format="%.6f")
    pagina(pd.read_csv(F_NOTTI)).to_csv(F_PAGINA, index=False); print(r.to_string())


def controllo(g):
    g = pd.Timestamp(g); f = decidi([g], datetime.now(NY), salva=False); print(righe(f).round(5).to_string())
    gr, dett = gratis(f); print(gr.round(5).to_string()); print(dett.round(4).head(6).to_string())
    for l, file in (("175-T5", "p175_chiuso_%d.parquet"), ("176-T5-medie", "p176_chiuso_%d.parquet")):
        p = Q.DATI / (file % g.year)
        if not p.exists(): print(l, "ricerca non disponibile"); continue
        Z = pd.read_parquet(p); Z = Z[Z.g == g]
        if "giu" not in Z: Z = Z.merge(pd.read_parquet(Q.DATI / "p172_chiuso.parquet"), on=["g", "sim"])
        a = Q.posizioni(Z, Z.T5, N).set_index("sim").lato; b = f[f.linea == l].set_index("sim").lato; print(l, "titoli uguali", int((a.reindex(b.index) == b).sum()), "su", len(b))
    p = Q.DATI / f"p176_v2b_{g.year}.parquet"
    if p.exists():
        from stock.ricerca.prova_176.insieme import vietati
        Z = pd.read_parquet(p); Z = Z[Z.g == g].copy(); Z.loc[Z.sim.isin(vietati()), "giu"] = -1.0; a = Q.posizioni(Z, Z.V2, N).set_index("sim").lato; b = f[f.linea == "176-notte"].set_index("sim").lato; print("176-notte titoli uguali", int((a.reindex(b.index) == b).sum()), "su", len(b))


if __name__ == "__main__": controllo(sys.argv[2]) if len(sys.argv) > 2 else main()
