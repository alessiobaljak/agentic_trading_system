"""Prova 59 — vendere opzioni sull'indice con la perdita limitata: il «condor» mensile sull'S&P 500 della CBOE (CNDR), con i costi
stimati da un modello fissato prima (`P059_condor_sull_indice.md`, regole scritte e committate prima del calcolo; idea I62).

    python -m stock.prove.p059            # CNDR, PUT, WPUT, BXM, SPX e VIX della CBOE, SPY di Yahoo, DTB3 di FRED: tutto in memoria
    python -m stock.prove.p059 --finta    # prova locale del programma con dati finti, senza rete (non è il risultato: non scrive niente)

Nessun prezzo e nessun valore di indice entra nel repository: i file della CBOE si leggono in memoria e il periodo chiuso (dal 1° gennaio
2025 al 30 settembre 2026) si toglie appena letti (resta solo la chiusura del 30 settembre 2026, partenza dei giorni in avanti, come la
prova 54). È la prima prova con lo Sharpe dell'esame contato **oltre i contanti** (`METODO.md`, sezione 4): ogni Sharpe, il t, i
trimestri e l'asticella si calcolano sui rendimenti meno i contanti dello stesso giorno (`riesame_contanti.oltre_i_contanti`); le serie
salvate restano i rendimenti con i costi. Nel conto: 2 prove (la strategia e la miscela).
"""
from __future__ import annotations

import bisect
import io
import math
import sys
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from statistics import NormalDist

import numpy as np
import pandas as pd

from stock.prove.p001 import CAPITALE, QUI, carica_serie, salva_serie
from stock.prove.p032 import campionamento, t_di
from stock.prove.p035 import dd, sr, tot
from stock.prove.p054 import contanti, dtb3, spy, trimestri
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import asticella, confronti, conto_crypto

STUDIO = (date(1994, 1, 3), date(2015, 12, 31))       # gli anni degli studi: si leggono con lo stesso esame, non decidono
RICERCA = (date(2016, 1, 4), date(2024, 12, 31))      # decide
INIZIO = date(1993, 1, 1)                             # il pezzo di storia letto (il VIX parte nel 1990: i cambi dal 1993)
CHIUSO_DAL, CHIUSO_AL = date(2025, 1, 1), date(2026, 9, 30)
AVANTI_DAL = date(2026, 10, 1)
CBOE = "https://cdn.cboe.com/api/global/us_indices/daily_prices/{simbolo}_History.csv"
SIMBOLI = ("CNDR", "PUT", "WPUT", "BXM", "SPX", "VIX")
LORDI = ("PUT", "WPUT", "BXM")
VENDUTE, ALI = 0.20, 0.05                             # i delta del regolamento: put −0,20 e −0,05, call 0,20 e 0,05
SCARTO, SCARTO_MINIMO = 0.05, 0.10                    # lo scarto fra domanda e offerta: il 5% del prezzo, almeno 0,10 punti
COMMISSIONI = 0.4                                     # 4 opzioni XSP a 1 dollaro: 0,4 punti dell'S&P 500 per condor da 10 × W
VOLTE = 10                                            # il conto vale dieci volte la perdita massima W
MOLTIPLICATORE, XSP = 100, 10                         # 100 dollari per punto; un'opzione XSP vale un decimo di una SPX
CAMBIO_NEI_BUCHI = True                               # vedi AMBIGUITA: un terzo venerdì che manca solo nel file del CNDR
FINESTRE_A_PARTE = (("febbraio 2018", date(2018, 2, 1), date(2018, 2, 28)), ("marzo 2020", date(2020, 3, 1), date(2020, 3, 31)),
                    ("il 2022", date(2022, 1, 1), date(2022, 12, 31)))
