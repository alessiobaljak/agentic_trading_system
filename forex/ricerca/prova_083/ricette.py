"""Prova 83, ricette congelate. Un file solo: legge i dati solo con anni_di_ricerca e le spese solo con spese.

    PYTHONPATH=. python3 -m forex.ricerca.prova_083.ricette N      calcola la ricetta N dal 2016 ad anni_di_ricerca.FINE e scrive serie_ricetta_N.csv e operazioni_ricetta_N.csv.gz

Valute contro dollaro, in due panieri, ognuno tutto nello stesso verso. Cinque motivi, ognuno con il suo segnale (positivo = comprare le valute, negativo = comprare dollaro).
Paniere delle SEI (corona svedese e norvegese, zloty, rand, peso messicano, dollaro di Singapore), somma di A, B e C:
  A. DOPO LA FEDERAL RESERVE. Dalle 9:00 di New York del giorno di scambio dopo una riunione programmata, per sette giorni di scambio, si compra dollaro (-2). Nel resto del tempo si sta dalla
     parte opposta con una quota piccola (+2 x 0,27: sette giorni contro i venticinque e mezzo che restano fra due riunioni, cosi' in media sul dollaro non si scommette).
  B. SORPRESE DI CRESCITA FUORI DAGLI STATI UNITI (x 0,35). Ogni dato di crescita (niente prezzi, niente tassi) conta uscito meno previsto, diviso per la deviazione delle sue sorprese passate, per
     l'importanza scritta nel calendario (1, 0,5, 0,25). Si sommano con quattro memorie (20, 40, 60, 90 giorni), in media. Il peso raddoppia se il prezzo degli ultimi 10-120 giorni e'
     d'accordo su tutti gli orizzonti, va a zero se e' contrario su tutti.
  C. GESTORI CONTRO FONDI A LEVA (x 0,35, solo ricetta 3). Dal rapporto settimanale americano: i gestori che si spostano verso le valute rischiose mentre i fondi a leva fanno il contrario.
Paniere dell'EUROPA (corona danese, svedese e norvegese, zloty), somma di D ed E; z = guadagno della borsa americana dalla fine del mese prima alla chiusura della sera prima, diviso 3,5%, fra -2 e 2:
  D. COPERTURE DI FINE MESE (+1,5 z). Dalle 9:00 del quartultimo giorno di scambio del mese alle 9:00 dell'ultimo.
  E. RITORNO (-1 x z, ricette 1 e 3). Dalle 9:00 dell'ultimo giorno del mese alle 9:00 del sesto giorno del mese dopo, con z ricalcolato all'entrata.
Ricetta 1: A, B, D, E. Ricetta 2: A, B, D. Ricetta 3: tutti e cinque, con un terzo di rischio in piu'.
Quote: dentro un paniere ogni valuta pesa in proporzione inversa alla sua volatilita', di piu' se nel verso scelto l'interesse netto e' migliore; il paniere intero e' portato a una volatilita' di 0,15
l'anno (0,20 nella ricetta 3) per ogni unita' di segnale, con la covarianza passata. I due panieri si sommano; somma dei pesi voluti al massimo 4,7 volte il conto, mai oltre 5 quando si apre o si aumenta.
Quando si decide: alle 9:00 di New York, con dati noti la sera prima, all'entrata e all'uscita dei motivi A, D ed E (date note dal calendario) e, fra l'una e l'altra, ogni 5 giorni di scambio, mai a meno
di 3 giorni dalla prossima entrata o uscita. Un peso si cambia solo se la differenza supera un quarto. Una posizione si chiude comunque dopo 126 giorni di scambio; se il motivo c'e' ancora si riapre.
Ordini a mercato a multipli di 1.000 dollari, nessuna protezione. Il conto parte vuoto e compra alla prima decisione. Se manca il prezzo fra le 9:00 e le 9:05 non si entra e si riprova il giorno dopo (mai a
meno di 3 giorni dalla prossima decisione); per uscire vale il primo prezzo dopo le 9:00.
Niente si impara dai rendimenti: non c'e' niente da riallenare. Le spese: differenza intera a chi compra e scarto a ogni ordine, per 3 sul rand di giovedi' (alle 15:00 di Pretoria decide la sua banca
centrale); interessi di ogni notte; il guadagno sta nella seconda valuta finche' si chiude e si converte al cambio della sera (o dell'uscita)."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar, spese

QUI, NY, CONTO = Path(__file__).parent, "America/New_York", 10_000.0
PAESI = "USDSEK USDNOK USDPLN USDZAR USDMXN USDSGD".split()
EUROPA = "USDDKK USDSEK USDNOK USDPLN".split()
BASE = dict(coppie=PAESI, paniere=PAESI, europa=EUROPA, fed=2.0, fuori=0.27, sorprese=0.35, conferma=1.0, fondi=0.0, coperture=0.0, ritorno=0.0, ritorno_a=(-1, 6), rischio=0.15, tetto=4.7, interessi=2.0, memorie=(20, 40, 60, 90), tendenze=(10, 20, 40, 60, 120),
            settimane=(2, 4, 8, 13), dopo=(1, 8), finestra=(-4, -1), unita=0.035, fascia=0.25, ora=9, ogni=5, minimo=3, massimo=126, lotto=1000)
TRE, TUTTE = ["USDSEK", "USDNOK", "USDSGD"], PAESI + ["USDDKK"]
RICETTE = {1: {**BASE, "coppie": TUTTE, "coperture": 1.5, "ritorno": 1.0},
           2: {**BASE, "coppie": TUTTE, "coperture": 1.5},
           3: {**BASE, "coppie": TUTTE, "coperture": 1.5, "ritorno": 1.0, "fondi": 0.35, "rischio": 0.2}}


def lavorativi(a="2006-01-02") -> pd.DatetimeIndex:
    """I giorni di scambio; oltre la fine dei dati servono solo a contare (il calendario si conosce)."""
    g = pd.bdate_range(a, ar.FINE + pd.Timedelta(days=40)); return g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]


def prezzi(coppia: str, ora: int) -> pd.DataFrame:
    """Per ogni giorno di scambio (17:00-17:00 di New York): chiusura, minuti presenti, primo prezzo fra ora:00 e ora:05 (entrata) e primo prezzo da ora:00 in poi (uscita), con l'istante."""
    pezzi = []
    for a in ar.STORIA:
        d = ar.minuti(coppia, [a]); t = d.index.tz_localize("UTC").tz_convert(NY).tz_localize(None); g = (t + pd.Timedelta(hours=7)).normalize(); m = t.hour * 60 + t.minute; x = pd.DataFrame({"g": g, "t": d.index, "m": m, "o": d.o.to_numpy(), "c": d.c.to_numpy()}); x = x[x.g.dt.dayofweek < 5]
        q = x.groupby("g"); f = x[(x.m >= ora * 60) & (x.m < 16 * 60 + 55)].groupby("g").first(); e = pd.DataFrame({"c": q.c.last(), "n": q.size()}); e["pu"], e["tu"], e["mu"] = f.o, f.t, f.m; pezzi.append(e)
    p = pd.concat(pezzi); p = p[~p.index.duplicated() & (p.index <= ar.FINE)]; p["entra"] = p.mu <= ora * 60 + 5; return p


