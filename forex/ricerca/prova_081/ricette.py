"""Prova 081: le ricette congelate. `PYTHONPATH=. python3 -m forex.ricerca.prova_081.ricette N` calcola la ricetta N dal 2016 a `anni_di_ricerca.FINE` e salva
`serie_ricetta_N.csv` (guadagno netto del conto, un numero per ogni giorno di calendario()), `operazioni_ricetta_N.csv.gz` e `giorni_ricetta_N.csv.gz` (spese e leva di ogni
giorno). I dati arrivano solo da `anni_di_ricerca`. La prima volta ricava dai minuti la tavola dei prezzi (`base.py`, qualche minuto) e la tiene in `dati/p081/`.

Ricetta 1 = BLOCCO MESE + BLOCCO FRA VALUTE. Ricetta 2 = solo blocco mese. Ricetta 3 = solo blocco fra valute, a rischio più alto.

Ogni giorno alle 16:10 di Londra (dieci minuti dopo il cambio di riferimento delle 16:00; le 11:10 di New York, 12:10 nelle settimane in cui le ore legali non coincidono) si decide
con i prezzi fino a un minuto prima e si scambia a mercato.

BLOCCO MESE. Euro, sterlina e franco contro dollaro, un terzo ciascuna. B = andamento dell'indice della borsa americana nel mese, diviso 1% e tagliato a ±1. I giorni si contano sui
giorni lavorativi di Londra; in un giorno di festa a Londra non si cambia niente.
  terzultimo e penultimo giorno del mese:            quota = + B (borsa salita: si comprano le valute europee, si vende il dollaro); B dalla fine del mese prima alla chiusura di ieri
  ultimo giorno del mese e primi cinque del mese dopo: quota = - B (il contrario); l'ultimo giorno B fino alla chiusura di ieri, poi B del mese intero appena finito
  gli altri giorni:                                  zero
  Somma delle tre quote = B per `leva_mese`, ridotta in proporzione quando la volatilità annua del gruppo (metà peso in 40 giorni) passa `CALMA`.
BLOCCO FRA VALUTE. Nove valute principali fra loro (il dollaro non prende direzione): si comprano quelle con il punteggio alto, si vendono quelle con il punteggio basso.
  Punteggio = tre famiglie (fondi + ritorno + fiducia) normalizzate + il modello di solo prezzo. Ogni misura, prima di sommarla, diventa «distanza dalla media delle valute di quel giorno».
  fondi: contro le posizioni nette di gestori e fondi veloci (distanza dalla media di 26 settimane), note dal martedì dopo
  ritorno: contro la distanza dalla media di 60 giorni, di 130 giorni, di tre anni, e contro il movimento proprio di 63 giorni tolto il dollaro
  fiducia: a favore di chi ha avuto sondaggi economici migliori del previsto (somma delle sorprese che si dimezza in 63 giorni)
  modello: una retta con freno su trenta misure di solo prezzo, media di nove versioni, riallenata ogni 1, 3 e 6 mesi sul solo passato dal 2015, che dimentica metà in un anno
  Punteggio diviso per la volatilità, lisciato (metà in 8 giorni), portato al rischio annuo `rischio` con le covarianze dei giorni passati.
Le quote per valuta diventano coppie con `coppie_giuste.scegli`; il conto con tutte le spese è `conto.conto`; somma delle quote mai sopra `TETTO` quando si apre."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from dateutil.easter import easter
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_081.base import tavola
from forex.ricerca.prova_081.conto import conto, operazioni, riassunto
from forex.ricerca.prova_081.coppie_giuste import scegli

QUI = Path(__file__).parent
ORA = "L"                                                              # le 16:10 di Londra
NOVE = "EUR GBP JPY CHF AUD NZD CAD SEK NOK".split()
SETTE = [v for v in NOVE if v not in ("SEK", "NOK")]                 # valute con posizioni dei fondi e con il calendario economico
EUROPA = ["EUR", "GBP", "CHF"]
CAL = ar.calendario()
GG = pd.bdate_range("2013-01-01", ar.FINE)
SONDAGGI = r"PMI|ISM|Confidence|Sentiment|ZEW|Ifo"
CALMA = 0.06                                                           # volatilità annua delle tre valute europee fino alla quale la leva del blocco mese è piena
RICETTE = {1: {"leva_mese": 4.6, "rischio": 0.08}, 2: {"leva_mese": 4.6, "rischio": 0.0}, 3: {"leva_mese": 0.0, "rischio": 0.15}}
TETTO = 4.6                                                            # somma delle quote quando si apre: sotto 5 anche dopo l'arrotondamento alla taglia minima
NOTTI = 15.0                                                           # notti per cui si pensa di tenere una coppia quando si sceglie con quali coppie fare le quote
SOGLIA = 0.03                                                          # le coppie si rifanno solo se la quota di almeno una valuta cambia più di così
MINIMO = 1000.0                                                        # unità della prima valuta: un centesimo di lotto


# ---------------------------------------------------------------- dati, tutti noti prima delle 11:10 di New York
def prezzi(ora=ORA) -> pd.DataFrame:
    t = tavola(f"s{ora}"); return np.log(pd.DataFrame({v: t[v + "USD"] if v + "USD" in t else 1 / t["USD" + v] for v in NOVE}).ffill())


def fresco(nome: str, giorni, massimo: int) -> None:
    """Avvisa (non si ferma) se un dato ha un vuoto più lungo di `massimo` giorni di calendario negli anni calcolati: in quei giorni il segnale si spegne o si dimezza da solo."""
    g = pd.DatetimeIndex(sorted(set(giorni))); g = g[g >= CAL[0] - pd.Timedelta(days=40)]; v = np.diff(np.r_[g.values, np.datetime64(ar.FINE)]).astype("timedelta64[D]").astype(int) if len(g) else np.array([9999])
    for j in np.where(v > massimo)[0]: print(f"avviso: {nome}, nessun dato per {v[j]} giorni dal {g[j].date() if len(g) else CAL[0].date()}", file=sys.stderr)


def ieri(t, limite: int = 15):
    """L'ultimo valore pubblicato entro il giorno di calendario prima."""
    t = t[~t.index.duplicated()].sort_index(); g = GG - pd.Timedelta(days=1); return t.reindex(t.index.union(g)).ffill(limit=limite).reindex(g).set_axis(GG)