RISULTATI = QUI / "P059_risultati.md"
N = NormalDist()
AMBIGUITA = [
    ("* **I giorni di borsa** sono quelli del file del CNDR, come le regole. **Il giorno del cambio** è il terzo venerdì del mese; se nel "
     "file non c'è, il giorno del file prima (lo stesso della settimana). **Un terzo venerdì che manca nel file del CNDR ma c'è nel file "
     "dello SPX** (un buco del file, non una festa; il 16 ottobre 2020) resta il giorno del cambio, come il regolamento della CBOE "
     "(`CAMBIO_NEI_BUCHI = True`, ambiguità chiusa dalla sessione principale il 1° dicembre 2026 prima del calcolo, scritta nelle "
     "regole): le chiusure sono quelle del giorno del file prima e il costo si toglie dal primo rendimento del file dopo, che comprende "
     "il venerdì. I cambi toccati, e perché, sono elencati sotto."),
    ("* **Le chiusure del giorno di borsa prima**: S è la chiusura dello SPX e σ quella del VIX divisa 100 del giorno del file del CNDR "
     "prima del giorno del cambio. Se il file dello SPX o del VIX non ha quel giorno, si prende la sua ultima chiusura prima (contate "
     "sotto)."),
    ("* **T** = i giorni di calendario dal giorno del cambio al giorno del cambio del mese dopo, diviso 365. Per l'ultimo cambio di un "
     "pezzo (dicembre 2024, prima del periodo chiuso; l'ultimo dei giorni in avanti) il cambio dopo non è nei giorni letti: si usa il "
     "terzo venerdì del mese dopo dal calendario, senza controllare le feste (per il dicembre 2024 il 17 gennaio 2025: solo la data, "
     "nessun valore del periodo chiuso)."),
    ("* **I prezzi d'esercizio** sono quelli del delta esatto, senza arrotondarli al passo delle opzioni (formula chiusa: d1 = "
     "Φ⁻¹(1 − 0,20) e Φ⁻¹(1 − 0,05) per le put, Φ⁻¹(0,20) e Φ⁻¹(0,05) per le call; K = S·exp(−d1·σ√T + σ²T/2)). Con una sola σ l'ala "
     "delle call è sempre la più larga: W è quella."),
    ("* **Il costo** si toglie dal rendimento del giorno del cambio, (r − costo), come parte del valore del conto alla chiusura prima; "
     "con i costi doppi, (r − 2 × costo). Il primo giorno di un campione la posizione è già aperta: il cambio del mese prima non si paga "
     "(come la prova 54); l'ultimo giorno nessuna chiusura forzata."),
    ("* **Tenere lo SPY** è lo SPY rettificato di Yahoo con i prezzi presi sui giorni del file del CNDR (ogni rendimento sullo stesso "
     "intervallo di quello della strategia); i giorni senza prezzo dello SPY escono (contati sotto)."),
    ("* **Oltre i contanti**: ogni serie passa da `oltre_i_contanti` sul suo calendario, così com'entra nel conto (il primo giorno di ogni "
     "serie resta com'è, come la funzione). Per l'esame della miscela le serie (la miscela, la parte, la miscela nuova e lo SPY) si "
     "prendono sui giorni in comune e poi oltre i contanti: così la miscela nuova oltre i contanti è esattamente 3/4 e 1/4 delle due, "
     "come nei campionamenti; il t dello Sharpe della parte è su tutto il 2016-2024, come le prove prima. I trimestri sono quelli di "
     "`p054.trimestri` (le finestre di `METODO.md`) sulla serie oltre i contanti. Le "
     "correlazioni restano sui rendimenti (le regole contano oltre i contanti solo Sharpe, t, asticella e trimestri)."),
    ("* **La miscela nuova** è 3/4 la miscela della prova 25 e 1/4 la strategia con i costi, ogni giorno, sui giorni in comune, come le "
     "prove prima; i giorni della miscela che mancano nel file del CNDR restano fuori."),
    ("* **«Lo Sharpe senza costi e con i contanti a zero (come le prove prima della 54)»** si legge come due righe: lo Sharpe senza "
     "costi oltre i contanti, e lo Sharpe con i contanti a zero nel conto dello Sharpe, cioè sui rendimenti grezzi (con l'interesse dei "
     "buoni del Tesoro che è dentro l'indice: toglierlo si può solo con il DTB3, e sarebbe lo Sharpe dell'esame), con i costi, senza "
     "costi e con i costi doppi; per lo SPY lo Sharpe grezzo."),
    ("* **«La parte del premio»**: il premio è l'incasso netto del condor nello stesso modello (le due opzioni vendute meno le due ali, "
     "prezzi di Black), come parte del conto (diviso 10 × W); i costi e il premio di un anno sono le somme sui cambi pagati nell'anno. "
     "Accanto il guadagno dell'anno senza costi e con i costi e i contanti."),
    ("* **I condor XSP**: un condor XSP vuole un conto di 10 × W × 100 / 10 dollari; servirebbero 100'000 dollari diviso quel conto, "
     "media (e minimo e massimo) sui cambi del campione, con il capitale fisso di 100'000."),
    ("* **PUT, WPUT e BXM lordi** (senza costi): i rendimenti sui giorni del file del CNDR, dal primo giorno dopo l'ultimo buco del loro "
     "file più lungo di 10 giorni di calendario (il PUT ha solo qualche punto sparso prima del 2007: fuori); accanto il CNDR senza costi "
     "sugli stessi giorni."),
    ("* **Il 1994-2015 con lo stesso esame**: le stesse quattro condizioni con le stesse funzioni, l'asticella con lo stesso conto delle "
     "serie (del 2016-2024), i trimestri dalle finestre che avanzano dal 1994. L'esame della miscela non si può fare (la miscela della "
     "prova 25 parte nel novembre 2016)."),
    ("* **Il mese peggiore** è il mese di calendario con il guadagno composto più basso, con i costi. Febbraio 2018, marzo 2020 e il 2022 "
     "sono i mesi e l'anno di calendario. **La prova 52** è la sua serie salvata (`P052_svxy`, con i suoi costi e i contanti a zero), sui "
     "giorni in comune, con lo Sharpe oltre i contanti per tutte e due."),
    ("* **I giorni in avanti** partono dal rendimento del 1° ottobre 2026 (dalla chiusura del CNDR del 30 settembre, l'unico valore del "
     "periodo chiuso usato), con i costi dei cambi di ottobre e novembre; lo SPY di Yahoo e i contanti sugli stessi giorni."),
]


# --- il calendario dei cambi (senza rete) ---------------------------------------------------------------------------------------------
def terzo_venerdi(anno: int, mese: int) -> date:
    d = date(anno, mese, 1)
    return d + timedelta(days=(4 - d.weekday()) % 7 + 14)


def mese_dopo(d: date) -> tuple[int, int]:
    return (d.year + 1, 1) if d.month == 12 else (d.year, d.month + 1)


@dataclass(frozen=True)
class Cambio:
    giorno: date        # il giorno del cambio (da qui si contano i giorni fino al cambio dopo)
    prima: date         # il giorno del file del CNDR prima: le chiusure dello SPX e del VIX
    paga: date          # il giorno del file del CNDR dal cui rendimento si toglie il costo
    spostato: str       # "" il terzo venerdì; "festa" o "buco del file" se il terzo venerdì non è nel file del CNDR


def giorni_del_cambio(calendario: Sequence[date], borsa: Iterable[date] | None = None, nei_buchi: bool = False) -> list[Cambio]:
    """I cambi di un pezzo di calendario (i giorni di borsa del file del CNDR): per ogni mese il terzo venerdì, o il giorno del file prima
    se il venerdì non c'è. `borsa` (i giorni di borsa veri, per esempio del file dello SPX) serve a dire se il venerdì mancante è una
    festa o un buco del file; con `nei_buchi` un buco del file non sposta il cambio: il costo si paga il primo giorno del file dopo.
    I mesi con il terzo venerdì fuori dal pezzo (prima del secondo giorno o dopo l'ultimo) non hanno cambio."""
    cal = sorted(calendario)
    s, vero = set(cal), set(borsa) if borsa is not None else set()
    out = []
    for a, m in sorted({(g.year, g.month) for g in cal}):
        tv = terzo_venerdi(a, m)
        if tv <= cal[0] or tv > cal[-1]:
            continue
        k = bisect.bisect_left(cal, tv)                      # il primo giorno del file uguale o dopo il venerdì
        if tv in s:
            out.append(Cambio(tv, cal[k - 1], tv, ""))
            continue
        buco = tv in vero
        if buco and nei_buchi:
            out.append(Cambio(tv, cal[k - 1], cal[k], "buco del file"))
            continue
        g = cal[k - 1]
        if (tv - g).days > 6 or k < 2:
            raise ValueError(f"il terzo venerdì {tv} non ha un giorno del file nella stessa settimana (il giorno prima è {g})")
        out.append(Cambio(g, cal[k - 2], g, "buco del file" if buco else "festa"))
    return out


def giorni_fino_al_dopo(cambi: Sequence[Cambio]) -> dict[date, int]:
    """Per ogni cambio i giorni di calendario fino al cambio del mese dopo; se il mese dopo non ha un cambio nel pezzo, fino al suo
    terzo venerdì dal calendario."""
    per_mese = {(c.giorno.year, c.giorno.month): c.giorno for c in cambi}
    out = {}
    for c in cambi:
        a, m = mese_dopo(c.giorno)
        out[c.giorno] = (per_mese.get((a, m), terzo_venerdi(a, m)) - c.giorno).days
    return out


# --- il modello dei costi (senza rete) ------------------------------------------------------------------------------------------------
def prezzi_d_esercizio(s: float, sigma: float, t: float) -> dict[str, float]:
    """I quattro prezzi d'esercizio con il delta esatto (Black senza tassi né dividendi): per una put con delta −a, d1 = Φ⁻¹(1 − a);
    per una call con delta a, d1 = Φ⁻¹(a); K = S·exp(−d1·σ√T + σ²T/2)."""
    v = sigma * math.sqrt(t)

    def k(d1: float) -> float:
        return s * math.exp(-d1 * v + v * v / 2)
    return {"put venduta": k(N.inv_cdf(1 - VENDUTE)), "put ala": k(N.inv_cdf(1 - ALI)),
            "call venduta": k(N.inv_cdf(VENDUTE)), "call ala": k(N.inv_cdf(ALI))}


