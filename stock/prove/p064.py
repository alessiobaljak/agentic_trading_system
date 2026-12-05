"""Prova 64 — comprare call invece delle azioni: il 90% in buoni del Tesoro e il 10% in call a tre mesi sull'S&P 500, cambiate ogni
mese (`P064_call_sull_indice.md`, regole scritte e committate prima del calcolo; idea I84).

    python -m stock.prove.p064            # SPX e VIX della CBOE, SPY di Yahoo, DTB3 di FRED: tutto in memoria
    python -m stock.prove.p064 --finta    # prova locale del programma con dati finti, senza rete (non è il risultato: non scrive niente)

Nessun prezzo e nessun valore di indice entra nel repository: i file della CBOE si leggono in memoria e tutto quello che viene dal 1°
gennaio 2025 in poi (il periodo chiuso e i giorni dopo) si toglie appena letto: le regole non chiedono i giorni in avanti. I prezzi delle
call non sono veri: sono quelli della formula di Black e Scholes con la volatilità dal VIX (un modello, scritto nelle regole). La forma
dell'esame è quella della prova 59: i contanti al tasso dei buoni del Tesoro, ogni Sharpe, il t, i trimestri e l'asticella oltre i
contanti (`p059.esame_da_sola` ed `esame_miscela`), i due campioni (decide il 2016-2024, si legge il 1994-2015), le tre letture accanto
(`simulatore/confronti.py`). Nel conto: 2 prove (la strategia e la miscela).
"""
from __future__ import annotations

import math
import sys
from collections.abc import Mapping, Sequence
from datetime import UTC, date, datetime, timedelta
from statistics import NormalDist

import numpy as np
import pandas as pd

from stock.prove.p001 import CAPITALE, QUI, carica_serie, salva_serie
from stock.prove.p035 import dd, sr, tot
from stock.prove.p054 import contanti, dtb3, spy
from stock.prove.p059 import esame_da_sola, esame_miscela, esito, indice_cboe, oltre, per_anno, sui_giorni, tabella, taglia
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import confronti