def _num(s):
    m = s.astype(str).str.replace(",", "").str.strip().str.extract(r"^(-?\d+\.?\d*)\s*([KMBT%]?)")
    return pd.to_numeric(m[0], errors="coerce") * m[1].map({"K": 1e3, "M": 1e6, "B": 1e9, "T": 1e12}).fillna(1)


def sorprese(g: pd.DatetimeIndex, memorie) -> pd.Series:
    """Segnale B del giorno d, con i dati usciti fino a d-1: media su quattro memorie, tenuta fra -2,5 e 2,5."""
    c = ar.calendario_economico(); c["a"], c["f"] = _num(c.Actual), _num(c.Forecast); c = c[c.a.notna() & c.f.notna() & (c.Currency != "USD")].sort_values("giorno", kind="stable")
    E = c.Event.str; prezzo = E.contains("CPI|PPI|Price|Inflation|Earnings|Wage|Hourly|HPI|Deflator|RPI", case=False); disocc = E.contains("Unemployment|Jobless|Claimant|Claims|Insolvenc|Delinquen", case=False)
    tasso = E.contains("Rate Statement|Official|Funds Rate|Refinancing|Interest|Auction|Bank Rate|Cash Rate|Overnight|Repo", case=False) & ~E.contains("Unemployment", case=False)
    c["s"] = (c.a - c.f) * np.where(disocc, -1, 1); sd = c.groupby(["Currency", "Event"]).s.transform(lambda x: x.expanding(8).std().shift(1)); k = (sd > 0) & ~prezzo & ~tasso
    peso = c.Impact.map({"High Impact Expected": 1.0, "Medium Impact Expected": .5, "Low Impact Expected": .25}).fillna(0.0); z = ((c.s / sd).clip(-3, 3) * peso)[k].groupby(c.giorno[k]).sum()
    gg = g[g >= "2007-01-01"]; i = gg.searchsorted(z.index); z, i = z[i < len(gg)], i[i < len(gg)]; d = pd.Series(z.to_numpy(), gg[i]).groupby(level=0).sum().reindex(gg).fillna(0.0)
    norma = lambda s: (s / s.rolling(750, min_periods=200).std()).clip(-2.5, 2.5); return norma(sum(norma(d.ewm(halflife=h).sum()) for h in memorie)).shift(1).reindex(g).fillna(0.0)