def black(s: float, k: float, sigma: float, t: float, call: bool) -> float:
    """Il prezzo di Black senza tassi né dividendi."""
    v = sigma * math.sqrt(t)
    d1 = (math.log(s / k) + v * v / 2) / v
    d2 = d1 - v
    return s * N.cdf(d1) - k * N.cdf(d2) if call else k * N.cdf(-d2) - s * N.cdf(-d1)


def larghezza(k: Mapping[str, float]) -> float:
    """W, la perdita massima in punti: la più larga delle due ali."""
    return max(k["put venduta"] - k["put ala"], k["call ala"] - k["call venduta"])


def costo(prezzi: Mapping[str, float], w: float, fattore: float = 1.0) -> float:
    """Il costo di un cambio come parte del conto: (somma dei quattro mezzi scarti + commissioni) / (10 × W). Il mezzo scarto di ogni
    opzione è max(0,10; 5% del prezzo) / 2. Con `fattore` 2 tutto raddoppia."""
    mezzi = sum(max(SCARTO_MINIMO, SCARTO * p) / 2 for p in prezzi.values())
    return fattore * (mezzi + COMMISSIONI) / (VOLTE * w)


def condor(s: float, sigma: float, t: float) -> dict:
    """Il condor del giorno del cambio: prezzi d'esercizio, prezzi delle opzioni, W, il costo, il premio (l'incasso netto come parte del
    conto) e i condor XSP che servirebbero con il capitale."""
    k = prezzi_d_esercizio(s, sigma, t)
    p = {n: black(s, x, sigma, t, n.startswith("call")) for n, x in k.items()}
    w = larghezza(k)
    return {"k": k, "prezzi": p, "w": w, "costo": costo(p, w),
            "premio": (p["put venduta"] - p["put ala"] + p["call venduta"] - p["call ala"]) / (VOLTE * w),
            "xsp": CAPITALE / (VOLTE * w * MOLTIPLICATORE / XSP)}


def chiusura(serie: pd.Series, giorno: date) -> tuple[float, bool]:
    """La chiusura di `giorno`; se manca, l'ultima prima (e True)."""
    if giorno in serie.index:
        return float(serie.loc[giorno]), False
    prima = serie[serie.index < giorno]
    if prima.empty:
        raise ValueError(f"nessuna chiusura fino al {giorno}")
    return float(prima.iloc[-1]), True


def costi_dei_cambi(cambi: Sequence[Cambio], spx: pd.Series, vix: pd.Series) -> pd.DataFrame:
    """Una riga per cambio: le chiusure del giorno prima, T, W, il costo, il premio, i condor XSP."""
    giorni = giorni_fino_al_dopo(cambi)
    righe = []
    for c in cambi:
        s, s_prima = chiusura(spx, c.prima)
        v, v_prima = chiusura(vix, c.prima)
        x = condor(s, v / 100, giorni[c.giorno] / 365)
        righe.append({"giorno": c.giorno, "prima": c.prima, "paga": c.paga, "spostato": c.spostato, "s": s, "sigma": v / 100,
                      "giorni": giorni[c.giorno], "w": x["w"], "costo": x["costo"], "premio": x["premio"], "xsp": x["xsp"],
                      "chiusura_presa_prima": s_prima or v_prima})
    return pd.DataFrame(righe, columns=["giorno", "prima", "paga", "spostato", "s", "sigma", "giorni", "w", "costo", "premio", "xsp",
                                        "chiusura_presa_prima"])


def rendimenti(indice: pd.Series, costi: pd.Series | None = None, fattore: float = 1.0) -> pd.Series:
    """Il rendimento di ogni giorno del file dopo il primo (da chiusura a chiusura), meno `fattore` volte il costo nei giorni in cui si
    paga un cambio (`costi`: giorno → costo)."""
    r = indice.sort_index().pct_change().iloc[1:]
    if costi is not None and len(costi):
        c = costi.groupby(level=0).sum()
        fuori = [g for g in c.index if g not in r.index]
        if fuori:
            raise ValueError(f"costi in giorni senza rendimento: {fuori[:5]}")
        r = r - fattore * c.reindex(r.index).fillna(0.0)
    return r


def conto_del_condor(cndr: pd.Series, spx: pd.Series, vix: pd.Series) -> dict:
    """Su un pezzo di calendario: i cambi, i loro costi e le tre serie (con i costi, costi doppi, senza costi)."""
    cambi = giorni_del_cambio(list(cndr.index), borsa=spx.index, nei_buchi=CAMBIO_NEI_BUCHI)
    tab = costi_dei_cambi(cambi, spx, vix)
    c = pd.Series(tab["costo"].to_numpy(float), index=pd.Index(tab["paga"]))
    return {"cambi": tab, "serie": {"costi": rendimenti(cndr, c), "costi doppi": rendimenti(cndr, c, 2.0),
                                    "senza costi": rendimenti(cndr)}}


def sui_giorni(chiusure: pd.Series, calendario: Sequence[date]) -> tuple[pd.Series, list[date]]:
    """I rendimenti di una serie di chiusure presi sui giorni del `calendario` (da un giorno del calendario al dopo); i giorni senza
    rendimento (manca la chiusura del giorno o del giorno prima) escono e si restituiscono."""
    v = chiusure.reindex(list(calendario))
    r = v.pct_change(fill_method=None).iloc[1:]
    return r.dropna(), [g for g in r.index if pd.isna(r.loc[g])]


def lordo(x: pd.Series, calendario: Sequence[date]) -> pd.Series:
    """PUT, WPUT o BXM senza costi sui giorni del CNDR, dal primo giorno dopo l'ultimo buco del file più lungo di 10 giorni."""
    d = sorted(x.index)
    inizio = d[0]
    for a, b in zip(d, d[1:]):
        if (b - a).days > 10:
            inizio = b
    cal = [g for g in calendario if g >= inizio]
    return sui_giorni(x, cal)[0] if len(cal) > 1 else pd.Series(dtype=float)


def separa(x: pd.Series) -> tuple[pd.Series, pd.Series]:
    """La storia (dal 1993 al 2024) e i giorni in avanti (dal 21 settembre 2026): il periodo chiuso si toglie appena letto."""
    x = x.sort_index()
    return (x[(x.index >= INIZIO) & (x.index < CHIUSO_DAL)], x[x.index >= AVANTI_DAL - timedelta(days=10)])


def taglia(x: pd.Series, dal: date, al: date) -> pd.Series:
    return x[(x.index >= dal) & (x.index <= al)]