STUDIO = (date(1994, 1, 3), date(2015, 12, 31))       # da leggere con lo stesso esame, non decide
RICERCA = (date(2016, 1, 4), date(2024, 12, 31))      # decide
INIZIO = date(1993, 1, 1)                             # il conto si apre al primo giorno di borsa del 1993 (un anno prima dello studio)
CHIUSO_DAL = date(2025, 1, 1)                         # da qui in poi niente si usa: si toglie appena letto
SIMBOLI = ("SPX", "VIX")
QUOTA = 0.10                                          # il 10% del conto in call a ogni cambio
QUOTA_LETTURA = 0.20                                  # la versione con il 20% in call (da leggere)
GIORNI_SCADENZA = 91                                  # la scadenza: 91 giorni di calendario dopo il cambio
DIVIDENDO = 0.018                                     # q della formula: l'1,8% l'anno, fisso
SCARTO = 0.02                                         # lo scarto intero: il 2% del prezzo della call (metà a ogni compravendita)
MEZZO_SCARTO_MINIMO = 0.05                            # punti dell'SPX per call SPX (vedi AMBIGUITA)
COMMISSIONE = 0.1                                     # punti dell'SPX per call SPX: 10 opzioni XSP a 1 dollaro
GIORNI_ANNO = 365                                     # T della formula = giorni di calendario fino alla scadenza / 365
# Le ambiguità chiuse a sfavore della strategia o nel modo più semplice (vedi AMBIGUITA):
CALENDARIO_COMUNE = True                              # i giorni di borsa: quelli con la chiusura dello SPX e del VIX
QUANTITA_AL_PREZZO_DEL_MODELLO = True                 # n = 10% del conto / prezzo del modello; scarto e commissioni in più
COSTI_A_OGNI_LATO = True                              # mezzo scarto e commissione a ogni acquisto e a ogni vendita
LASCIA_SCADERE_SENZA_RICAVO = True                    # una call che vale meno dei costi della vendita non si vende
QUASI_ZERO = 0.10                                     # «quasi a zero»: venduta a meno del 10% del prezzo pagato (da leggere)
ANNI_A_PARTE = (("il 2020", date(2020, 1, 1), date(2020, 12, 31)), ("il 2022", date(2022, 1, 1), date(2022, 12, 31)))
NOME, NOME_MISCELA = "P064_call_indice", "P064_miscela"
RISULTATI = QUI / "P064_risultati.md"
N = NormalDist()
AMBIGUITA = [
    ("* **I giorni di borsa** sono quelli con la chiusura dello SPX **e** del VIX della CBOE (`CALENDARIO_COMUNE = True`): un giorno che "
     "c'è in un solo file esce (non si inventa una chiusura; il rendimento del giorno dopo copre i due giorni). I giorni tolti sono "
     "contati sotto. **Il giorno del cambio** è il primo giorno di questo calendario in ogni mese."),
    ("* **Il conto è uno solo**, dal primo giorno di borsa del 1993 (si apre con la prima call) al 31 dicembre 2024; i due campioni sono "
     "pezzi dei suoi rendimenti. Il primo giorno di un campione la call è già in mano (comprata il mese prima, fuori dal campione) e il "
     "cambio di quel giorno (il 4 gennaio 2016, il 3 gennaio 1994) si paga dentro il campione; l'ultimo giorno nessuna vendita forzata."),
    ("* **T** = i giorni di calendario fino alla scadenza diviso 365 (`GIORNI_ANNO`); alla compravendita la call nuova ha T = 91/365. "
     "**r** è il DTB3 del giorno diviso 100; se FRED non ha quel giorno (le feste dei titoli di Stato con la borsa aperta), l'ultimo "
     "valore prima (i giorni contati sotto). I contanti rendono invece il DTB3 del giorno prima /360 (`p054.contanti`, `METODO.md`)."),
    ("* **Quante call**: al cambio si vende prima la call vecchia; il valore del conto è allora tutto in contanti, e se ne mette il 10% "
     "in call al prezzo del modello: n = 10% del conto / prezzo (`QUANTITA_AL_PREZZO_DEL_MODELLO = True`). Lo scarto e le commissioni "
     "dell'acquisto si pagano dai contanti in più: le call sono un po' più del 10% del conto dopo i costi, e i costi si contano su un "
     "numero di call un po' più alto (la lettura più cara)."),
    ("* **I costi**: «a ogni compravendita» vuol dire a ogni acquisto **e** a ogni vendita (`COSTI_A_OGNI_LATO = True`, la lettura più "
     "cara): per ogni call SPX max(0,05; 1% del prezzo) punti di mezzo scarto più 0,1 punti di commissione. Il minimo di 0,05 punti è "
     "per call SPX, nei punti dell'SPX come il prezzo della formula (lo stesso minimo della prova 59: mezzo tick di 0,01 su ognuna delle "
     "10 opzioni XSP). Con i costi doppi tutto raddoppia, anche il minimo. I costi si tolgono dal conto alla chiusura del cambio."),
    ("* **La call che vale zero**: si vende al prezzo del modello meno i costi; se quel ricavo non è positivo nessuno la compra: non si "
     "vende, si lascia scadere (ricavo zero, nessun costo; `LASCIA_SCADERE_SENZA_RICAVO = True`) e la call nuova si compra lo stesso per "
     "il 10% del conto, come le regole. Questi sono «i mesi con la call a zero»; accanto le call vendute a meno del 10% del prezzo "
     "pagato (`QUASI_ZERO`). Se una call arrivasse alla scadenza senza un cambio (un mese intero senza giorni nel calendario) ci si "
     "ferma: il calendario è sbagliato."),
    ("* **Tenere lo SPY** è lo SPY rettificato di Yahoo (con i dividendi, che chi tiene le call non riceve) con i prezzi presi sui giorni "
     "del calendario; i giorni senza il suo rendimento escono dal confronto (contati sotto)."),
    ("* **Oltre i contanti** come la prova 59 (`p059.esame_da_sola` ed `esame_miscela`): ogni Sharpe, il t, i trimestri e l'asticella "
     "sui rendimenti meno i contanti dello stesso giorno; le serie salvate restano i rendimenti con i costi e con i contanti. I trimestri "
     "sono le finestre di `METODO.md` dal 2016 (dal 1994 per lo studio). **La miscela nuova** è 3/4 la miscela della prova 25 e 1/4 la "
     "strategia con i costi, ogni giorno, sui giorni in comune."),
    ("* **«Quanto è costata l'assicurazione»**, per campione, con un conto di 100'000 dollari alla chiusura prima del primo giorno: i "
     "premi pagati (la call in mano all'inizio al suo valore di quella chiusura, più ogni call comprata nel campione, al prezzo del "
     "modello) meno il valore recuperato (ogni call venduta nel campione al prezzo del modello, zero se lasciata scadere, più la call in "
     "mano alla fine al valore dell'ultima chiusura); gli scarti e le commissioni a parte; gli interessi dei contanti sono il resto. "
     "Anno per anno le stesse somme come parte del conto di ogni cambio."),
    ("* **Il 2020 e il 2022** sono gli anni di calendario; **la versione con il 20% in call** è la stessa regola con il 20% al posto del "
     "10%, con i costi e con i costi doppi (da leggere). **Il 1994-2015** ha lo stesso esame con le stesse funzioni (l'asticella con lo "
     "stesso conto delle serie); l'esame della miscela non si può fare (la miscela della prova 25 parte nel novembre 2016)."),
]