def dopo_fed(g: pd.DatetimeIndex, dopo) -> pd.Series:
    """Segnale A: -1 dal giorno k+dopo[0] (entrata) al giorno k+dopo[1] (uscita, escluso), k = giorno della decisione. Le date sono pubbliche da mesi."""
    u = ar.riunioni(); k = g.searchsorted(pd.DatetimeIndex(sorted(u[u.banca == "FED"].data))); s = pd.Series(0.0, g)
    for i in k: s.iloc[i + dopo[0]:i + dopo[1]] = -1.0
    return s


def fondi(g: pd.DatetimeIndex, settimane) -> pd.Series:
    """Segnale C: quanto i gestori (asset managers) si sono spostati nelle ultime settimane verso le valute rischiose (australiano, neozelandese, canadese, peso) e via da yen e franco, meno la stessa
    cosa per i fondi a leva. Il rapporto del martedi' esce il venerdi' sera: si usa dal martedi' dopo; i rapporti usciti in ritardo (README) solo da quando c'erano tutti."""
    q, out = ar.posizioni(), []
    for tipo, segno in (("asset_mgr", 1.0), ("lev_money", -1.0)):
        x = ((q[f"{tipo}_positions_long"] - q[f"{tipo}_positions_short"]) / q.open_interest_all).to_frame("x").assign(v=q.valuta, d=q.martedi).pivot_table(index="d", columns="v", values="x"); r = x[["AUD", "NZD", "CAD", "MXN"]].mean(axis=1) - x[["JPY", "CHF"]].mean(axis=1)
        for k in settimane: y = r - r.shift(k); out.append(segno * (y / y.expanding(20).std()).clip(-2.5, 2.5))
    s = sum(out) / len(out); d = pd.Series(s.index, s.index) + pd.Timedelta(days=7)
    for a, b, quando in (("2018-12-18", "2019-03-05", "2019-03-12"), ("2023-01-31", "2023-03-14", "2023-03-28")): d[(d.index >= a) & (d.index <= b)] = pd.Timestamp(quando)
    s = (s / s.expanding(20).std()).clip(-2.5, 2.5); s.index = pd.DatetimeIndex(d); s = s[~s.index.duplicated(keep="last")]; return s.reindex(g, method="ffill", limit=12).fillna(0.0)