# --- l'esame (senza rete) -------------------------------------------------------------------------------------------------------------
def oltre(serie: Mapping[str, pd.Series], tassi: pd.Series) -> dict[str, pd.Series]:
    return {k: oltre_i_contanti(v.dropna(), tassi) for k, v in serie.items()}


def esame_da_sola(g: Mapping[str, pd.Series], spy_r: pd.Series, tutte_o: Mapping[str, pd.Series], tassi: pd.Series, dal: date,
                  al_escluso: date) -> dict:
    """Le quattro condizioni, con ogni Sharpe, il t, i trimestri e l'asticella oltre i contanti: (1) Sharpe con i costi più alto dello
    SPY sugli stessi giorni; (2) dall'11 dicembre 2026 (decisione del proprietario, `METODO.md` sezione 1: l'asticella non cambia,
    ogni idea si giudica solo sui suoi dati) la probabilità che lo Sharpe dell'idea sia davvero più alto di quello dello SPY, almeno
    0,80 (Φ(z) di Jobson e Korkie con Memmel, `confronti.differenza_sharpe`); accanto, da leggere, lo Sharpe corretto con il conto
    delle prove di prima (`ast`, `passa_prima`) e come le crypto (`crypto`, `passa_crypto`); (3) Sharpe con i costi doppi sopra zero;
    (4) almeno il 60% dei trimestri in guadagno."""
    go, spy_o = oltre(g, tassi), oltre_i_contanti(spy_r, tassi)
    ast = asticella.sharpe_corretto(go["costi"], tutte_o)
    cr = conto_crypto.come_le_crypto(go["costi"], tutte_o)
    cfr = confronti.differenza_sharpe(go["costi"], spy_o)          # dall'11 dicembre 2026: solo i dati dell'idea e dello SPY
    prob = 1 - cfr["p"] if cfr["p"] == cfr["p"] else float("nan")
    q = trimestri(go["costi"], dal, al_escluso)
    quota = sum(x > 0 for x in q) / len(q) if q else float("nan")
    condizioni = [sr(go["costi"]) > sr(spy_o), prob >= asticella.SOGLIA, sr(go["costi doppi"]) > 0, quota >= 0.6]
    altre = condizioni[:1] + condizioni[2:]
    return {"go": go, "spy_o": spy_o, "ast": ast, "crypto": cr, "contro_spy": {**cfr, "probabilita": prob}, "q": q, "quota": quota,
            "condizioni": condizioni, "passa": all(condizioni),
            "passa_prima": all([*altre, ast["sharpe_corretto"] >= asticella.SOGLIA]),
            "passa_crypto": all([*altre, conto_crypto.probabilita_che_decide(cr) >= asticella.SOGLIA])}


def esame_miscela(gc: pd.Series, g2: pd.Series, miscela: pd.Series, spy_r: pd.Series, tassi: pd.Series) -> dict:
    """Per entrare nella miscela (sui giorni in comune con la miscela della prova 25, tutto oltre i contanti): Sharpe della parte con i
    costi e con i costi doppi sopra zero; correlazione con la miscela sotto 0,3 (sui rendimenti); la miscela nuova con lo Sharpe più alto
    della miscela e dello SPY; il t dello Sharpe della parte (su tutto il periodo) almeno 1,3 anche senza marzo 2020; la miscela nuova
    più alta in almeno l'80% dei campionamenti a blocchi."""
    comuni = miscela.index.intersection(gc.index)
    nuova = 0.75 * miscela.loc[comuni] + 0.25 * gc.loc[comuni]
    m_o, p_o, p2_o = (oltre_i_contanti(x.loc[comuni], tassi) for x in (miscela, gc, g2))
    nuova_o = oltre_i_contanti(nuova, tassi)
    spy_c = spy_r.reindex(comuni).dropna()
    spy_o = oltre_i_contanti(spy_c, tassi)
    gc_o = oltre_i_contanti(gc, tassi)
    corr = float(np.corrcoef(miscela.loc[comuni], gc.loc[comuni])[0, 1])
    t_parte = t_di(gc_o.to_numpy())
    t_senza = t_di(gc_o[[not (x.year == 2020 and x.month == 3) for x in gc_o.index]].to_numpy())
    vinte = campionamento(m_o, p_o)
    condizioni = [sr(p_o) > 0, sr(p2_o) > 0, corr < 0.3, sr(nuova_o) > sr(m_o), sr(nuova_o) > sr(spy_o), t_parte >= 1.3,
                  t_senza >= 1.3, vinte >= 0.8]
    return {"comuni": comuni, "nuova": nuova, "sr_parte": sr(p_o), "sr_parte2": sr(p2_o), "corr": corr, "sr_nuova": sr(nuova_o),
            "sr_miscela": sr(m_o), "sr_spy": sr(spy_o), "t_parte": t_parte, "t_senza": t_senza, "vinte": vinte,
            "condizioni": condizioni, "entra": all(condizioni)}


# --- con la rete --------------------------------------------------------------------------------------------------------------------
def leggi_cboe(testo: str, simbolo: str) -> pd.Series:
    """Le chiusure di un file della CBOE: la colonna con il nome del simbolo, oppure CLOSE (SPX e VIX hanno anche OPEN, HIGH, LOW)."""
    d = pd.read_csv(io.StringIO(testo))
    d.columns = [str(c).strip().upper() for c in d.columns]
    col = simbolo.upper() if simbolo.upper() in d.columns else "CLOSE" if "CLOSE" in d.columns else None
    if "DATE" not in d.columns or col is None:
        raise ValueError(f"intestazione del file {simbolo} inattesa: {list(d.columns)}")
    x = pd.Series(pd.to_numeric(d[col], errors="coerce").to_numpy(float),
                  index=pd.Index(pd.to_datetime(d["DATE"], format="%m/%d/%Y").dt.date)).dropna()
    if x.index.duplicated().any() or (x <= 0).any():
        raise ValueError(f"il file {simbolo} ha date doppie o valori non positivi")
    return x.sort_index()


def indice_cboe(simbolo: str) -> pd.Series:
    import requests
    r = requests.get(CBOE.format(simbolo=simbolo), timeout=60)          # il server rimanda a cdn-api.cboe.com: requests lo segue
    r.raise_for_status()
    return leggi_cboe(r.text, simbolo)


def fermata(cosa: str, e: Exception) -> SystemExit:
    return SystemExit(f"prova 59 fermata: {cosa} non è disponibile ({type(e).__name__}: {str(e)[:150]}). L'esame non si fa senza: "
                      "rilanciare il lavoro quando la fonte risponde.")