# --- la formula e i costi (senza rete) --------------------------------------------------------------------------------------------------
def prezzo_call(s: float, k: float, sigma: float, t: float, r: float, q: float = DIVIDENDO) -> float:
    """Black e Scholes europea con il dividendo continuo q: S·e^(−qT)·Φ(d1) − K·e^(−rT)·Φ(d2), d1 = (ln(S/K) + (r − q + σ²/2)T) / σ√T.
    `t` in anni; a scadenza (t ≤ 0) il valore intrinseco."""
    if t <= 0:
        return max(s - k, 0.0)
    v = sigma * math.sqrt(t)
    d1 = (math.log(s / k) + (r - q) * t + v * v / 2) / v
    return s * math.exp(-q * t) * N.cdf(d1) - k * math.exp(-r * t) * N.cdf(d1 - v)


def costo_per_call(prezzo: float, fattore: float = 1.0) -> float:
    """Il costo di una compravendita (un acquisto o una vendita) di una call SPX, in punti: mezzo scarto max(0,05; 1% del prezzo) più
    0,1 di commissione; con `fattore` 2 tutto raddoppia, con 0 niente costi."""
    lato = 1.0 if COSTI_A_OGNI_LATO else 0.5
    return fattore * lato * (max(MEZZO_SCARTO_MINIMO, SCARTO / 2 * prezzo) + COMMISSIONE)


def primi_del_mese(calendario: Sequence[date]) -> list[date]:
    """Il primo giorno del calendario in ogni mese: i giorni del cambio."""
    visti, out = set(), []
    for g in sorted(calendario):
        if (g.year, g.month) not in visti:
            visti.add((g.year, g.month))
            out.append(g)
    return out


def tasso_del_giorno(tassi: pd.Series, calendario: Sequence[date]) -> tuple[pd.Series, list[date]]:
    """r della formula per ogni giorno del calendario: il DTB3 del giorno diviso 100, o l'ultimo prima se quel giorno manca (i giorni
    presi prima si restituiscono)."""
    t = tassi.dropna().sort_index()
    date_t = list(t.index)
    out, presi_prima, j = {}, [], 0
    for g in sorted(calendario):
        while j < len(date_t) and date_t[j] <= g:
            j += 1
        if j == 0:
            raise ValueError(f"nessun DTB3 fino al {g}")
        out[g] = float(t.iloc[j - 1]) / 100
        if date_t[j - 1] != g:
            presi_prima.append(g)
    return pd.Series(out), presi_prima


# --- il conto (senza rete) --------------------------------------------------------------------------------------------------------------
def simula(spx: pd.Series, vix: pd.Series, r: pd.Series, cassa: pd.Series, quota: float = QUOTA, fattore: float = 1.0) -> dict:
    """Il conto giorno per giorno sul calendario di `spx` (lo stesso di `vix` e `r`; `cassa` il rendimento dei contanti dal secondo
    giorno). Il primo giorno di ogni mese, alla chiusura: si vende la call che si ha al prezzo del modello meno i costi, poi si compra una
    call a soldi (K = la chiusura dell'SPX) con scadenza 91 giorni dopo per `quota` del conto. Ogni giorno la call vale il prezzo di
    Black e Scholes della chiusura; i contanti rendono `cassa`. Restituisce il valore del conto, le sue due parti, i rendimenti (dal
    secondo giorno) e una riga per cambio (le somme in unità del conto, che parte da 1)."""
    cal = list(spx.index)
    giorni_cambio = set(primi_del_mese(cal))
    a_s, a_v, a_r = (x.reindex(cal).to_numpy(float) for x in (spx, vix, r))
    a_c = cassa.reindex(cal[1:]).to_numpy(float)
    if np.isnan(a_s).any() or np.isnan(a_v).any() or np.isnan(a_r).any() or np.isnan(a_c).any():
        raise ValueError("SPX, VIX, tasso o contanti mancanti in qualche giorno del calendario")
    soldi, n, k, scadenza, pagata = 1.0, 0.0, 0.0, None, float("nan")
    valore, in_call, in_contanti, righe = {}, {}, {}, []
    for i, g in enumerate(cal):
        s, sigma, rr = float(a_s[i]), float(a_v[i]) / 100, float(a_r[i])
        if i > 0:
            soldi *= 1 + float(a_c[i - 1])
        if n and g > scadenza:
            raise ValueError(f"la call con scadenza {scadenza} è scaduta senza un cambio ({g}): manca un mese nel calendario")
        p = prezzo_call(s, k, sigma, (scadenza - g).days / GIORNI_ANNO, rr) if n else 0.0
        if g not in giorni_cambio:
            valore[g], in_call[g], in_contanti[g] = soldi + n * p, n * p, soldi
            continue
        v_prima = soldi + n * p
        netto = p - costo_per_call(p, fattore)
        venduta = bool(n) and (netto > 0 or not LASCIA_SCADERE_SENZA_RICAVO)
        if venduta:
            soldi += n * netto
        nuova = prezzo_call(s, s, sigma, GIORNI_SCADENZA / GIORNI_ANNO, rr)
        c_nuova = costo_per_call(nuova, fattore)
        n_nuova = quota * soldi / (nuova if QUANTITA_AL_PREZZO_DEL_MODELLO else nuova + c_nuova)
        soldi -= n_nuova * (nuova + c_nuova)
        righe.append({"giorno": g, "sigma": sigma, "r": rr, "v_prima": v_prima, "n_venduta": n, "prezzo_venduta": p if n else np.nan,
                      "pagata_allora": pagata, "venduta": venduta, "lasciata_scadere": bool(n) and not venduta,
                      "recuperato": n * p if venduta else 0.0, "pagato": n_nuova * nuova,
                      "costi": (n * (p - netto) if venduta else 0.0) + n_nuova * c_nuova, "n": n_nuova, "prezzo": nuova,
                      "prezzo_su_spx": nuova / s, "scadenza": g + timedelta(days=GIORNI_SCADENZA)})
        n, k, scadenza, pagata = n_nuova, s, g + timedelta(days=GIORNI_SCADENZA), nuova
        valore[g], in_call[g], in_contanti[g] = soldi + n * nuova, n * nuova, soldi
    v = pd.Series(valore)
    return {"valore": v, "call": pd.Series(in_call), "contanti": pd.Series(in_contanti), "rendimenti": v.pct_change().iloc[1:],
            "cambi": pd.DataFrame(righe, columns=["giorno", "sigma", "r", "v_prima", "n_venduta", "prezzo_venduta", "pagata_allora",
                                                  "venduta", "lasciata_scadere", "recuperato", "pagato", "costi", "n", "prezzo",
                                                  "prezzo_su_spx", "scadenza"])}