def volatilita(p: pd.DataFrame) -> pd.DataFrame: return p.diff().ewm(halflife=30, min_periods=40).std() * np.sqrt(260)


def fra_valute(s: pd.DataFrame) -> pd.DataFrame:
    """Differenza dalla media delle valute nello stesso giorno, divisa per la dispersione, tagliata a 2,5; zero dove la misura manca."""
    return s.sub(s.mean(axis=1), axis=0).div(s.std(axis=1).replace(0, np.nan), axis=0).clip(-2.5, 2.5).reindex(index=GG, columns=NOVE).fillna(0.0)


# ---------------------------------------------------------------- blocco mese
def feste_di_londra(g: pd.DatetimeIndex) -> np.ndarray:
    """Le feste fisse di Londra, note da sempre: Capodanno, venerdì santo, lunedì dell'Angelo, primo e ultimo lunedì di maggio, ultimo lunedì di agosto, Natale e Santo Stefano
    (spostate al primo giorno feriale se cadono di sabato o domenica)."""
    f = set()
    for a in range(g[0].year, g[-1].year + 1):
        p = pd.Timestamp(easter(a)); f |= {p - pd.Timedelta(days=2), p + pd.Timedelta(days=1)}
        for m, primo in ((5, True), (5, False), (8, False)): l = [x for x in pd.date_range(f"{a}-{m:02d}-01", f"{a}-{m:02d}-31") if x.dayofweek == 0]; f.add(l[0] if primo else l[-1])
        for m, ds in ((1, (1,)), (12, (25, 26))):
            for d in ds:
                x = pd.Timestamp(a, m, d)
                while x.dayofweek > 4 or x in f: x += pd.Timedelta(days=1)
                f.add(x)
    return g.isin(list(f))


def posti(londra: bool = True) -> tuple:
    """Giorni che mancano alla fine del mese (0 = ultimo) e numero del giorno nel mese, contando i giorni lavorativi di Londra, dove si fa il cambio di riferimento delle 16:00.
    In un giorno di festa a Londra vale il posto del giorno lavorativo prima: non si cambia niente."""
    g = pd.bdate_range(CAL[0] - pd.Timedelta(days=10), CAL[-1] + pd.Timedelta(days=40)); g = g[~feste_di_londra(g)] if londra else g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]; m = pd.Series(g.to_period("M"), index=g)
    return m.groupby(m).cumcount(ascending=False).reindex(CAL, method="ffill"), (m.groupby(m).cumcount() + 1).reindex(CAL, method="ffill")