def tassi_dei_buoni() -> tuple[pd.Series, str]:
    """Il DTB3 di FRED; senza FRED, o se non copre dal 1993 alla fine del 2024, ci si ferma."""
    try:
        t = dtb3()
        if t.empty or t.index.min() > INIZIO or t.index.max() < RICERCA[1] - timedelta(days=10):
            raise ValueError(f"il DTB3 non copre il 1993-2024 (dal {t.index.min() if not t.empty else '—'} al "
                             f"{t.index.max() if not t.empty else '—'})")
    except Exception as e:                              # qualsiasi errore della rete o del file: ci si ferma
        raise fermata("il tasso dei buoni del Tesoro (DTB3 di FRED)", e) from e
    return t, f"DTB3 di FRED dal {t.index.min()} al {t.index.max()}"


def indici() -> dict[str, pd.Series]:
    """I sei file della CBOE; senza uno di loro, o se il CNDR, lo SPX o il VIX non coprono il 1993-2024, ci si ferma."""
    out = {}
    for s in SIMBOLI:
        try:
            x = indice_cboe(s)
            if x.index.max() < RICERCA[1] - timedelta(days=10) or (s in ("CNDR", "SPX", "VIX") and x.index.min() > INIZIO):
                raise ValueError(f"il file non copre il periodo (dal {x.index.min()} al {x.index.max()})")
        except Exception as e:                          # noqa: BLE001
            raise fermata(f"il file {s} della CBOE", e) from e
        out[s] = x
    return out


def spy_storia() -> pd.Series:
    try:
        x = spy("1993-01-01", RICERCA[1].isoformat())
        x = x[x.index <= RICERCA[1]]
        if x.empty or x.index.min() > date(1994, 1, 3) or x.index.max() < RICERCA[1] - timedelta(days=10):
            raise ValueError("lo SPY di Yahoo non copre il 1994-2024")
    except Exception as e:                              # noqa: BLE001
        raise fermata("lo SPY di Yahoo", e) from e
    return x


def dati_finti(seme: int = 59) -> dict:
    """Dati finti per la prova locale (`--finta`), senza rete: un calendario di giorni feriali senza qualche festa (sei venerdì santi
    che cadono il terzo venerdì) e con il buco del 16 ottobre 2020 nei soli indici della CBOE (non nello SPX), indici a caso, il PUT
    con qualche punto sparso prima del 2007, lo SPY e il DTB3 al 2% fisso."""
    rng = np.random.default_rng(seme)
    feste = {date(2000, 4, 21), date(2003, 4, 18), date(2008, 3, 21), date(2014, 4, 18), date(2019, 4, 19), date(2022, 4, 15)}
    borsa = [d.date() for d in pd.bdate_range("1986-06-20", "2026-11-30")
             if (d.month, d.day) not in {(1, 1), (7, 4), (12, 25)} and d.date() not in feste]
    n = len(borsa)
    spx = pd.Series(240 * np.exp(np.cumsum(rng.normal(0.0003, 0.011, n))), index=borsa)
    x = np.zeros(n)
    for i in range(1, n):
        x[i] = 0.97 * x[i - 1] + rng.normal(0, 0.07)
    vix = pd.Series(np.clip(18 * np.exp(x), 9, 80), index=borsa)
    cal = [g for g in borsa if g != date(2020, 10, 16)]

    def indice(media, vol, dal=None):
        g = [d for d in cal if dal is None or d >= dal]
        return pd.Series(100 * np.cumprod(1 + rng.normal(media, vol, len(g))), index=g)
    put = indice(0.0003, 0.007, date(2007, 1, 2))
    put = pd.concat([pd.Series([90.0, 91.0, 95.0], index=[date(1991, 3, 4), date(1994, 6, 1), date(1997, 2, 3)]), put])
    out = {"CNDR": indice(0.00025, 0.005), "PUT": put, "WPUT": indice(0.0002, 0.008, date(2006, 1, 31)),
           "BXM": indice(0.00025, 0.008, date(2002, 3, 22)), "SPX": spx, "VIX": vix}
    sp = (spx / 10) * np.exp(np.arange(n) * 0.02 / 252)
    return {"indici": out, "spy": sp[sp.index >= date(1993, 1, 29)],
            "tassi": pd.Series(2.0, index=[d.date() for d in pd.bdate_range("1985-01-02", "2026-11-30")])}


# --- il calcolo -------------------------------------------------------------------------------------------------------------------------
def calcola(ind: Mapping[str, pd.Series], spy_ch: pd.Series, tassi: pd.Series) -> dict:
    """La storia (1993-2024): i cambi e le serie del condor, lo SPY sugli stessi giorni, i contanti, i due campioni, PUT, WPUT e BXM."""
    st = {s: separa(x)[0] for s, x in ind.items()}
    cal = list(st["CNDR"].index)
    cc = conto_del_condor(st["CNDR"], st["SPX"], st["VIX"])
    spy_r, senza_spy = sui_giorni(spy_ch, cal)
    cassa = contanti(cal, tassi)
    camp = {}
    for nome, (dal, al) in (("ricerca", RICERCA), ("studio", STUDIO)):
        tab = cc["cambi"]
        camp[nome] = {"serie": {k: taglia(v, dal, al) for k, v in cc["serie"].items()}, "spy": taglia(spy_r, dal, al),
                      "cassa": taglia(cassa, dal, al), "cambi": tab[(tab["paga"] >= dal) & (tab["paga"] <= al)]}
    spx_giorni = set(st["SPX"].index)
    return {"campioni": camp, "cambi": cc["cambi"], "lordi": {s: lordo(st[s], cal) for s in LORDI}, "cal": cal,
            "senza_spy": [g for g in senza_spy if RICERCA[0] <= g <= RICERCA[1] or STUDIO[0] <= g <= STUDIO[1]],
            "buchi": [g for g in sorted(spx_giorni - set(cal)) if STUDIO[0] <= g <= RICERCA[1]],
            "solo_cndr": [g for g in cal if g not in spx_giorni and STUDIO[0] <= g <= RICERCA[1]]}


def calcola_avanti(ind: Mapping[str, pd.Series], spy_ch: pd.Series | None, tassi: pd.Series) -> dict | None:
    """I giorni dal 1° ottobre 2026: dalla chiusura del CNDR dell'ultimo giorno prima (il 30 settembre)."""
    av = {s: separa(x)[1] for s, x in ind.items()}
    cndr = av["CNDR"]
    if not len(cndr[cndr.index >= AVANTI_DAL]) or not len(cndr[cndr.index < AVANTI_DAL]):
        return None
    partenza = max(g for g in cndr.index if g < AVANTI_DAL)
    av = {s: x[x.index >= partenza] for s, x in av.items()}
    cc = conto_del_condor(av["CNDR"], av["SPX"], av["VIX"])
    cal = list(av["CNDR"].index)
    spy_r = sui_giorni(spy_ch, cal)[0] if spy_ch is not None else None
    return {"partenza": partenza, "serie": cc["serie"], "cambi": cc["cambi"], "spy": spy_r, "cassa": contanti(cal, tassi)}