def assicurazione(sim: Mapping, dal: date, al: date) -> dict:
    """Quanto è costata l'«assicurazione» in un campione, in dollari di un conto di 100'000 alla chiusura prima del primo giorno: i premi
    pagati (la call in mano all'inizio, al suo valore, più le call comprate) meno il valore recuperato (le call vendute, più la call in
    mano alla fine); gli scarti e le commissioni a parte; gli interessi dei contanti sono il resto della differenza del conto."""
    v, call, t = sim["valore"], sim["call"], sim["cambi"]
    giorni = [g for g in v.index if dal <= g <= al]
    prima = max(g for g in v.index if g < giorni[0])
    dentro = t[(t["giorno"] >= giorni[0]) & (t["giorno"] <= giorni[-1])]
    scala = CAPITALE / float(v.loc[prima])
    pagato = (float(call.loc[prima]) + float(dentro["pagato"].sum())) * scala
    recuperato = (float(dentro["recuperato"].sum()) + float(call.loc[giorni[-1]])) * scala
    costi = float(dentro["costi"].sum()) * scala
    fine = float(v.loc[giorni[-1]]) * scala
    venduti = dentro[dentro["venduta"]]
    return {"pagato": pagato, "recuperato": recuperato, "netto": pagato - recuperato, "costi": costi, "fine": fine,
            "interessi": fine - CAPITALE + (pagato - recuperato) + costi, "cambi": len(dentro),
            "lasciate_scadere": int(dentro["lasciata_scadere"].sum()),
            "quasi_zero": int((venduti["prezzo_venduta"] < QUASI_ZERO * venduti["pagata_allora"]).sum()),
            "in_perdita": int((venduti["prezzo_venduta"] < venduti["pagata_allora"]).sum()), "vendute": len(venduti)}


# --- i dati (con e senza rete) ----------------------------------------------------------------------------------------------------------
def storia(x: pd.Series) -> pd.Series:
    """Dal 1993 al 2024: dal 1° gennaio 2025 in poi niente si usa (si toglie appena letto)."""
    x = x.sort_index()
    return x[(x.index >= INIZIO) & (x.index < CHIUSO_DAL)]


def calendario(spx: pd.Series, vix: pd.Series) -> tuple[list[date], list[date], list[date]]:
    """I giorni di borsa (con `CALENDARIO_COMUNE` quelli dei due file; se no quelli dello SPX), i giorni del solo SPX e del solo VIX."""
    a, b = set(spx.index), set(vix.index)
    return sorted(a & b) if CALENDARIO_COMUNE else sorted(a), sorted(a - b), sorted(b - a)


def fermata(cosa: str, e: Exception) -> SystemExit:
    return SystemExit(f"prova 64 fermata: {cosa} non è disponibile ({type(e).__name__}: {str(e)[:150]}). L'esame non si fa senza: "
                      "rilanciare il lavoro quando la fonte risponde.")