def dal_fondo(g: pd.DatetimeIndex) -> tuple:
    """Giorno di scambio del mese contato dall'inizio (1, 2, ...) e dalla fine (-1 = ultimo): si conosce dal calendario."""
    q = pd.Series(1, g).groupby([g.year, g.month]); da = q.cumsum().to_numpy(); return da, da - q.transform("sum").to_numpy() - 1


def borsa_del_mese(g: pd.DatetimeIndex, da_, a_, unita: float) -> pd.Series:
    """Segnali D ed E: guadagno della borsa americana dalla fine del mese prima alla chiusura della sera prima dell'entrata, diviso per 'unita' e tenuto fra -2 e 2. Vale dal giorno da_ (-4 = quartultimo del
    mese, -1 = ultimo) al giorno a_ escluso (negativo = contato dalla fine dello stesso mese, positivo = giorno del mese dopo); zero nel resto. Un solo valore per mese, fissato all'entrata."""
    u = np.log(ar.indici().USD.dropna()); u = u[~u.index.duplicated()].reindex(g, method="ffill", limit=5).to_numpy(); da, fi = dal_fondo(g); s = np.zeros(len(g))
    for i in np.flatnonzero(fi == da_):
        k, fine = i - int(da[i]), i - da_ + (a_ if a_ < 0 else a_ - 1)
        if k >= 0 and np.isfinite(u[i - 1] - u[k]): s[i:fine] = np.clip((u[i - 1] - u[k]) / unita, -2, 2)
    return pd.Series(s, g)


def decisioni(g: pd.DatetimeIndex, C: dict) -> np.ndarray:
    """Giorni in cui si decide: l'entrata e l'uscita dei motivi A e D (date note dal calendario) e, fra l'una e l'altra, ogni C['ogni'] giorni di scambio, mai a meno di C['minimo'] giorni dalla prossima entrata o uscita."""
    a, fi = dopo_fed(g, C["dopo"]).to_numpy(), dal_fondo(g)[1]; da = dal_fondo(g)[0]; b = ((fi >= C["finestra"][0]) & (fi < C["finestra"][1])) * bool(C["coperture"]); d = ((fi >= C["ritorno_a"][0]) | (da < C["ritorno_a"][1])) * bool(C["ritorno"])
    salto = np.append([False], (a[1:] != a[:-1]) * bool(C["fed"]) | (b[1:] != b[:-1]) | (d[1:] != d[:-1])); prossimo = np.full(len(g), 10 ** 6); k = 10 ** 6
    for i in range(len(g) - 1, -1, -1): prossimo[i] = k; k = 1 if salto[i] else k + 1
    si = np.zeros(len(g), bool); da = 10 ** 6
    for i in range(len(g)):
        da += 1
        if salto[i] or (da >= C["ogni"] and prossimo[i] >= C["minimo"]): si[i] = True; da = 0
    return si