def blocco_mese(p: pd.DataFrame, prima: int = 2, dopo: int = 5, scala: float = .01, peso_dollaro: float = 0.0, valute=EUROPA, londra: bool = True) -> pd.DataFrame:
    """p serve solo se peso_dollaro non è zero (variante in cui dopo la fine del mese conta anche il movimento del dollaro)."""
    manca, n = posti(londra); mesi = CAL.to_period("M"); ieri_ = CAL - pd.Timedelta(days=1); lavoro = ~feste_di_londra(CAL) if londra else np.ones(len(CAL), bool)
    c = np.log(ar.indici()["USD"].dropna()); fresco("borsa americana", c.index, 7); fine = c.groupby(c.index.to_period("M")).last(); f = lambda k: fine.reindex(mesi - k).to_numpy(); in_corso = c.reindex(ieri_, method="ffill", tolerance=pd.Timedelta(days=7)).to_numpy() - f(1); chiuso = f(1) - f(2); t = lambda x: np.nan_to_num(np.clip(x / scala, -1, 1))
    dopo_c, dopo_u = -t(chiuso), -t(in_corso)
    if peso_dollaro:
        d = -p[NOVE].mean(axis=1).reindex(CAL); m = (manca == 0).to_numpy() & lavoro; u = pd.Series(d.to_numpy()[m], index=mesi[m]); h = lambda k: u.reindex(mesi - k).to_numpy()
        dopo_c, dopo_u = (1 - peso_dollaro) * dopo_c + peso_dollaro * t(h(1) - h(2)), (1 - peso_dollaro) * dopo_u + peso_dollaro * t(d.to_numpy() - h(1))
    manca, n = manca.to_numpy(), n.to_numpy(); s = np.where((manca >= 1) & (manca <= prima), t(in_corso), np.where(manca == 0, dopo_u, np.where(n <= dopo, dopo_c, 0.0)))
    s = pd.Series(s, index=CAL).where(lavoro).ffill().fillna(0.0).to_numpy(); return pd.DataFrame({v: s / len(valute) for v in valute}, index=CAL).reindex(columns=NOVE).fillna(0.0)


# ---------------------------------------------------------------- blocco famiglie
def fondi() -> pd.DataFrame:
    """Rapporto del martedì, uscito il venerdì (il lunedì nelle settimane di festa): si usa dal martedì dopo. Nei due periodi in cui uscì in ritardo (forex/README.md) dal lunedì dopo il recupero."""
    d = ar.posizioni(); d = d[d.valuta.isin(SETTE)]; fresco("posizioni dei fondi", d.martedi, 17); out = 0
    for a in ("asset_mgr_positions", "lev_money_positions"):
        x = ((d[a + "_long"] - d[a + "_short"]) / d["open_interest_all"]); t = pd.DataFrame({"m": d.martedi, "v": d.valuta, "x": x}).pivot_table(index="m", columns="v", values="x"); q = -(t - t.rolling(26, min_periods=20).mean()) / t.rolling(26, min_periods=20).std()
        noto = pd.Series(q.index + pd.Timedelta(days=7), index=q.index)
        for da, a_, poi in (("2018-12-18", "2019-03-05", "2019-03-11"), ("2023-01-31", "2023-03-14", "2023-03-22")): m = (noto.index >= da) & (noto.index <= a_); noto[m] = np.maximum(noto[m], pd.Timestamp(poi))
        q.index = pd.DatetimeIndex(noto); q = q[~q.index.duplicated(keep="last")]; out = out + fra_valute(q.reindex(q.index.union(GG)).ffill(limit=40).reindex(GG))
    return out


def ritorno(p: pd.DataFrame) -> pd.DataFrame:
    v = volatilita(p); r = p.diff(); dol = -r[NOVE].mean(axis=1); e = dict(halflife=120, min_periods=40); beta = r.mul(dol, axis=0).ewm(**e).mean().div((dol ** 2).ewm(**e).mean(), axis=0)
    b = ar.cambi_bce(); fresco("cambi della Banca centrale europea", b.index, 7); x = pd.DataFrame({c: np.log(b["USD"]) - (np.log(b[c]) if c != "EUR" else 0) for c in NOVE}); lungo = ieri(x - x.rolling(768, min_periods=200).mean())
    return sum(fra_valute(-s) for s in ((p - p.rolling(60).mean()) / v, (p - p.rolling(130).mean()) / v, (r - beta.mul(dol, axis=0)).rolling(63).sum() / v, lungo))


def _numero(x: pd.Series) -> pd.Series:
    s = x.astype(str).str.replace(",", "").str.strip(); m = s.str[-1:].map({"K": 1e3, "M": 1e6, "B": 1e9, "T": 1e12}).fillna(1.0); return pd.to_numeric(s.str.replace(r"[KMBT%<>|]+.*$", "", regex=True), errors="coerce") * m