def tassi_dei_buoni() -> tuple[pd.Series, str]:
    """Il DTB3 di FRED; senza FRED, o se non copre dal 1993 alla fine del 2024, ci si ferma (i contanti e la formula non si fanno a
    zero)."""
    try:
        t = dtb3()
        if t.empty or t.index.min() > INIZIO or t.index.max() < RICERCA[1] - timedelta(days=10):
            raise ValueError(f"il DTB3 non copre il 1993-2024 (dal {t.index.min() if not t.empty else '—'} al "
                             f"{t.index.max() if not t.empty else '—'})")
    except Exception as e:                              # qualsiasi errore della rete o del file: ci si ferma
        raise fermata("il tasso dei buoni del Tesoro (DTB3 di FRED)", e) from e
    return t, f"DTB3 di FRED dal {t.index.min()} al {t.index.max()}"


def indici() -> dict[str, pd.Series]:
    """SPX e VIX della CBOE, con il periodo chiuso tolto appena letti; senza uno dei due, o se non coprono il 1993-2024, ci si ferma."""
    out = {}
    for s in SIMBOLI:
        try:
            x = indice_cboe(s)
            if x.empty or x.index.min() > INIZIO or x.index.max() < RICERCA[1] - timedelta(days=10):
                raise ValueError(f"il file non copre il 1993-2024 (dal {x.index.min() if not x.empty else '—'} al "
                                 f"{x.index.max() if not x.empty else '—'})")
        except Exception as e:                          # noqa: BLE001
            raise fermata(f"il file {s} della CBOE", e) from e
        out[s] = storia(x)
    return out


def spy_storia() -> pd.Series:
    try:
        x = spy("1993-01-01", RICERCA[1].isoformat())
        x = x[x.index <= RICERCA[1]]
        if x.empty or x.index.min() > STUDIO[0] or x.index.max() < RICERCA[1] - timedelta(days=10):
            raise ValueError("lo SPY di Yahoo non copre il 1994-2024")
    except Exception as e:                              # noqa: BLE001
        raise fermata("lo SPY di Yahoo", e) from e
    return x


def dati_finti(seme: int = 64) -> dict:
    """Dati finti per la prova locale (`--finta`), senza rete: giorni feriali senza qualche festa, l'SPX a caso, il VIX che torna alla
    media, un giorno che manca solo nel VIX e uno solo nell'SPX (il primo del mese: il cambio va al giorno dopo), anni dopo il 2024 (che
    si tolgono), lo SPY e il DTB3 al 2% fisso."""
    rng = np.random.default_rng(seme)
    borsa = [d.date() for d in pd.bdate_range("1990-01-02", "2026-11-30") if (d.month, d.day) not in {(1, 1), (7, 4), (12, 25)}]
    n = len(borsa)
    spx = pd.Series(330 * np.exp(np.cumsum(rng.normal(0.0003, 0.011, n))), index=borsa)
    x = np.zeros(n)
    for i in range(1, n):
        x[i] = 0.97 * x[i - 1] + rng.normal(0, 0.07)
    vix = pd.Series(np.clip(18 * np.exp(x), 9, 80), index=borsa)
    sp = (spx / 10) * np.exp(np.arange(n) * 0.018 / 252)
    return {"indici": {"SPX": spx.drop(date(2003, 2, 3)), "VIX": vix.drop(date(2017, 5, 10))}, "spy": sp[sp.index >= date(1993, 1, 29)],
            "tassi": pd.Series(2.0, index=[d.date() for d in pd.bdate_range("1985-01-02", "2026-12-31")])}


# --- il calcolo -------------------------------------------------------------------------------------------------------------------------
def calcola(ind: Mapping[str, pd.Series], spy_ch: pd.Series, tassi: pd.Series) -> dict:
    """Il conto dal 1993 al 2024 (con i costi, i costi doppi, senza costi; con il 20% in call), lo SPY sugli stessi giorni, i contanti
    e i due campioni."""
    spx, vix = storia(ind["SPX"]), storia(ind["VIX"])
    cal, solo_spx, solo_vix = calendario(spx, vix)
    spx = spx.reindex(cal)
    vix = vix.reindex(cal) if CALENDARIO_COMUNE else vix.reindex(sorted(set(vix.index) | set(cal))).ffill().reindex(cal)
    r, r_prima = tasso_del_giorno(tassi, cal)
    cassa = contanti(cal, tassi)
    varianti = {nome: simula(spx, vix, r, cassa, QUOTA, f) for nome, f in (("costi", 1.0), ("costi doppi", 2.0), ("senza costi", 0.0))}
    venti = {nome: simula(spx, vix, r, cassa, QUOTA_LETTURA, f) for nome, f in (("costi", 1.0), ("costi doppi", 2.0))}
    spy_r, senza_spy = sui_giorni(spy_ch, cal)
    tab = varianti["costi"]["cambi"]
    camp = {}
    for nome, (dal, al) in (("ricerca", RICERCA), ("studio", STUDIO)):
        camp[nome] = {"serie": {k: taglia(v["rendimenti"], dal, al) for k, v in varianti.items()},
                      "venti": {k: taglia(v["rendimenti"], dal, al) for k, v in venti.items()},
                      "spy": taglia(spy_r, dal, al), "cassa": taglia(cassa, dal, al),
                      "cambi": tab[(tab["giorno"] >= dal) & (tab["giorno"] <= al)],
                      "assicurazione": assicurazione(varianti["costi"], dal, al)}

    def dentro(x):
        return [g for g in x if STUDIO[0] <= g <= RICERCA[1]]
    return {"campioni": camp, "cal": cal, "varianti": varianti, "venti": venti, "spy": spy_r, "cassa": cassa,
            "solo_spx": dentro(solo_spx), "solo_vix": dentro(solo_vix), "senza_spy": dentro(senza_spy), "r_prima": dentro(r_prima)}