# --- i testi ----------------------------------------------------------------------------------------------------------------------------
def per_anno(x: pd.Series) -> pd.Series:
    return (1 + x).groupby(pd.Index([g.year for g in x.index])).prod() - 1


def per_mese(x: pd.Series) -> pd.Series:
    return (1 + x).groupby(pd.Index([f"{g.year}-{g.month:02d}" for g in x.index])).prod() - 1


def mese_peggiore(x: pd.Series) -> str:
    m = per_mese(x)
    return f"{m.idxmin()} {m.min():+.1%}" if len(m) else "—"


def esito(b: bool) -> str:
    return "passa" if b else "bocciata"


def tabella(c: dict, e: dict, titolo: str, decide: bool) -> list[str]:
    s, go, sp, ast = c["serie"], e["go"], c["spy"], e["ast"]
    gc = s["costi"]
    anni, anni_spy, anni_cassa = per_anno(gc), per_anno(sp), per_anno(c["cassa"])
    sopra = sum(anni[y] > anni_cassa.get(y, 0.0) for y in anni.index)
    comuni = gc.index.intersection(sp.index)
    corr = float(np.corrcoef(gc.loc[comuni], sp.loc[comuni])[0, 1])
    return [f"| {titolo} | La strategia | Tenere lo SPY |", "|---|---|---|",
            f"| Giorni | {len(gc)} ({gc.index.min()} → {gc.index.max()}) | {len(sp)} |",
            f"| Guadagno totale senza costi / con i costi / costi doppi | {tot(s['senza costi']):+.1%} / {tot(gc):+.1%} / "
            f"{tot(s['costi doppi']):+.1%} | {tot(sp):+.1%} |",
            f"| I contanti sugli stessi giorni (DTB3) | {tot(c['cassa']):+.1%} | — |",
            f"| **1.** Sharpe annuo oltre i contanti, con i costi | **{sr(go['costi']):.2f}** (senza costi {sr(go['senza costi']):.2f}) | "
            f"{sr(e['spy_o']):.2f} |",
            f"| **2.** Sharpe corretto (soglia {asticella.SOGLIA:.2f}) | {ast['sharpe_corretto']:.2f} (lo Sharpe annuo del migliore fra "
            f"prove senza vantaggio {ast['soglia_giornaliera'] * np.sqrt(252):.2f}; gruppi {ast['gruppi']}, di cui "
            f"{ast['gruppi_perdenti']} perdenti fuori dalla varianza; con tutti i gruppi nella varianza {ast['sharpe_corretto_tutti']:.2f}; "
            f"t dello Sharpe {ast['t_sharpe']:.2f}) | — |",
            f"| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | {sr(go['costi doppi']):.2f} | — |",
            f"| **4.** Trimestri in guadagno oltre i contanti (60%) | {sum(x > 0 for x in e['q'])} su {len(e['q'])} ({e['quota']:.0%}) | — |",
            f"| Sharpe con i contanti a zero (sui rendimenti grezzi, con l'interesse dei buoni dentro; come le prove prima della 59): con "
            f"i costi / senza costi / costi doppi | {sr(gc):.2f} / {sr(s['senza costi']):.2f} / {sr(s['costi doppi']):.2f} | {sr(sp):.2f} |",
            f"| Volatilità annua | {gc.std(ddof=1) * np.sqrt(252):.1%} | {sp.std(ddof=1) * np.sqrt(252):.1%} |",
            f"| Perdita massima dal picco | {dd(gc):.1%} | {dd(sp):.1%} |",
            f"| Il mese peggiore (con i costi) | {mese_peggiore(gc)} | {mese_peggiore(sp)} |",
            f"| Correlazione giornaliera con lo SPY | {corr:.2f} | — |",
            f"| Anni in guadagno / sopra i contanti | {sum(x > 0 for x in anni)} / {sopra} su {len(anni)} | "
            f"{sum(x > 0 for x in anni_spy)} su {len(anni_spy)} |",
            f"| **Esito da sola{'' if decide else ' (da leggere: non decide)'}** | **{esito(e['passa'])}** | |"]


def righe_cambi(c: dict, nome: str) -> str:
    t = c["cambi"]
    if t.empty:
        return f"* {nome}: nessun cambio."
    return (f"* **{nome}**: {len(t)} cambi; W in media {t['w'].mean():.1f} punti ({(t['w'] / t['s']).mean():.1%} dello SPX), σ in media "
            f"{t['sigma'].mean():.1%}, T in media {t['giorni'].mean():.1f} giorni; **costo medio per cambio {t['costo'].mean():.3%} del "
            f"conto** (con i costi doppi il doppio), premio del modello in media {t['premio'].mean():.2%}; **condor XSP che servirebbero "
            f"con 100'000 dollari: in media {t['xsp'].mean():.1f}** (da {t['xsp'].min():.1f} a {t['xsp'].max():.1f}).")


def tabella_costi(camp: Mapping[str, dict]) -> list[str]:
    righe = ["| Anno | Cambi | Costi (del conto) | Premio del modello | Costi / premio | Senza costi | Con i costi | Contanti |",
             "|---|---|---|---|---|---|---|---|"]
    for nome in ("studio", "ricerca"):
        c = camp[nome]
        t = c["cambi"]
        anno_t = pd.Series([g.year for g in t["paga"]], index=t.index)
        senza, con, cassa = per_anno(c["serie"]["senza costi"]), per_anno(c["serie"]["costi"]), per_anno(c["cassa"])
        for y in senza.index:
            x = t[anno_t == y]
            cs, pr = float(x["costo"].sum()), float(x["premio"].sum())
            righe.append(f"| {y} | {len(x)} | {cs:.2%} | {pr:.2%} | {(cs / pr if pr > 0 else float('nan')):.0%} | {senza[y]:+.1%} | "
                         f"{con[y]:+.1%} | {cassa.get(y, 0.0):+.1%} |")
    return righe


def righe_lordi(lordi: Mapping[str, pd.Series], camp: Mapping[str, dict], tassi: pd.Series) -> list[str]:
    righe = ["| Indice lordo | Periodo | Giorni | Sharpe oltre i contanti | Guadagno totale | Perdita massima | CNDR senza costi sugli stessi "
             "giorni: Sharpe oltre i contanti |", "|---|---|---|---|---|---|---|"]
    for s, x in lordi.items():
        for nome, (dal, al) in (("1994-2015", STUDIO), ("2016-2024", RICERCA)):
            y = taglia(x, dal, al)
            if len(y) < 20:
                righe.append(f"| {s} | {nome} | {len(y)} | — | — | — | — |")
                continue
            cn = camp["studio" if nome == "1994-2015" else "ricerca"]["serie"]["senza costi"].reindex(y.index).dropna()
            righe.append(f"| {s} | {nome} (dal {y.index.min()}) | {len(y)} | {sr(oltre_i_contanti(y, tassi)):.2f} | {tot(y):+.1%} | "
                         f"{dd(y):.1%} | {sr(oltre_i_contanti(cn, tassi)):.2f} |")
    return righe