def fiducia(vita: float = 63) -> pd.DataFrame:
    """Sorpresa = pubblicato meno previsto, diviso per la sorpresa media passata dello stesso dato (almeno sei uscite prima); pesi 3, 2, 1 secondo l'importanza scritta nel calendario."""
    d = ar.calendario_economico(); d = d[d.Event.str.contains(SONDAGGI, regex=True, case=False, na=False) & d.Currency.isin(SETTE)].sort_values("giorno", kind="stable").copy(); fresco("sondaggi economici", d.giorno, 21); d["x"] = _numero(d.Actual) - _numero(d.Forecast); d = d[d.x.notna()]
    d["x"] = (d.x / d.groupby(["Currency", "Event"]).x.transform(lambda s: s.abs().shift(1).expanding(6).mean()).replace(0, np.nan)).clip(-4, 4); d = d[d.x.notna()]
    d["x"] *= d.Impact.str.extract(r"(High|Medium|Low)")[0].map({"High": 3.0, "Medium": 2.0, "Low": 1.0}).fillna(0.0)
    t = d.groupby(["giorno", "Currency"]).x.sum().unstack().reindex(columns=SETTE).reindex(pd.date_range("2007-01-01", ar.FINE)).fillna(0.0); return fra_valute(t.ewm(halflife=vita * 7 / 5).mean().shift(1).reindex(GG))


def misure_di_prezzo(p: pd.DataFrame) -> dict:
    """Trenta misure di solo prezzo per valuta: movimenti passati, distanze dalle medie, dai massimi e dai minimi, parte propria senza dollaro, volatilità e forma dei rendimenti."""
    v, r = volatilita(p), p.diff(); dol = -r[NOVE].mean(axis=1); e = dict(halflife=60, min_periods=40); b = lambda x: r.mul(x, axis=0).ewm(**e).mean().div((x ** 2).ewm(**e).mean(), axis=0); propria = r - b(dol).mul(dol, axis=0)
    F = {f"mosso {k}": (p - p.shift(k)) / v for k in (1, 5, 10, 21, 42, 63, 126, 252)} | {f"media {k}": (p - p.rolling(k).mean()) / v for k in (20, 60, 130, 260)} | {f"propria {k}": propria.rolling(k).sum() / v for k in (21, 63, 126)}
    F |= {"dal massimo": p - p.rolling(250).max(), "dal minimo": p - p.rolling(250).min(), "volatilità": v, "cambio volatilità": np.log(v / v.shift(21)), "forma 60": r.rolling(60).skew(), "forma 250": r.rolling(250).skew(), "giorno migliore": r.rolling(21).max() / v, "giorno peggiore": r.rolling(21).min() / v, "legame col dollaro": b(dol)}
    c = ar.cambi_bce(); x = pd.DataFrame({k: np.log(c["USD"]) - (np.log(c[k]) if k != "EUR" else 0) for k in NOVE}); return F | {f"distanza {a} anni": ieri(x - x.rolling(256 * a, min_periods=200).mean()) for a in (1, 3, 5)}


def modello(p: pd.DataFrame, orizzonti=(5, 10, 21), passi=(1, 3, 6), freno: float = 1.0, meta: float = 1.0) -> pd.DataFrame:
    """Una retta con freno che impara, dalle misure di prezzo normalizzate fra valute, chi salirà più delle altre nei prossimi giorni. Media di nove versioni uguali: tre orizzonti
    (5, 10, 21 giorni) per tre ritmi di riallenamento (ogni 1, 3, 6 mesi, il primo del mese), così nessuna di queste scelte decide da sola. Si allena dal 1° gennaio 2015 sui giorni il cui esito è
    già noto quando si riallena; il peso di un giorno si dimezza ogni `meta` anni. Ogni previsione usa solo il passato; la prima è del 2016."""
    F = misure_di_prezzo(p); A = np.stack([f.sub(f.mean(axis=1), axis=0).div(f.std(axis=1).replace(0, np.nan), axis=0).clip(-3, 3).reindex(index=GG, columns=NOVE).fillna(0.0).to_numpy() for f in F.values()], axis=2); k = A.shape[2]
    i0 = GG.searchsorted(pd.Timestamp("2015-01-01")); tot = pd.DataFrame(0.0, index=GG, columns=NOVE)
    for avanti in orizzonti:
        y = (p.shift(-avanti) - p) / volatilita(p) / np.sqrt(avanti / 260); y = y.sub(y.mean(axis=1), axis=0).clip(-4, 4).reindex(GG).to_numpy()
        for passo in passi:
            out = np.zeros((len(GG), len(NOVE)))
            for t in pd.date_range("2016-01-01", ar.FINE, freq=f"{passo}MS"):
                da, a = GG.searchsorted(t), GG.searchsorted(t + pd.DateOffset(months=passo)); u = slice(i0, da - avanti - 1); peso = np.repeat(0.5 ** ((t - GG[u]).days.to_numpy() / 365 / meta), len(NOVE)); X, b = A[u].reshape(-1, k), y[u].ravel(); ok = np.isfinite(b); X, b, peso = X[ok], b[ok], peso[ok]
                out[da:a] = A[da:a] @ np.linalg.solve((X * peso[:, None]).T @ X + freno * peso.sum() * np.eye(k), (X * peso[:, None]).T @ b)
            tot += fra_valute(pd.DataFrame(out, index=GG, columns=NOVE))
    return fra_valute(tot)