# --- i testi ----------------------------------------------------------------------------------------------------------------------------
def elenco(x: Sequence[date], quanti: int = 10) -> str:
    if not x:
        return "nessuno"
    return ", ".join(map(str, x[:quanti])) + (f" e altri {len(x) - quanti}" if len(x) > quanti else "") + f" ({len(x)})"


def dollari(x: float) -> str:
    return f"{x:,.0f}".replace(",", "'")


def righe_cambi(c: dict, nome: str) -> str:
    t = c["cambi"]
    if t.empty:
        return f"* {nome}: nessun cambio."
    return (f"* **{nome}**: {len(t)} cambi; σ in media {t['sigma'].mean():.1%}; la call a soldi a 91 giorni costa in media "
            f"{t['prezzo_su_spx'].mean():.2%} dell'SPX (da {t['prezzo_su_spx'].min():.2%} a {t['prezzo_su_spx'].max():.2%}); **costi medi "
            f"per cambio (vendita e acquisto) {(t['costi'] / t['v_prima']).mean():.3%} del conto** (con i costi doppi il doppio).")


def righe_assicurazione(c: dict, nome: str) -> str:
    a = c["assicurazione"]
    fine_spy = CAPITALE * (1 + tot(c["spy"]))
    return (f"* **{nome}**, con 100'000 dollari all'inizio: premi pagati {dollari(a['pagato'])} dollari, valore recuperato "
            f"{dollari(a['recuperato'])}: **l'assicurazione è costata {dollari(a['netto'])} dollari** (premi meno recuperato, ai prezzi del "
            f"modello); scarti e commissioni {dollari(a['costi'])}; interessi dei contanti {dollari(a['interessi'])}. Il conto finisce a "
            f"{dollari(a['fine'])} dollari, tenere lo SPY a {dollari(fine_spy)}. **I mesi con la call a zero** (lasciata scadere, il "
            f"ricavo non copre i costi): {a['lasciate_scadere']} su {a['cambi']} cambi; vendute a meno del {QUASI_ZERO:.0%} del prezzo "
            f"pagato: {a['quasi_zero']}; vendute sotto il prezzo pagato: {a['in_perdita']} su {a['vendute']}.")


def tabella_anni(camp: Mapping[str, dict]) -> list[str]:
    righe = ["| Anno | Cambi | Premi pagati (del conto) | Valore recuperato | Premi meno recuperato | Scarti e commissioni | La strategia "
             "con i costi | Tenere lo SPY | Contanti |", "|---|---|---|---|---|---|---|---|---|"]
    for nome in ("studio", "ricerca"):
        c = camp[nome]
        t = c["cambi"]
        anno_t = pd.Series([g.year for g in t["giorno"]], index=t.index)
        con, sp, cassa = per_anno(c["serie"]["costi"]), per_anno(c["spy"]), per_anno(c["cassa"])
        for y in con.index:
            x = t[anno_t == y]
            pa, rec, co = ((x[col] / x["v_prima"]).sum() for col in ("pagato", "recuperato", "costi"))
            righe.append(f"| {y} | {len(x)} | {pa:.2%} | {rec:.2%} | {pa - rec:+.2%} | {co:.2%} | {con[y]:+.1%} | "
                         f"{sp.get(y, float('nan')):+.1%} | {cassa.get(y, 0.0):+.1%} |")
    return righe


def righe_venti(c: dict, tassi: pd.Series) -> str:
    v, s = c["venti"], c["serie"]
    return (f"* **La versione con il 20% in call**: Sharpe oltre i contanti con i costi {sr(oltre_i_contanti(v['costi'], tassi)):.2f} "
            f"(costi doppi {sr(oltre_i_contanti(v['costi doppi'], tassi)):.2f}; con il 10% {sr(oltre_i_contanti(s['costi'], tassi)):.2f}; "
            f"lo SPY {sr(oltre_i_contanti(c['spy'], tassi)):.2f}); guadagno totale {tot(v['costi']):+.1%} (con il 10% "
            f"{tot(s['costi']):+.1%}, lo SPY {tot(c['spy']):+.1%}); perdita massima {dd(v['costi']):.1%} (con il 10% {dd(s['costi']):.1%}, "
            f"lo SPY {dd(c['spy']):.1%}).")