def righe_a_parte(c: dict, svxy: pd.Series | None) -> list[str]:
    s, sp = c["serie"], c["spy"]
    righe = []
    for nome, dal, al in FINESTRE_A_PARTE:
        gc = taglia(s["costi"], dal, al)
        sv = taglia(svxy, dal, al) if svxy is not None else None
        righe.append(f"* **{nome}**: la strategia con i costi {tot(gc):+.1%} (senza costi {tot(taglia(s['senza costi'], dal, al)):+.1%}; "
                     f"il giorno peggiore {gc.min():+.1%} il {gc.idxmin()}), tenere lo SPY {tot(taglia(sp, dal, al)):+.1%}"
                     + (f", SVXY della prova 52 {tot(sv):+.1%}" if sv is not None and len(sv) else "") + ".")
    return righe


def righe_svxy(gc: pd.Series, svxy: pd.Series | None, tassi: pd.Series) -> str:
    if svxy is None:
        return "* **La prova 52 (SVXY)**: la serie `P052_svxy` non c'è; confronto non fatto."
    c = gc.index.intersection(svxy.index)
    a, b = gc.loc[c], svxy.loc[c]
    return (f"* **La prova 52 (SVXY) sugli stessi giorni** ({c.min()} → {c.max()}, {len(c)} giorni): Sharpe oltre i contanti il condor "
            f"{sr(oltre_i_contanti(a, tassi)):.2f}, SVXY {sr(oltre_i_contanti(b, tassi)):.2f}; guadagno totale {tot(a):+.1%} contro "
            f"{tot(b):+.1%}; perdita massima {dd(a):.1%} contro {dd(b):.1%}; il mese peggiore {mese_peggiore(a)} contro "
            f"{mese_peggiore(b)}; correlazione giornaliera {float(np.corrcoef(a, b)[0, 1]):.2f}.")


def righe_avanti(av: dict | None, nota: str) -> list[str]:
    if av is None:
        return [f"* **I giorni in avanti**: nessun giorno dal {AVANTI_DAL} nel file del CNDR.{nota}"]
    s = av["serie"]
    gc = s["costi"]
    cassa = av["cassa"].reindex(gc.index).fillna(0.0)
    t = av["cambi"]
    spy_txt = (f"tenere lo SPY **{tot(av['spy']):+.2%}**" if av["spy"] is not None and len(av["spy"])
               else "lo SPY non c'è (Yahoo non ha risposto)")
    return [f"* **I giorni in avanti** (da leggere, dalla chiusura del CNDR del {av['partenza']}): dal {gc.index.min()} al "
            f"{gc.index.max()}, {len(gc)} giorni di borsa, cambi {len(t)} ({', '.join(str(g) for g in t['paga'])}; costo "
            f"{t['costo'].sum():.3%}). La strategia con i costi **{tot(gc):+.2%}** (costi doppi {tot(s['costi doppi']):+.2%}, senza costi "
            f"{tot(s['senza costi']):+.2%}; oltre i contanti {tot(gc - cassa):+.2%}), {spy_txt}, i contanti {tot(cassa):+.2%}.{nota}"]