def al_rischio(w: pd.DataFrame, p: pd.DataFrame, rischio: float) -> pd.DataFrame:
    """Scala le quote al rischio annuo chiesto, con le covarianze dei rendimenti giornalieri passati (metà peso in 60 giorni)."""
    r = p.diff().fillna(0.0).reindex(w.index); C = np.stack([r.mul(r[c], axis=0).ewm(halflife=60, min_periods=60).mean().to_numpy() for c in w.columns], axis=2); a = w.to_numpy()
    var = np.einsum("ti,tij,tj->t", a, np.nan_to_num(C), a) * 260; return w.mul(np.nan_to_num(rischio / np.sqrt(np.where(var > 1e-10, var, np.nan))), axis=0)


def blocco_famiglie(p: pd.DataFrame, rischio: float, lisciato: float = 8, pesi=(1, 1, 1), vita: float = 63, impara: float = 1.0, **km) -> pd.DataFrame:
    """impara = quanto pesa il modello accanto alla somma delle tre famiglie (0 = solo famiglie)."""
    p = p.reindex(GG).ffill(); s = sum(k * fra_valute(f) for k, f in zip(pesi, (fondi(), ritorno(p), fiducia(vita))) if k); s = fra_valute(s) if np.ndim(s) else pd.DataFrame(0.0, index=GG, columns=NOVE); s = s + impara * modello(p, **km) if impara else s; w = fra_valute(s) / volatilita(p); w = w.sub(w.mean(axis=1), axis=0).fillna(0.0).ewm(halflife=lisciato).mean()
    return al_rischio(w, p, rischio).clip(-3, 3).reindex(CAL)


# ---------------------------------------------------------------- insieme
def quote(leva_mese: float, rischio: float, ora=ORA, mese: dict | None = None, famiglie: dict | None = None) -> pd.DataFrame:
    p = prezzi(ora); w = pd.DataFrame(0.0, index=CAL, columns=NOVE)
    if leva_mese:
        v = p[EUROPA].mean(axis=1).diff().ewm(halflife=40, min_periods=40).std() * np.sqrt(260); w = w + blocco_mese(p, **(mese or {})).mul((CALMA / v).clip(upper=1.0).reindex(CAL), axis=0) * leva_mese
    if rischio: w = w + blocco_famiglie(p, rischio, **(famiglie or {}))
    return w


def ricetta(n: int, ora=ORA, doppia: bool = False, minimo: float = MINIMO, soglia: float = SOGLIA, ritardo: int = 0, **cambi):
    """ritardo = giorni in più fra la decisione e lo scambio (solo per le prove di resistenza)."""
    q = scegli(quote(**{**RICETTE[n], **cambi}, ora=ora).shift(ritardo).fillna(0.0), tetto=TETTO, minima=soglia, attesa=NOTTI); return conto(q, ora, doppia=doppia, dettagli=True, tetto=TETTO, minimo=minimo)


if __name__ == "__main__":
    n = int(sys.argv[1]); s, d, c = ricetta(n); s.rename("netto").rename_axis("giorno").round(10).to_csv(QUI / f"serie_ricetta_{n}.csv"); o = operazioni(d, c, ORA); o.to_csv(QUI / f"operazioni_ricetta_{n}.csv.gz", index=False)
    d.round(8).to_csv(QUI / f"giorni_ricetta_{n}.csv.gz"); print(pd.Series(riassunto(s)).round(4).to_string()); print("operazioni", len(o), "leva massima all'apertura", round(d.leva_apertura.max(), 2))