def righe_a_parte(c: dict) -> list[str]:
    s, v, sp = c["serie"]["costi"], c["venti"]["costi"], c["spy"]
    righe = []
    for nome, dal, al in ANNI_A_PARTE:
        a, b, q = taglia(s, dal, al), taglia(v, dal, al), taglia(sp, dal, al)
        righe.append(f"* **{nome}**: la strategia con i costi {tot(a):+.1%} (perdita massima {dd(a):.1%}), con il 20% in call {tot(b):+.1%} "
                     f"(perdita massima {dd(b):.1%}), tenere lo SPY {tot(q):+.1%} (perdita massima {dd(q):.1%}), i contanti "
                     f"{tot(taglia(c['cassa'], dal, al)):+.1%}.")
    return righe


def testo_risultati(c: dict, e_ric: dict, e_stu: dict, mi: dict, tutte: Mapping[str, pd.Series], tassi: pd.Series,
                    fonte_tassi: str) -> list[str]:
    ric, stu = c["campioni"]["ricerca"], c["campioni"]["studio"]
    gc = ric["serie"]["costi"]
    return ["# Prova 64 — risultati", "",
            f"Calcolato da `python -m stock.prove.p064` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
            f"`P064_call_sull_indice.md` (committate prima). SPX e VIX della CBOE, SPY rettificato di Yahoo, {fonte_tassi} (i contanti: "
            f"il valore del giorno prima, /360 per giorno di calendario; la formula: il valore del giorno). **I prezzi delle call sono del "
            f"modello** (Black e Scholes con σ = VIX/100, q = {DIVIDENDO:.1%}), non prezzi veri. Periodo che decide dal {gc.index.min()} "
            f"al {gc.index.max()}; da leggere dal {stu['serie']['costi'].index.min()} al {stu['serie']['costi'].index.max()}. **Ogni "
            f"Sharpe, il t, i trimestri e l'asticella sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto dell'asticella: "
            f"{len(tutte)} serie, tutte oltre i contanti.", "",
            "**Le ambiguità chiuse così** (scelte nel programma prima della prima esecuzione):", "", *AMBIGUITA, "",
            "## I dati e i cambi", "",
            f"* Giorni di borsa (SPX e VIX) dal 1994 al 2024: {sum(STUDIO[0] <= g <= RICERCA[1] for g in c['cal'])}. Giorni con il solo "
            f"SPX (fuori): {elenco(c['solo_spx'])}; con il solo VIX (fuori): {elenco(c['solo_vix'])}. Giorni senza il rendimento dello SPY "
            f"di Yahoo (fuori dal confronto): {elenco(c['senza_spy'])}. Giorni con il DTB3 della formula preso da un giorno prima: "
            f"{len(c['r_prima'])}.",
            righe_cambi(ric, "2016-2024"), righe_cambi(stu, "1994-2015"), "",
            "## L'esame da sola", "", *tabella(ric, e_ric, "2016-2024 (decide)", True), "",
            *confronti.righe(e_ric["go"]["costi"], e_ric["spy_o"]), "",
            *tabella(stu, e_stu, "1994-2015 (si legge)", False), "",
            *confronti.righe(e_stu["go"]["costi"], e_stu["spy_o"]), "",
            "## Per entrare nella miscela (2016-2024)", "",
            f"Giorni in comune con la miscela della prova 25 dal {mi['comuni'].min()} al {mi['comuni'].max()} ({len(mi['comuni'])}), tutto "
            f"oltre i contanti: Sharpe della parte {mi['sr_parte']:.2f}, con i costi doppi {mi['sr_parte2']:.2f}; correlazione con la "
            f"miscela **{mi['corr']:.2f}** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **{mi['sr_nuova']:.2f}** contro "
            f"{mi['sr_miscela']:.2f} della miscela e {mi['sr_spy']:.2f} del tenere lo SPY; **t dello Sharpe della parte {mi['t_parte']:.2f}, "
            f"senza marzo 2020 {mi['t_senza']:.2f}** (soglia 1,3 tutti e due); **miscela nuova più alta nel {mi['vinte']:.0%} dei "
            f"campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: {esito(mi['entra'])}**", "",
            "## Da leggere accanto (non cambiano l'esito)", "",
            "Quanto è costata l'«assicurazione» (premi pagati meno valore recuperato) e i mesi con la call a zero:", "",
            righe_assicurazione(ric, "2016-2024"), righe_assicurazione(stu, "1994-2015"), "",
            "Anno per anno (le somme sui cambi dell'anno, come parte del conto di ogni cambio; la strategia, lo SPY e i contanti composti):",
            "", *tabella_anni(c["campioni"]), "",
            *righe_a_parte(ric), "",
            righe_venti(ric, tassi).replace("**La versione", "**2016-2024, la versione"),
            righe_venti(stu, tassi).replace("**La versione", "**1994-2015, la versione"), "",
            "## Esito", "",
            f"* **Da sola (2016-2024): {esito(e_ric['passa'])}.** Il 1994-2015 con lo stesso esame (da leggere): {esito(e_stu['passa'])}.",
            f"* **Per entrare nella miscela (2016-2024): {esito(mi['entra'])}.**", "",
            ("Se passa uno dei due esami: revisore separato, e prima di tutto i prezzi veri delle opzioni (Alpaca dal 2024) per misurare "
             "quanto il modello sbaglia; il periodo chiuso una volta (la famiglia «comprare opzioni» non l'ha mai usato). Nel conto: 2 prove "
             "(la strategia e la miscela).")]