# --- il programma -------------------------------------------------------------------------------------------------------------------
def main(finta: bool = False):
    oggi = datetime.now(UTC).date()
    nota_avanti = ""
    if finta:
        f = dati_finti()
        tassi, fonte_tassi, ind = f["tassi"], "DTB3 finto al 2% fisso", f["indici"]
        prezzi, prezzi_av = f["spy"][f["spy"].index <= RICERCA[1]], f["spy"][f["spy"].index >= AVANTI_DAL - timedelta(days=10)]
    else:
        tassi, fonte_tassi = tassi_dei_buoni()                 # prima FRED, poi la CBOE, poi Yahoo: senza uno ci si ferma
        ind = indici()
        prezzi = spy_storia()
        try:
            prezzi_av = spy((AVANTI_DAL - timedelta(days=10)).isoformat(), oggi.isoformat())
        except Exception as x:                                 # noqa: BLE001
            prezzi_av, nota_avanti = None, f" Lo SPY dei giorni in avanti non c'è (Yahoo: {type(x).__name__})."
    c = calcola(ind, prezzi, tassi)
    av = calcola_avanti(ind, prezzi_av, tassi)
    ric, stu = c["campioni"]["ricerca"], c["campioni"]["studio"]
    gc, g2 = ric["serie"]["costi"], ric["serie"]["costi doppi"]

    tutte = carica_serie()
    miscela = tutte["P025_miscela"]
    comuni = miscela.index.intersection(gc.index)
    if finta:                                                  # nella prova locale niente si scrive: le due serie in memoria
        tutte["P059_condor"], tutte["P059_miscela"] = gc, 0.75 * miscela.loc[comuni] + 0.25 * gc.loc[comuni]
    else:
        salva_serie("P059_condor", gc)
        salva_serie("P059_miscela", 0.75 * miscela.loc[comuni] + 0.25 * gc.loc[comuni])
        tutte = carica_serie()
    tutte_o = oltre(tutte, tassi)
    e_ric = esame_da_sola(ric["serie"], ric["spy"], tutte_o, tassi, date(2016, 1, 1), CHIUSO_DAL)
    e_stu = esame_da_sola(stu["serie"], stu["spy"], tutte_o, tassi, date(1994, 1, 1), date(2016, 1, 1))
    mi = esame_miscela(gc, g2, miscela, ric["spy"], tassi)
    svxy = tutte.get("P052_svxy")

    if finta:
        print(f"PROVA LOCALE con dati finti, senza rete (FRED, CBOE e Yahoo non interrogati; {fonte_tassi}): non è il risultato, nessun "
              f"file scritto.")
        print(f"2016-2024: Sharpe oltre i contanti {sr(e_ric['go']['costi']):.2f} (SPY {sr(e_ric['spy_o']):.2f}), corretto "
              f"{e_ric['ast']['sharpe_corretto']:.2f}, costi doppi {sr(e_ric['go']['costi doppi']):.2f}, trimestri {e_ric['quota']:.0%} → "
              f"{esito(e_ric['passa'])}; cambi {len(ric['cambi'])}, costo medio {ric['cambi']['costo'].mean():.3%}")
        print(f"1994-2015: Sharpe {sr(e_stu['go']['costi']):.2f} (SPY {sr(e_stu['spy_o']):.2f}) → {esito(e_stu['passa'])}; miscela: "
              f"corr {mi['corr']:.2f}, nuova {mi['sr_nuova']:.2f} contro {mi['sr_miscela']:.2f}, campionamenti {mi['vinte']:.0%} → "
              f"{esito(mi['entra'])}")
        spostati = c["cambi"][c["cambi"]["spostato"] != ""]
        print(f"cambi spostati: {', '.join(f'{g} ({m})' for g, m in zip(spostati['giorno'], spostati['spostato']))}")
        print(righe_avanti(av, nota_avanti)[0][:300])
        return

    spostati = c["cambi"][c["cambi"]["spostato"] != ""]
    spostati = spostati[(spostati["giorno"] >= STUDIO[0]) & (spostati["giorno"] <= RICERCA[1])]
    presa_prima = c["cambi"][c["cambi"]["chiusura_presa_prima"] & (c["cambi"]["giorno"] >= STUDIO[0])]
    testo = ["# Prova 59 — risultati", "",
             f"Calcolato da `python -m stock.prove.p059` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
             f"`P059_condor_sull_indice.md` (committate prima). CNDR, PUT, WPUT, BXM, SPX e VIX della CBOE, SPY rettificato di Yahoo, "
             f"{fonte_tassi} (il valore del giorno prima, /360 per giorno di calendario). Periodo che decide dal {gc.index.min()} al "
             f"{gc.index.max()}; da leggere dal {stu['serie']['costi'].index.min()} al {stu['serie']['costi'].index.max()}. **Ogni Sharpe, "
             f"il t, i trimestri e l'asticella sono oltre i contanti** (`METODO.md`, sezione 4, dalla prova 59). Nel conto dell'asticella: "
             f"{len(tutte)} serie, tutte oltre i contanti.", "",
             "**Le ambiguità chiuse così** (scelte nel programma prima della prima esecuzione):", "", *AMBIGUITA, "",
             "## I dati e i cambi", "",
             f"* Giorni del file del CNDR dal 1994 al 2024: {sum(STUDIO[0] <= g <= RICERCA[1] for g in c['cal'])}. Giorni di borsa dello "
             f"SPX che mancano nel file del CNDR: {', '.join(map(str, c['buchi'])) or 'nessuno'}; giorni del CNDR senza lo SPX: "
             f"{', '.join(map(str, c['solo_cndr'])) or 'nessuno'}. Giorni senza il rendimento dello SPY di Yahoo (fuori dal confronto): "
             f"{', '.join(map(str, c['senza_spy'])) or 'nessuno'}.",
             f"* **I cambi spostati** (il terzo venerdì non è nel file del CNDR): "
             f"{', '.join(f'{g} ({m})' for g, m in zip(spostati['giorno'], spostati['spostato'])) or 'nessuno'}. Cambi con una chiusura "
             f"dello SPX o del VIX presa dal giorno prima: {len(presa_prima)}.",
             righe_cambi(ric, "2016-2024"), righe_cambi(stu, "1994-2015"), "",
             "## L'esame da sola", "", *tabella(ric, e_ric, "2016-2024 (decide)", True), "",
             *tabella(stu, e_stu, "1994-2015 (gli anni degli studi: si legge)", False), "",
             "## Per entrare nella miscela (2016-2024)", "",
             f"Giorni in comune con la miscela della prova 25 dal {mi['comuni'].min()} al {mi['comuni'].max()} ({len(mi['comuni'])}), tutto "
             f"oltre i contanti: Sharpe della parte {mi['sr_parte']:.2f}, con i costi doppi {mi['sr_parte2']:.2f}; correlazione con la "
             f"miscela **{mi['corr']:.2f}** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **{mi['sr_nuova']:.2f}** contro "
             f"{mi['sr_miscela']:.2f} della miscela e {mi['sr_spy']:.2f} del tenere lo SPY; **t dello Sharpe della parte {mi['t_parte']:.2f}, "
             f"senza marzo 2020 {mi['t_senza']:.2f}** (soglia 1,3 tutti e due); **miscela nuova più alta nel {mi['vinte']:.0%} dei "
             f"campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: {esito(mi['entra'])}**", "",
             "Nel 1994-2015 l'esame della miscela non si può fare: la miscela della prova 25 esiste solo dal novembre 2016.", "",
             "## Da leggere accanto (non cambiano l'esito)", "",
             ("Gli altri indici della CBOE che vendono opzioni, senza le ali (PUT: put mensili; WPUT: put settimanali; BXM: l'S&P 500 con "
              "le call vendute), lordi (al prezzo medio, senza costi):"), "",
             *righe_lordi(c["lordi"], c["campioni"], tassi), "",
             "I costi e il premio del modello, anno per anno (somme sui cambi pagati nell'anno; la strategia e i contanti composti):", "",
             *tabella_costi(c["campioni"]), "",
             "Anno per anno, la strategia con i costi (lo SPY e i contanti fra parentesi):", "",
             *(f"* {nome}: " + ", ".join(f"{y} {x:+.1%} ({per_anno(k['spy']).get(y, float('nan')):+.1%}; "
                                         f"{per_anno(k['cassa']).get(y, 0.0):+.1%})" for y, x in per_anno(k['serie']['costi']).items()) + "."
               for nome, k in (("1994-2015", stu), ("2016-2024", ric))), "",
             *righe_a_parte(ric, svxy), righe_svxy(gc, svxy, tassi), "",
             *righe_avanti(av, nota_avanti), "",
             "## Esito", "",
             f"* **Da sola (2016-2024): {esito(e_ric['passa'])}.** Il 1994-2015 con lo stesso esame (da leggere): {esito(e_stu['passa'])}.",
             f"* **Per entrare nella miscela (2016-2024): {esito(mi['entra'])}.**", "",
             ("Se passa uno dei due esami: revisore separato, poi la misura a tavolino sui giorni in avanti (la famiglia «volatilità» ha già "
              "usato il periodo chiuso); prima del demo servono i prezzi veri delle opzioni XSP per misurare lo scarto. Nel conto: 2 prove "
              "(la strategia e la miscela).")]
    RISULTATI.write_text("\n".join(testo) + "\n")
    print("\n".join([
        f"2016-2024: Sharpe oltre i contanti {sr(e_ric['go']['costi']):.2f} contro {sr(e_ric['spy_o']):.2f} dello SPY; corretto "
        f"{e_ric['ast']['sharpe_corretto']:.2f}; costi doppi {sr(e_ric['go']['costi doppi']):.2f}; trimestri {e_ric['quota']:.0%} → "
        f"{esito(e_ric['passa'])}",
        f"1994-2015 (da leggere): Sharpe {sr(e_stu['go']['costi']):.2f} contro {sr(e_stu['spy_o']):.2f}; corretto "
        f"{e_stu['ast']['sharpe_corretto']:.2f}; trimestri {e_stu['quota']:.0%} → {esito(e_stu['passa'])}",
        f"miscela: corr {mi['corr']:.2f}, nuova {mi['sr_nuova']:.2f} contro {mi['sr_miscela']:.2f}, t {mi['t_parte']:.2f}/"
        f"{mi['t_senza']:.2f}, campionamenti {mi['vinte']:.0%} → {esito(mi['entra'])}",
        f"risultati in {RISULTATI.name}"]))


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)