def pesi(C: dict, D: dict, g: pd.DatetimeIndex):
    """Peso voluto di ogni coppia (frazione del conto, positivo = comprata la coppia cioe' il dollaro) e i due segnali (positivi = comprare le valute). Il giorno d usa solo chiusure fino a d-1."""
    cop, uno = C["coppie"], C["paniere"]; c = pd.DataFrame({p: D[p].c.where(D[p].n >= 60) for p in cop}).reindex(g).ffill(); r = np.log(c).diff().clip(-.15, .15); v = np.sqrt((r ** 2).ewm(span=60, min_periods=20).mean()).clip(lower=.0008)
    u = (-r[uno] / v[uno].shift(1)).mean(axis=1); u = u / u.rolling(250, min_periods=60).std(); accordo = (sum(np.sign(u.rolling(k).sum()) for k in C["tendenze"]).fillna(0) / len(C["tendenze"])).shift(1).fillna(0); v = v.shift(1)
    B = sorprese(g, C["memorie"]) if C["sorprese"] else pd.Series(0.0, g); B = B * (1 + C["conferma"] * np.sign(B) * accordo); fed = dopo_fed(g, C["dopo"])
    s = C["fed"] * (fed + C["fuori"] * (fed == 0)) + C["sorprese"] * B + (C["fondi"] * fondi(g, C["settimane"]) if C["fondi"] else 0.0); s2 = None
    if C["coperture"] or C["ritorno"]: s2 = C["coperture"] * borsa_del_mese(g, *C["finestra"], C["unita"]) - C["ritorno"] * borsa_del_mese(g, *C["ritorno_a"], C["unita"])
    t = spese.tassi(); t = t[t.index <= ar.FINE].reindex(g, method="ffill"); cov = np.eye(len(cop)) * 1e-4; a = 2 / 91; R = r.fillna(0).to_numpy(); COV = np.zeros((len(g), len(cop), len(cop)))
    for i in range(1, len(g)): cov = (1 - a) * cov + a * np.outer(R[i - 1], R[i - 1]); COV[i] = cov                            # covarianza dei rendimenti fino a ieri

    def gamba(quali: list, x: pd.Series) -> pd.DataFrame:
        """Un paniere nello stesso verso: peso inverso alla volatilita', corretto per l'interesse netto l'anno nel verso scelto; grandezza = segnale x rischio / volatilita' del paniere."""
        b = pd.DataFrame(0.0, g, cop); verso = -np.sign(x)
        for p in quali:
            m = max(spese.MARGINE.get(p[:3], spese.MARGINE_BASE), spese.MARGINE.get(p[3:], spese.MARGINE_BASE)); netto = verso * (t[p[:3]] - t[p[3:]]) - m; b[p] = (1 + C["interessi"] * (netto / (v[p] * 16.12)).fillna(0)).clip(0, 2) / v[p]
        b = b.div(b.sum(axis=1), axis=0).fillna(0.0); bb = b.to_numpy(); S = np.sqrt(np.einsum("ij,ijk,ik->i", bb, COV, bb)) * 16.12; return b.mul((-x * C["rischio"] / np.maximum(S, .02)).clip(-C["tetto"], C["tetto"]), axis=0)
    W = gamba(uno, s) + (gamba(C["europa"], s2) if s2 is not None else 0.0); W = W.mul((C["tetto"] / W.abs().sum(axis=1)).clip(upper=1).fillna(1.0), axis=0)
    return W.where(pd.Series(decisioni(g, C), g), np.nan).ffill().fillna(0.0), s