# --- il programma -----------------------------------------------------------------------------------------------------------------------
def main(finta: bool = False):
    if finta:
        f = dati_finti()
        tassi, fonte_tassi = f["tassi"], "DTB3 finto al 2% fisso"
        ind, prezzi = {s: storia(x) for s, x in f["indici"].items()}, f["spy"][f["spy"].index <= RICERCA[1]]
    else:
        tassi, fonte_tassi = tassi_dei_buoni()                 # prima FRED, poi la CBOE, poi Yahoo: senza uno ci si ferma
        ind = indici()
        prezzi = spy_storia()
    c = calcola(ind, prezzi, tassi)
    ric, stu = c["campioni"]["ricerca"], c["campioni"]["studio"]
    gc = ric["serie"]["costi"]

    prima = {k: v for k, v in carica_serie().items() if not k.startswith("P064_")}
    miscela = prima["P025_miscela"]
    comuni = miscela.index.intersection(gc.index)
    nuove = {NOME: gc, NOME_MISCELA: 0.75 * miscela.loc[comuni] + 0.25 * gc.loc[comuni]}
    if finta:                                                  # nella prova locale niente si scrive: le due serie in memoria
        tutte = {**prima, **nuove}
    else:
        for k, v in nuove.items():
            salva_serie(k, v)
        salvate = carica_serie()
        tutte = {k: salvate[k] for k in [*prima, *nuove]}
    tutte_o = oltre(tutte, tassi)
    e_ric = esame_da_sola(ric["serie"], ric["spy"], tutte_o, tassi, date(2016, 1, 1), CHIUSO_DAL)
    e_stu = esame_da_sola(stu["serie"], stu["spy"], tutte_o, tassi, date(1994, 1, 1), date(2016, 1, 1))
    mi = esame_miscela(gc, ric["serie"]["costi doppi"], miscela, ric["spy"], tassi)
    corto = [
        (f"2016-2024: Sharpe oltre i contanti {sr(e_ric['go']['costi']):.2f} contro {sr(e_ric['spy_o']):.2f} dello SPY; corretto "
         f"{e_ric['ast']['sharpe_corretto']:.2f}; costi doppi {sr(e_ric['go']['costi doppi']):.2f}; trimestri {e_ric['quota']:.0%} → "
         f"{esito(e_ric['passa'])}"),
        (f"1994-2015 (da leggere): Sharpe {sr(e_stu['go']['costi']):.2f} contro {sr(e_stu['spy_o']):.2f}; corretto "
         f"{e_stu['ast']['sharpe_corretto']:.2f}; trimestri {e_stu['quota']:.0%} → {esito(e_stu['passa'])}"),
        (f"miscela: corr {mi['corr']:.2f}, nuova {mi['sr_nuova']:.2f} contro {mi['sr_miscela']:.2f}, t {mi['t_parte']:.2f}/"
         f"{mi['t_senza']:.2f}, campionamenti {mi['vinte']:.0%} → {esito(mi['entra'])}")]
    if finta:
        a = ric["assicurazione"]
        print(f"PROVA LOCALE con dati finti, senza rete (FRED, CBOE e Yahoo non interrogati; {fonte_tassi}): non è il risultato, nessun "
              f"file scritto.")
        print(f"cambi 2016-2024: {len(ric['cambi'])}; costi medi per cambio {(ric['cambi']['costi'] / ric['cambi']['v_prima']).mean():.3%} "
              f"del conto; assicurazione {dollari(a['netto'])} dollari su 100'000; giorni con il solo SPX {len(c['solo_spx'])}, con il solo "
              f"VIX {len(c['solo_vix'])}")
        print("\n".join(corto))
        return
    RISULTATI.write_text("\n".join(testo_risultati(c, e_ric, e_stu, mi, tutte, tassi, fonte_tassi)) + "\n")
    print("\n".join(corto + [f"risultati in {RISULTATI.name}"]))


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)