def conto(C: dict, D: dict, differenza=1.0, dettaglio=False):
    """Conto in dollari giorno per giorno: unita' fisse fra un ordine e l'altro, posizioni valutate alle 17:00 di New York, tutte le spese."""
    cop = C["coppie"]; g = lavorativi(); W, _ = pesi(C, D, g); si = pd.Series(decisioni(g, C), g); g = g[(g >= "2016-01-01") & (g <= ar.FINE)]; W = W.reindex(g).to_numpy(); n = len(cop)
    si = si.reindex(g).to_numpy(); manca = np.full(len(g), 10 ** 6); k = 10 ** 6                                                   # si = giorni in cui si decide; manca = giorni di scambio alla prossima decisione
    for i in range(len(g) - 1, -1, -1): manca[i] = k; k = 1 if si[i] else k + 1
    A = {k: np.column_stack([D[p][k].reindex(g).to_numpy() for p in cop]) for k in ("c", "pu", "entra", "tu")}; ch = pd.DataFrame(A["c"]).ffill().to_numpy(); istanti = [pd.DatetimeIndex(D[p].tu.reindex(g)) for p in cop]; base = pd.DatetimeIndex(g + pd.Timedelta(hours=14)).tz_localize("UTC")
    sp = np.empty((len(g), n)); sc = np.array([spese.scarto(p) for p in cop])
    for j, p in enumerate(cop): forte = np.asarray((p == "USDZAR") & (g.dayofweek == 3)); tt = istanti[j].tz_localize("UTC"); tt = tt.where(~tt.isna(), base); sp[:, j] = spese.differenza(p, tt, forte); sp[:, j] = (sp[:, j] - spese.RICARICO) * differenza + spese.RICARICO
    forteM = np.column_stack([np.where((p == "USDZAR") & (g.dayofweek == 3), 3.0, 1.0) for p in cop]); nl = np.column_stack([spese.notte(p, g, 1) for p in cop]); ns = np.column_stack([spese.notte(p, g, -1) for p in cop])
    eq = CONTO; un = np.zeros(n); pm = np.ones(n); serie = np.zeros(len(g)); ops = []; aperte = [None] * n; eta = np.zeros(n, int); meta = np.zeros(n); lev = np.zeros(len(g)); leva_ordini = np.zeros(len(g)); tot = np.zeros((len(g), 4)); perc = np.zeros((len(g), n)); unita = np.zeros((len(g), n))
    for i in range(len(g)):
        e0 = eq; pg = np.zeros(n); pu = A["pu"][i]; ok = np.isfinite(pu); entra = A["entra"][i] == True; nu = un.copy(); prima = ch[i - 1] if i else ch[0]                                     # noqa: E712
        for j in range(n):                                                                                                      # che cosa si vuole alle 9:00 (le coppie hanno il dollaro davanti: una unita' = un dollaro)
            v, o = W[i, j], un[j] / eq; eta[j] = eta[j] + 1 if un[j] else 0
            if si[i]: meta[j] = np.round(v * eq / C["lotto"]) * C["lotto"] if (v == 0 or abs(v - o) > C["fascia"] * max(abs(v), abs(o))) else un[j]                                          # si decide solo nei giorni di decisione, a multipli del lotto minimo
            m = 0.0 if eta[j] >= C["massimo"] else meta[j]                                                                      # dopo sei mesi si chiude; se il motivo c'e' ancora si riapre il giorno dopo
            if not ok[j] or m == un[j]: continue
            if not entra[j]:                                                                                                    # senza prezzo nei primi 5 minuti si puo' solo uscire o ridurre, al primo prezzo dopo; l'entrata si riprova il giorno dopo
                if un[j] == 0 or (np.sign(m) == np.sign(un[j]) and abs(m) > abs(un[j])): continue
                if np.sign(m) == -np.sign(un[j]): m = 0.0
            if m and np.sign(m) != np.sign(un[j]) and manca[i] < C["minimo"]: m = 0.0                                           # non si apre a meno di tre giorni dalla prossima decisione
            nu[j] = m
        tiene = np.where(np.sign(nu) == np.sign(un), np.minimum(np.abs(nu), np.abs(un)), 0.0); cresce = np.abs(nu) - tiene                                                                     # parte che resta e parte nuova di ogni posizione
        if cresce.sum() > 0 and np.abs(nu).sum() > 5 * eq: nu = np.trunc(np.sign(nu) * (tiene + cresce * max(0.0, 5 * eq - tiene.sum()) / cresce.sum()) / C["lotto"]) * C["lotto"]                                                     # quando si apre o si aumenta, mai oltre 5 volte il conto
        meta = np.where((nu != un) & (np.sign(nu) == np.sign(meta)), nu, meta)                                                  # se il tetto ha ridotto l'ordine ci si ferma li'
        for j in range(n):
            x0, x1, du = prima[j], ch[i, j], nu[j] - un[j]; utile = 0.0
            if du:
                prezzo = pu[j] * (1 + (sp[i, j] if du > 0 else 0)) * (1 + np.sign(du) * sc[j] * forteM[i, j]); costo = du * (pu[j] - prezzo) / pu[j]                                              # chi compra paga la differenza intera, tutti lo scarto
                if un[j]:
                    utile = un[j] * pm[j] * (1 / x0 - 1 / pu[j]); o = aperte[j]; o["usd"] += utile
                    if nu[j] == 0 or np.sign(nu[j]) != np.sign(un[j]): eta[j] = 0; o["fuori"] = istanti[j][i]; o["spese"] += costo * abs(un[j] / du); ops.append(o); aperte[j] = None
                if nu[j]:
                    if aperte[j] is None: pm[j] = pu[j]; aperte[j] = dict(coppia=cop[j], lato=int(np.sign(nu[j])), dentro=istanti[j][i], conto=eq, peso=nu[j] / eq, usd=0.0, spese=costo * abs(nu[j] / du), interessi=0.0, ordini=1)
                    else: pm[j] = (un[j] * pm[j] + du * pu[j]) / nu[j] if abs(nu[j]) > abs(un[j]) else pm[j]; aperte[j]["spese"] += costo; aperte[j]["ordini"] += 1
                    y = nu[j] * pm[j] * (1 / pu[j] - 1 / x1); utile += y; aperte[j]["usd"] += y
                tot[i, 1] += costo; pg[j] = costo; un[j] = nu[j]
            elif un[j]: utile = un[j] * pm[j] * (1 / x0 - 1 / x1); aperte[j]["usd"] += utile                                       # il guadagno sta nella seconda valuta finche' si chiude: si converte al cambio della sera
            tot[i, 0] += utile; pg[j] += utile
            if un[j]: q = abs(un[j]) * (nl[i, j] if un[j] > 0 else ns[i, j]); pg[j] += q; tot[i, 2 if q > 0 else 3] += q; aperte[j]["interessi"] += q
        if cresce.sum() > 0 and tiene.sum() <= 5 * e0: leva_ordini[i] = np.abs(un).sum() / e0
        eq += pg.sum(); serie[i] = eq / e0 - 1; lev[i] = np.abs(un).sum() / eq; perc[i] = pg / e0; tot[i] /= e0; unita[i] = un / e0
    assert leva_ordini.max() <= 5.001
    for j in range(n):
        if aperte[j]: aperte[j]["fuori"] = pd.NaT; ops.append(aperte[j])
    s = pd.Series(serie, g); cal = ar.calendario(); assert cal.equals(s.index); ops = pd.DataFrame(ops)
    return (s, ops, pd.DataFrame(tot, g, ["prezzo", "spese", "incassati", "pagati"]), pd.DataFrame(perc, g, cop), pd.Series(lev, g), pd.DataFrame(unita, g, cop)) if dettaglio else s


if __name__ == "__main__":
    N = int(sys.argv[1]); C = RICETTE[N]; D = {p: prezzi(p, C["ora"]) for p in C["coppie"]}; s, ops, tot, perc, lev, seg = conto(C, D, dettaglio=True)
    s.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_ricetta_{N}.csv"); o = ops.copy(); o["lordo"], o["costo"], o["interesse"] = o.usd / o.conto, o.spese / o.conto, o.interessi / o.conto; o["netto"] = o.lordo + o.costo + o.interesse
    o[["coppia", "lato", "dentro", "fuori", "peso", "ordini", "lordo", "costo", "interesse", "netto"]].to_csv(QUI / f"operazioni_ricetta_{N}.csv.gz", index=False); a = (1 + s).groupby(s.index.year).prod() - 1
    print(f"ricetta {N}: dal {s.index[0].date()} al {s.index[-1].date()}; anni", {int(k): round(v * 100, 1) for k, v in a.items()}, "operazioni", len(o))
