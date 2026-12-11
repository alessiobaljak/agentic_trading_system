"""Prova 60 — le vendite allo scoperto di ogni giorno: comprate le 50 aziende dell'S&P 500 meno vendute allo scoperto negli ultimi 5
giorni di borsa, vendute allo scoperto le 50 più vendute, ogni fine mese (la parte FINRA dell'idea I72; Boehmer, Jones e Zhang 2008).

    python -m stock.prove.p060            # servono le chiavi di Alpaca, i file di FINRA e il DTB3 di FRED: gira su GitHub (azioni-ricerca)
    python -m stock.prove.p060 --finta    # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)

Regole: `P060_vendite_allo_scoperto_del_giorno.md` (scritte e committate prima del calcolo). I volumi venduti allo scoperto: i file
giornalieri di FINRA (`stock/dati/finra_giorno.py`, fuori dal repository); la composizione dell'indice: `dati/P028_membri.csv.gz`; i
prezzi con il simbolo di allora. La forma è quella delle prove 31, 39, 41, 55 e 56 (il simulatore, i costi con il prestito, le tre
varianti di costo); i contanti del conto al tasso dei buoni del Tesoro come la prova 58; ogni Sharpe, il t, i trimestri e l'asticella
oltre i contanti come la prova 59 (`METODO.md`, sezione 4). Le serie salvate restano i rendimenti con i costi e con i contanti al tasso.
Nel conto: 2 prove (la strategia e la miscela).
"""
from __future__ import annotations

import bisect
import sys
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, timedelta

import numpy as np
import pandas as pd

from stock.dati import archivio, controlli, finra_giorno
from stock.prove.p001 import CAPITALE, QUI, carica_serie, comprare_e_tenere, salva_serie
from stock.prove.p003 import prepara_titolo, rendimenti, scarti_misurati
from stock.prove.p011 import costi_per
from stock.prove.p027 import scarica
from stock.prove.p028 import decisioni as fine_mese
from stock.prove.p028 import ritorno
from stock.prove.p031 import LEVA_PER_IL_CAMBIO, LIQUIDA_DOPO, PRESTITO, strategia
from stock.prove.p035 import dd, sr, tot
from stock.prove.p054 import dtb3
from stock.prove.p055 import arrotondamento, giro, pesi_voluti
from stock.prove.p056 import in_marzo_aprile_2020, media_t
from stock.prove.p058 import con_i_contanti
from stock.prove.p059 import esame_da_sola, esame_miscela, esito, oltre, per_anno
from stock.prove.riesame_contanti import con_la_cassa
from stock.simulatore import asticella
from stock.simulatore.costi import Costi
from stock.simulatore.portafoglio import simula_conto

FINO = date(2024, 12, 31)
PRIMA_DECISIONE = date(2018, 8, 1)       # la prima decisione è la fine di agosto 2018: si tiene da settembre 2018
FINRA_DAL = finra_giorno.PRIMO_GIORNO    # il 1° agosto 2018, il primo file di FINRA
GIORNI = 5                               # i 5 giorni dello studio
GIORNI_LETTURA = 20                      # da leggere accanto: i 20 giorni
PER_PARTE, MINIMO = 50, 100              # 50 comprati e 50 venduti; con meno di 100 membri con il segnale, niente
MASSIMO_SENZA_FILE = 20                  # più giorni di borsa senza il file di FINRA: il server rifiuta, non sono buchi veri
TIPI = {"raw": "1Day_allora", "az": "azioni_allora", "asof": "-"}
ESITO_SCARTI = QUI.parent / "dati" / "ESITO_CONTROLLI_UNIVERSO.md"
RISULTATI = QUI / "P060_risultati.md"
NOME, NOME_MISCELA = "P060_vendite_del_giorno", "P060_miscela"
TRIMESTRI_DAL, CHIUSO_DAL = date(2016, 1, 1), date(2025, 1, 1)
AMBIGUITA = [
    ("* **I giorni di borsa** sono quelli delle barre al giorno dello SPY di Alpaca (`1Day_raw`) fino al 31 dicembre 2024; «gli ultimi 5 "
     "giorni di borsa fino al giorno della decisione compreso» sono gli ultimi 5 di questi con data fino alla decisione. Un file di FINRA "
     "di un giorno che non è di borsa non si guarda."),
    ("* **Un giorno di borsa senza il file di FINRA** (il server risponde 403 due volte) resta uno dei 5 ma non ha righe: le somme sono "
     "sui giorni che hanno il file (la finestra non si allunga). Questi giorni e le decisioni toccate si contano sotto. Un membro è «senza "
     "righe» se non ha righe in nessuno dei 5 giorni; uno che le ha solo in alcuni resta, con le somme di quelli."),
    ("* **I simboli**: FINRA scrive le classi con la barra (`BRK/B`, `BF/B`, visto nei file del 1° agosto 2018 e del 27 novembre 2026), "
     "l'elenco dei membri con il punto (`BRK.B`, `BF.B`): la barra diventa un punto (`finra_giorno.simbolo_comune`); BRK.B e BF.B sono gli "
     "unici membri con un segno che non è una lettera. Tutti e due usano il simbolo di allora (il file del giorno e i membri del fine "
     "mese); un cambio di simbolo dentro la finestra toglie i giorni con il simbolo vecchio. Due righe dello stesso giorno con lo stesso "
     "simbolo dopo il cambio si sommano (contate sotto). I membri senza righe si contano per anno, con i simboli più frequenti."),
    ("* **Le somme**: `ShortVolume` e `TotalVolume` come sono nel file, con i decimali (FINRA ha le frazioni di azione); "
     "`ShortExemptVolume` non si usa a parte (è già dentro `ShortVolume`). Un membro con la somma di `TotalVolume` a zero resta fuori."),
    ("* **I membri senza il prezzo** del giorno della decisione restano fuori dalla scelta (non si possono comprare), come nelle prove 39, "
     "41, 55 e 56, e si contano; «meno di 100» si conta sui membri con il segnale e con il prezzo."),
    ("* **«I 50»**: con almeno 100 membri con il segnale, sempre 50 comprati (la parte più bassa) e 50 venduti (la più alta), a parità in "
     "ordine alfabetico, come dice la regola. Le prove sorelle (31, 39, 41, 56) prendevano il 20%, al massimo 50: le due letture sono "
     "uguali da 250 membri con il segnale in su; i mesi fra 100 e 249 si contano sotto."),
    "* **«Quel mese niente»**: alla decisione si chiude tutto e il mese si passa in contanti (al tasso dei buoni), come le prove 31-56.",
    ("* **L'esecuzione**: la decisione alla chiusura del giorno della decisione (il file di FINRA di quel giorno esce la sera), gli ordini "
     "all'apertura del giorno di borsa dopo (il simulatore delle prove 31-59); «comprati meno venduti» si misura da chiusura a chiusura "
     "(`ritorno` delle prove 28-56), come nelle prove 39, 41, 55 e 56. La serie della strategia comincia dal primo ordine."),
    ("* **I contanti al tasso dei buoni del Tesoro** (come la prova 58): ogni giorno in più la parte del conto in contanti alla chiusura "
     "prima (contanti diviso valore del conto, letti dal simulatore con `riesame_contanti.con_la_cassa`, compresi i soldi delle vendite "
     "allo scoperto) per il DTB3 del giorno prima /360 per i giorni di calendario. Senza FRED il programma si ferma."),
    ("* **Oltre i contanti** (come la prova 59, con le sue funzioni `esame_da_sola` ed `esame_miscela`): ogni Sharpe, il t, l'asticella "
     "(con tutte le serie del conto passate da `oltre_i_contanti`) e i trimestri (le finestre di `METODO.md` dal primo giorno della serie, "
     "`p054.trimestri`) sono sui rendimenti meno i contanti dello stesso giorno; le correlazioni restano sui rendimenti. Le serie salvate "
     "sono i rendimenti con i costi e con i contanti al tasso."),
    ("* **I 20 giorni** (da leggere): gli ultimi 20 giorni di borsa fino alla decisione, con la stessa scelta (50 e 50, almeno 100). **I "
     "quinti** (da leggere): fra i membri con il segnale e il prezzo, il quinto più basso meno il quinto più alto (n/5 arrotondato per "
     "difetto per parte, senza tetto, a parità in ordine alfabetico), a pesi uguali, da chiusura a chiusura."),
    ("* **La parte venduta mediana per anno**: la mediana dei segnali dei 5 giorni di tutti i membri con il segnale e il prezzo, in tutte "
     "le decisioni dell'anno insieme; fra parentesi le mediane dei comprati e dei venduti. **I membri fuori per anno**: la media per "
     "decisione."),
    ("* **I trimestri**: si contano quelli delle finestre di `METODO.md` che cominciano dal primo giorno della serie in poi (il primo "
     "ordine è nel settembre 2018: il trimestre luglio-settembre 2018 non conta). **La soglia dello Sharpe corretto** è 0,80, con i "
     "gruppi che perdono di sicuro fuori dalla varianza (`METODO.md`, sezione 1); accanto il valore con tutti i gruppi nella varianza."),
    ("* **Lo scarico da FINRA**: solo i giorni di borsa dal 1° agosto 2018 all'ultima decisione, solo i simboli dei membri, fuori dal "
     "repository; sei file alla volta, con i ritentativi (un giorno che non si scarica ferma la prova: i file già scaricati restano). "
     "Se più di 20 giorni di borsa risultano senza file, la prova si ferma (FINRA pubblica un file per ogni giorno di borsa: tanti 403 "
     "vogliono dire che il server rifiuta le richieste, e i membri risulterebbero senza righe)."),
]


# --- il segnale e la scelta (senza rete) -----------------------------------------------------------------------------------------------
def finestra(calendario: Sequence[date], g: date, n: int) -> list[date]:
    """Gli ultimi `n` giorni del `calendario` (in ordine) fino a `g` compreso."""
    i = bisect.bisect_right(calendario, g)
    return list(calendario[max(0, i - n):i])


def tabelle(righe: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Le righe di FINRA (giorno, simbolo, corto, totale) in due tabelle giorno × simbolo; vuoto dove la riga non c'è."""
    if righe.empty:
        vuota = pd.DataFrame(index=pd.Index([], dtype=object), columns=pd.Index([], dtype=object), dtype=float)
        return vuota, vuota.copy()
    x = righe.groupby(["giorno", "simbolo"])[["corto", "totale"]].sum()
    return x["corto"].unstack(), x["totale"].unstack()


def parte_venduta(corto: pd.DataFrame, totale: pd.DataFrame, giorni: Sequence[date],
                  membri: Iterable[str]) -> tuple[dict[str, float], list[str], list[str]]:
    """Per ogni membro, la somma di `ShortVolume` diviso la somma di `TotalVolume` nelle righe dei `giorni` (un giorno senza il file non
    ha righe). Restituisce anche i membri senza righe in quei giorni e quelli con la somma del volume totale a zero: restano fuori."""
    t = totale.reindex(index=list(giorni))
    c = corto.reindex(index=list(giorni))
    presenti, st, sc = t.notna().any(), t.sum(), c.sum()
    valori, senza, zero = {}, [], []
    for s in sorted(set(membri)):
        if s not in t.columns or not bool(presenti[s]):
            senza.append(s)
        elif not float(st[s]) > 0:
            zero.append(s)
        else:
            valori[s] = float(sc[s] / st[s])
    return valori, senza, zero


def scelta(valori: Mapping[str, float], per_parte: int = PER_PARTE, minimo: int = MINIMO) -> tuple[list[str], list[str]]:
    """(comprati, venduti): i `per_parte` con la parte venduta allo scoperto più bassa e i `per_parte` con la più alta, a parità in
    ordine alfabetico; con meno di `minimo` membri con il segnale, niente."""
    if len(valori) < minimo:
        return [], []
    n = min(per_parte, len(valori) // 2)
    comprati = sorted(valori, key=lambda s: (valori[s], s))[:n]
    venduti = sorted(valori, key=lambda s: (-valori[s], s))[:n]
    return sorted(comprati), sorted(venduti)


def quinti(valori: Mapping[str, float], ritorni: Mapping[str, float]) -> float | None:
    """Da leggere: il quinto con la parte più bassa meno il quinto con la più alta (n/5 per difetto, a parità in ordine alfabetico)."""
    n = len(valori) // 5
    if n == 0:
        return None
    bassi = sorted(valori, key=lambda s: (valori[s], s))[:n]
    alti = sorted(valori, key=lambda s: (-valori[s], s))[:n]
    return float(np.mean([ritorni[s] for s in bassi]) - np.mean([ritorni[s] for s in alti]))


def differenza(comprati: Sequence[str], venduti: Sequence[str], ritorni: Mapping[str, float]) -> float:
    return float(np.mean([ritorni[s] for s in comprati]) - np.mean([ritorni[s] for s in venduti]))


# --- le fonti dei dati -----------------------------------------------------------------------------------------------------------------
@dataclass
class Fonti:
    fini: list[date]
    membri: dict[date, set[str]]
    prezzi: Callable[[list[str]], tuple[dict, dict, list[str]]]
    giorni: Callable[[], list[date]]
    finra: Callable[[list[date], list[str]], tuple[pd.DataFrame, dict]]
    spy: Callable[[date, date], pd.Series]


def prezzi_veri(simboli: list[str]) -> tuple[dict, dict, list[str]]:
    scarica(["SPY", "QQQ"])
    scarica(simboli + ["SPY"], TIPI["raw"], TIPI["az"], TIPI["asof"])
    barre, rett, senza = {}, {}, []
    for s in simboli:
        try:
            barre[s], rett[s], _ = prepara_titolo(s, FINO, TIPI["raw"], TIPI["az"])
        except Exception as e:  # noqa: BLE001 — titolo senza prezzi: si conta
            senza.append(f"{s} ({type(e).__name__})")
    return barre, rett, senza


def giorni_di_borsa() -> list[date]:
    """I giorni delle barre al giorno dello SPY di Alpaca (scaricate da `prezzi_veri`), fino al 31 dicembre 2024."""
    raw = archivio.carica("SPY", "1Day_raw")
    if raw is None or raw.empty:
        raise SystemExit("prova 60 fermata: mancano le barre dello SPY di Alpaca (servono per i giorni di borsa)")
    return sorted({d for d in controlli.date_ny(raw.index) if d <= FINO})


def fonti_vere() -> Fonti:
    fini, membri = fine_mese()
    return Fonti(fini, membri, prezzi_veri, giorni_di_borsa, finra_giorno.carica, lambda a, b: comprare_e_tenere("SPY", a, b))


SENZA_FILE_FINTO = date(2019, 5, 29)


def fonti_finte(seme: int = 60, titoli: int = 140, effetto: float = 0.004) -> Fonti:
    """Solo per la prova locale e i test, senza rete: giorni feriali senza tre feste, `titoli` aziende finte (ogni mese 1 su 20 fuori
    dall'indice, a giro) più SENZA (senza righe di FINRA), ZERO (volume totale zero) e MANCA (senza prezzi); la parte venduta allo
    scoperto di ogni titolo cambia ogni mese, con un po' di rumore ogni giorno, e il mese dopo il titolo rende `effetto` in meno per ogni
    deviazione standard in più; un giorno di borsa senza il file di FINRA (`SENZA_FILE_FINTO`)."""
    rng = np.random.default_rng(seme)
    cal = [d.date() for d in pd.bdate_range("2018-06-01", "2024-12-31") if (d.month, d.day) not in {(1, 1), (7, 4), (12, 25)}]
    mesi = sorted({(d.year, d.month) for d in cal})
    fini = [max(d for d in cal if (d.year, d.month) == m) for m in mesi]
    nomi = [f"T{i:03d}" for i in range(titoli)]
    membri = {g: {s for i, s in enumerate(nomi) if (i + k) % 20 != 0} | {"SENZA", "ZERO", "MANCA"} for k, g in enumerate(fini)}
    pos = {m: j for j, m in enumerate(mesi)}
    mese_di = np.array([pos[(d.year, d.month)] for d in cal])
    giorni_nel_mese = np.bincount(mese_di)
    quota = np.clip(0.45 + 0.08 * rng.standard_normal((titoli + 2, len(mesi))), 0.05, 0.95)
    mercato = rng.normal(0.008, 0.04, len(mesi))
    t = pd.DatetimeIndex([pd.Timestamp(d) + pd.Timedelta(hours=5) for d in cal]).tz_localize("UTC")
    barre, rett = {}, {}
    for i, s in enumerate(nomi + ["SENZA", "ZERO"]):
        z = np.concatenate([[0.0], (quota[i, :-1] - 0.45) / 0.08])
        mese = mercato - effetto * z + rng.normal(0, 0.05, len(mesi))
        giornaliero = np.log1p(np.maximum(mese, -0.9))[mese_di] / giorni_nel_mese[mese_di] + rng.normal(0, 0.004, len(cal))
        close = (20 + 80 * rng.random()) * np.exp(np.cumsum(giornaliero))
        apertura = np.concatenate([[close[0]], close[:-1]]) * (1 + rng.normal(0, 0.002, len(cal)))
        barre[s] = pd.DataFrame({"open": apertura, "high": np.maximum(apertura, close) * 1.003,
                                 "low": np.minimum(apertura, close) * 0.997, "close": close, "dividendo": 0.0,
                                 "frazionamento": 1.0}, index=t)
        rett[s] = pd.Series(close, index=pd.Index(cal))
    giorni_f = [j for j, d in enumerate(cal) if d >= FINRA_DAL and d != SENZA_FILE_FINTO]
    con_righe = nomi + ["ZERO", "MANCA"]
    q = quota[np.r_[np.arange(titoli), titoli + 1, titoli + 1]][:, mese_di[giorni_f]].T          # giorni × titoli
    tot_ = 1e6 * np.exp(rng.normal(0, 0.5, q.shape))
    tot_[:, con_righe.index("ZERO")] = 0.0
    corto = np.clip(q + rng.normal(0, 0.02, q.shape), 0.0, 1.0) * tot_
    righe = pd.DataFrame({"giorno": np.repeat([cal[j] for j in giorni_f], len(con_righe)),
                          "simbolo": np.tile(con_righe, len(giorni_f)), "corto": corto.ravel(), "esente": 0.0,
                          "totale": tot_.ravel()})
    spy_ch = pd.Series(300 * np.exp(np.cumsum(rng.normal(0.0004, 0.01, len(cal)))), index=pd.Index(cal))

    def prezzi(simboli: list[str]) -> tuple[dict, dict, list[str]]:
        dentro = [s for s in simboli if s in barre]
        return ({s: barre[s] for s in dentro}, {s: rett[s] for s in dentro},
                [f"{s} (FileNotFoundError)" for s in simboli if s not in barre])

    def finra(giorni: list[date], simboli: list[str]) -> tuple[pd.DataFrame, dict]:
        x = righe[righe["giorno"].isin(set(giorni)) & righe["simbolo"].isin(set(simboli))].reset_index(drop=True)
        ci = set(x["giorno"])
        return x, {"chiesti": len(giorni), "prima di FINRA": sum(g < FINRA_DAL for g in giorni), "in archivio": 0,
                   "scaricati": len(ci), "senza file": sorted(g for g in giorni if g >= FINRA_DAL and g not in ci), "falliti": [],
                   "doppioni": 0, "cartella": "(in memoria)"}

    def spy(a: date, b: date) -> pd.Series:
        return spy_ch[(spy_ch.index >= a) & (spy_ch.index <= b)].pct_change().dropna()
    return Fonti(fini, membri, prezzi, lambda: list(cal), finra, spy)


def tassi_dei_buoni(finta: bool = False) -> tuple[pd.Series, str]:
    """Il DTB3 di FRED (`dtb3` della prova 54) e la fonte; senza FRED, o se non copre il 2016-2024, ci si ferma: l'esame non si fa con i
    contanti a zero. Nella prova locale (`finta`) un DTB3 finto al 2% fisso, senza chiedere niente a FRED."""
    if finta:
        return (pd.Series(2.0, index=[d.date() for d in pd.bdate_range("1990-01-02", "2026-12-31")]),
                "DTB3 finto al 2% fisso (FRED non interrogato)")
    try:
        t = dtb3()
        if t.empty or t.index.min() > date(2015, 10, 1) or t.index.max() < FINO - timedelta(days=10):
            raise ValueError(f"il DTB3 non copre il 2015-2024 (dal {t.index.min() if not t.empty else '—'} al "
                             f"{t.index.max() if not t.empty else '—'})")
    except Exception as e:                              # qualsiasi errore della rete o del file: ci si ferma
        raise SystemExit(f"prova 60 fermata: il tasso dei buoni del Tesoro (DTB3 di FRED) non è disponibile ({type(e).__name__}: "
                         f"{str(e)[:150]}). L'esame vuole i contanti al tasso e lo Sharpe oltre i contanti (METODO.md, sezione 4): non "
                         "si fa senza. Rilanciare il lavoro quando FRED risponde.") from e
    return t, f"DTB3 di FRED dal {t.index.min()} al {t.index.max()}"


# --- il calcolo ------------------------------------------------------------------------------------------------------------------------
def calcola(finta: bool = False) -> dict:
    tassi, fonte_tassi = tassi_dei_buoni(finta)          # prima dei prezzi e di FINRA: senza FRED ci si ferma subito
    f = fonti_finte() if finta else fonti_vere()
    return {**calcola_con(f, tassi), "tassi": tassi, "fonte_tassi": fonte_tassi}


def calcola_con(f: Fonti, tassi: pd.Series) -> dict:
    fini, membri = f.fini, f.membri
    decisioni = [k for k, g in enumerate(fini) if PRIMA_DECISIONE <= g and 0 < k and k + 1 < len(fini)]
    if not decisioni:
        raise SystemExit("prova 60 fermata: nessuna decisione nel file dei membri")
    simboli = sorted(set().union(*[membri[fini[k]] for k in decisioni]))
    barre, rett, senza = f.prezzi(simboli)
    cal = sorted(d for d in f.giorni() if d <= FINO)
    ultimo = fini[decisioni[-1]]
    giorni_finra = [d for d in cal if FINRA_DAL <= d <= ultimo]
    righe, info_finra = f.finra(giorni_finra, simboli)
    if len(info_finra["senza file"]) > MASSIMO_SENZA_FILE:
        raise SystemExit(f"prova 60 fermata: {len(info_finra['senza file'])} giorni di borsa senza il file di FINRA (dal "
                         f"{info_finra['senza file'][0]}): il server rifiuta le richieste? I file già scaricati restano: rilanciare.")
    corto, totale = tabelle(righe)
    con_righe = set(corto.index)
    elenchi, mesi5, mesi20, mesi_q, cambi, giri, conteggi, saltati, estremi = {}, [], [], [], [], [], [], [], []
    valori_anno: dict[int, list[float]] = {}
    senza_righe: Counter = Counter()
    finestre_bucate = tra_100_e_250 = 0
    prima, pesi_prima = (set(), set()), {}
    for k in decisioni:
        g, g_dopo = fini[k], fini[k + 1]
        f5, f20 = finestra(cal, g, GIORNI), finestra(cal, g, GIORNI_LETTURA)
        buchi = [d for d in f5 if d not in con_righe]
        finestre_bucate += bool(buchi)
        m = membri[g]
        v5, senza5, zero5 = parte_venduta(corto, totale, f5, m)
        v20, _, _ = parte_venduta(corto, totale, f20, m)
        senza_righe.update(senza5)
        ha_prezzo = {s for s in m if s in rett and g in rett[s].index}
        c5 = {s: x for s, x in v5.items() if s in ha_prezzo}
        c20 = {s: x for s, x in v20.items() if s in ha_prezzo}
        tra_100_e_250 += MINIMO <= len(c5) < 250
        conteggi.append((g.year, len(m), len(senza5), len(zero5), len(v5) - len(c5), len(c5), len(buchi)))
        valori_anno.setdefault(g.year, []).extend(c5.values())
        comprati, venduti = scelta(c5)
        elenchi[g] = (comprati, venduti)
        pesi = pesi_voluti(comprati, venduti)
        giri.append((g_dopo, giro(pesi_prima, pesi)))
        pesi_prima = pesi
        r = {s: ritorno(rett[s], g, g_dopo) for s in set(c5) | set(c20)}
        a20, b20 = scelta(c20)
        if a20:
            mesi20.append((g_dopo, differenza(a20, b20, r)))
        x = quinti(c5, r)
        if x is not None:
            mesi_q.append((g_dopo, x))
        if not comprati:
            saltati.append(g_dopo)
            continue
        estremi.append((g.year, float(np.median([c5[s] for s in comprati])), float(np.median([c5[s] for s in venduti]))))
        mesi5.append((g_dopo, differenza(comprati, venduti, r)))
        if prima[0]:
            cambi.append((len(set(comprati) - prima[0]) / len(comprati), len(set(venduti) - prima[1]) / len(venduti)))
        prima = (set(comprati), set(venduti))
    base_dati = {"decisioni": len(decisioni), "prima_decisione": fini[decisioni[0]], "ultima_decisione": ultimo, "simboli": len(simboli),
                 "senza": senza, "finra": info_finra, "giorni_finra": giorni_finra, "righe": len(righe), "mesi": mesi5, "mesi20": mesi20,
                 "quinti": mesi_q, "cambi": cambi, "giri": giri, "conteggi": conteggi, "saltati": saltati, "estremi": estremi,
                 "mediane": {y: float(np.median(v)) for y, v in sorted(valori_anno.items()) if v}, "senza_righe": senza_righe,
                 "finestre_bucate": finestre_bucate, "tra_100_e_250": tra_100_e_250, "elenchi": elenchi}
    usati = set().union(*[set(a) | set(b) for a, b in elenchi.values()])
    if not usati:
        return {**base_dati, "g": None}
    b = {s: barre[s] for s in sorted(usati)}
    base = costi_per(sorted(b), scarti_misurati(ESITO_SCARTI), 1)
    base = {s: replace(cc, prestito_annuo=PRESTITO) for s, cc in base.items()}
    varianti = (("costi", lambda x: x), ("costi doppi", lambda x: x.raddoppiati()), ("senza costi", lambda x: Costi()))
    simula = con_la_cassa(simula_conto)                 # la parte del conto in contanti di ogni giorno, senza toccare la strategia
    out = {nome: simula(b, strategia(elenchi), {s: fn(base[s]) for s in b}, capitale=CAPITALE, liquida_dopo=LIQUIDA_DOPO,
                        leva_massima=LEVA_PER_IL_CAMBIO) for nome, fn in varianti}
    primo = out["costi"].esecuzioni["giorno"].min()
    zero = {k: rendimenti(v.valore[v.valore.index >= primo]) for k, v in out.items()}      # i contanti a zero (da leggere)
    g = {k: con_i_contanti(zero[k], out[k].cassa, tassi) for k in zero}                    # i contanti al tasso: l'esame
    return {**base_dati, "g": g, "zero": zero, "out": out, "spy": f.spy(g["costi"].index.min(), g["costi"].index.max()),
            "arrotondamento": arrotondamento(elenchi, b, out["costi"].valore)}


def esami(c: dict, tutte: Mapping[str, pd.Series], tassi: pd.Series) -> tuple[dict, dict, dict]:
    """L'esame da sola e quello della miscela, tutto oltre i contanti (le funzioni della prova 59): l'asticella con tutte le serie del
    conto passate da `oltre_i_contanti`."""
    g = c["g"]
    tutte_o = oltre(tutte, tassi)
    e = esame_da_sola(g, c["spy"], tutte_o, tassi, TRIMESTRI_DAL, CHIUSO_DAL)
    mi = esame_miscela(g["costi"], g["costi doppi"], tutte["P025_miscela"], c["spy"], tassi)
    return e, mi, tutte_o


# --- i risultati ---------------------------------------------------------------------------------------------------------------------
def serie_mesi(x: list[tuple[date, float]]) -> np.ndarray:
    return np.array([v for _, v in x])


def righe_dei_dati(c: dict) -> list[str]:
    """Le righe sui dati, che si scrivono anche se nessun mese ha le posizioni."""
    cont = pd.DataFrame(c["conteggi"], columns=["anno", "membri", "senza_righe", "volume_zero", "senza_prezzo", "con_segnale",
                                                "giorni_senza_file"])
    per = cont.groupby("anno").mean()
    fi = c["finra"]
    sf = fi["senza file"]
    gf = c["giorni_finra"]
    est = pd.DataFrame(c["estremi"], columns=["anno", "comprati", "venduti"]).groupby("anno").median() if c["estremi"] else None
    mediane = "; ".join(f"{y}: {x:.1%}" + (f" ({est.loc[y, 'comprati']:.1%} / {est.loc[y, 'venduti']:.1%})"
                                           if est is not None and y in est.index else "") for y, x in c["mediane"].items())
    return [
        f"* Decisioni {c['decisioni']} ({c['prima_decisione']} → {c['ultima_decisione']}); membri dell'indice nelle decisioni "
        f"{c['simboli']}, senza prezzi {len(c['senza'])}"
        + (f" ({', '.join(c['senza'][:10])}{'…' if len(c['senza']) > 10 else ''})" if c["senza"] else "")
        + f". Mesi senza posizioni (meno di {MINIMO} membri con il segnale e il prezzo): {len(c['saltati'])}"
        + (f" ({', '.join(f'{d:%Y-%m}' for d in c['saltati'][:24])}{'…' if len(c['saltati']) > 24 else ''})" if c["saltati"] else "")
        + f". Mesi con fra {MINIMO} e 249 membri con il segnale (dove «i 50» e «il 20%, al massimo 50» sarebbero diversi): "
        f"{c['tra_100_e_250']}.",
        (f"* **I file di FINRA**: giorni di borsa chiesti {fi['chiesti']}" + (f" (dal {gf[0]} al {gf[-1]})" if gf else "")
         + f", già in archivio {fi['in archivio']}, scaricati {fi['scaricati']}, senza file {len(sf)}"
         + (f" ({', '.join(map(str, sf[:15]))}{'…' if len(sf) > 15 else ''})" if sf else "")
         + f"; righe dei membri {c['righe']:,}; righe doppie sommate {fi.get('doppioni', 0)}. Decisioni con almeno un giorno senza "
         f"file fra i 5: {c['finestre_bucate']}."),
        "* **I membri fuori, per anno** (media per decisione): " + "; ".join(
            f"{y}: membri {x.membri:.0f}, senza righe in FINRA {x.senza_righe:.1f}, volume zero {x.volume_zero:.1f}, senza il prezzo "
            f"{x.senza_prezzo:.1f}, con il segnale e il prezzo {x.con_segnale:.0f}" for y, x in per.iterrows()) + ".",
        ("* **I membri senza righe più frequenti** (quante decisioni): "
         + (", ".join(f"{s} ({n})" for s, n in c["senza_righe"].most_common(15)) or "nessuno") + "."),
        ("* **La parte venduta allo scoperto mediana** (5 giorni, tutti i membri con il segnale e il prezzo; fra parentesi i comprati e i "
         "venduti): " + (mediane or "—") + "."),
    ]


def riga_sharpe_corretto(e: dict) -> str:
    """La riga della condizione (2): dall'8 dicembre 2026 decide il conto come le crypto (`conto_crypto`, 20 giorni di borsa di ritardo;
    `METODO.md`, sezione 1); il conto di prima accanto. Un esame senza il conto nuovo (calcolato prima) mostra solo quello di prima."""
    ast = e["ast"]
    prima = (f"lo Sharpe annuo del migliore fra prove senza vantaggio {ast['soglia_giornaliera'] * np.sqrt(252):.2f}; gruppi "
             f"{ast['gruppi']}, di cui {ast['gruppi_perdenti']} perdenti fuori dalla varianza; con tutti i gruppi nella varianza "
             f"{ast['sharpe_corretto_tutti']:.2f}; t dello Sharpe {ast['t_sharpe']:.2f}")
    cr = e.get("crypto")
    if not cr:
        return f"| **2.** Sharpe corretto (soglia {asticella.SOGLIA:.2f}) | {ast['sharpe_corretto']:.2f} ({prima}) | — |"
    k = cr["conti"]["20 giorni"]
    crypto = (f"contato come le crypto {k['probabilita']:.2f} (20 giorni di borsa di ritardo: {k['giorni_efficaci']} giorni efficaci, "
              f"t robusto {k['t']:.2f}; gruppi {cr['gruppi']}, fuori dalla varianza {cr['fuori_perdenti']} sotto −3 e "
              f"{cr['fuori_vincenti']} sopra +3)")
    cs = e.get("contro_spy")
    if not cs:
        return (f"| **2.** Sharpe corretto (soglia {asticella.SOGLIA:.2f}), contato come le crypto | **{k['probabilita']:.2f}** ({crypto}); "
                f"il conto di prima {ast['sharpe_corretto']:.2f} ({prima}) | — |")
    return (f"| **2.** Probabilità di battere davvero lo SPY, solo con i dati dell'idea (soglia {asticella.SOGLIA:.2f}; decide dall'11 "
            f"dicembre 2026) | **{cs['probabilita']:.2f}** (Jobson e Korkie con Memmel: z {cs['z']:.2f}, {cs['giorni']} giorni, "
            f"correlazione {cs['rho']:.2f}); da leggere, lo Sharpe corretto per le prove: {crypto}; il conto di prima "
            f"{ast['sharpe_corretto']:.2f} ({prima}) | — |")


def tabella(c: dict, e: dict) -> list[str]:
    g, go, ast, sp = c["g"], e["go"], e["ast"], c["spy"]
    gc = g["costi"]
    anni, anni_spy = per_anno(gc), per_anno(sp)
    return ["| | La strategia | Tenere lo SPY |", "|---|---|---|",
            f"| Giorni | {len(gc)} ({gc.index.min()} → {gc.index.max()}) | {len(sp)} |",
            (f"| Guadagno totale senza costi / con i costi / costi doppi | {tot(g['senza costi']):+.1%} / {tot(gc):+.1%} / "
             f"{tot(g['costi doppi']):+.1%} | {tot(sp):+.1%} |"),
            (f"| **1.** Sharpe annuo oltre i contanti, con i costi | **{sr(go['costi']):.2f}** (senza costi {sr(go['senza costi']):.2f}) "
             f"| {sr(e['spy_o']):.2f} |"),
            riga_sharpe_corretto(e),
            f"| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | {sr(go['costi doppi']):.2f} | — |",
            (f"| **4.** Trimestri in guadagno oltre i contanti (60%) | {sum(x > 0 for x in e['q'])} su {len(e['q'])} ({e['quota']:.0%}) "
             "| — |"),
            (f"| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i "
             f"contanti a zero | {sr(gc):.2f} / {sr(g['senza costi']):.2f} / {sr(g['costi doppi']):.2f}; {sr(c['zero']['costi']):.2f} | "
             f"{sr(sp):.2f} |"),
            f"| Volatilità annua | {gc.std(ddof=1) * np.sqrt(252):.1%} | {sp.std(ddof=1) * np.sqrt(252):.1%} |",
            f"| Perdita massima dal picco | {dd(gc):.1%} | {dd(sp):.1%} |",
            (f"| Anno per anno | {' '.join(f'{y}: {x:+.1%}' for y, x in anni.items())} | "
             f"{' '.join(f'{y}: {x:+.1%}' for y, x in anni_spy.items())} |"),
            f"| **Esito da sola** | **{esito(e['passa'])}** | |"]


def main(finta: bool = False):
    c = calcola(finta)
    if c["g"] is None:
        testo = ["# Prova 60 — risultati", "",
                 (f"Calcolato da `python -m stock.prove.p060` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
                  f"`P060_vendite_allo_scoperto_del_giorno.md` (committate prima). **Nessun mese con almeno {MINIMO} membri con il "
                  "segnale: niente da esaminare** (da controllare i simboli di FINRA contro quelli dei membri)."), "",
                 "**Le ambiguità chiuse così**:", "", *AMBIGUITA, "", *righe_dei_dati(c)]
        if not finta:
            RISULTATI.write_text("\n".join(testo) + "\n")
        print("\n".join(testo[-5:]))
        return
    g, r, tassi = c["g"], c["out"]["costi"], c["tassi"]
    gc = g["costi"]
    tutte = carica_serie()
    miscela = tutte["P025_miscela"]
    comuni = miscela.index.intersection(gc.index)
    if finta:                                                  # nella prova locale niente si scrive: le due serie in memoria
        tutte[NOME], tutte[NOME_MISCELA] = gc, 0.75 * miscela.loc[comuni] + 0.25 * gc.loc[comuni]
    else:
        salva_serie(NOME, gc)
        salva_serie(NOME_MISCELA, 0.75 * miscela.loc[comuni] + 0.25 * gc.loc[comuni])
        tutte = carica_serie()
    e, mi, _ = esami(c, tutte, tassi)
    ls, l20, lq = serie_mesi(c["mesi"]), serie_mesi(c["mesi20"]), serie_mesi(c["quinti"])
    cassa_media = float(pd.Series(r.cassa, dtype=float).reindex(gc.index).mean())
    if finta:
        cont = pd.DataFrame(c["conteggi"]).iloc[:, 5]
        print(f"PROVA LOCALE con dati finti, senza rete (FRED, FINRA e Alpaca non interrogati; {c['fonte_tassi']}): non è il risultato, "
              "nessun file scritto.")
        print(f"decisioni {c['decisioni']}, mesi con le posizioni {len(ls)}, saltati {len(c['saltati'])}; con il segnale mediana "
              f"{cont.median():.0f}; senza righe {sum(c['senza_righe'].values())}; senza prezzi {len(c['senza'])}; giorni senza file "
              f"{len(c['finra']['senza file'])}, decisioni toccate {c['finestre_bucate']}")
        print(f"comprati meno venduti, prima dei costi: 5 giorni {media_t(ls)}; 20 giorni {media_t(l20)}; quinti {media_t(lq)}")
        print(f"Sharpe oltre i contanti con i costi {sr(e['go']['costi']):.2f} (SPY {sr(e['spy_o']):.2f}), corretto "
              f"{e['ast']['sharpe_corretto']:.2f}, costi doppi {sr(e['go']['costi doppi']):.2f}, trimestri {e['quota']:.0%} → "
              f"{esito(e['passa'])}")
        print(f"miscela: corr {mi['corr']:.2f}, nuova {mi['sr_nuova']:.2f} contro {mi['sr_miscela']:.2f}, t {mi['t_parte']:.2f}/"
              f"{mi['t_senza']:.2f}, campionamenti {mi['vinte']:.0%} → {esito(mi['entra'])}")
        print(f"ordini {len(r.esecuzioni)}, rifiutati {r.rifiutati}, liquidati {len(r.liquidati)}, commissioni {r.commissioni:,.0f}; "
              f"contanti in media il {cassa_media:.0%} del conto")
        return
    a, b = gc.index.min(), gc.index.max()
    cambi = np.array(c["cambi"]) if c["cambi"] else np.full((1, 2), np.nan)
    giri = serie_mesi(c["giri"])
    arr = c["arrotondamento"]
    ls_anni = pd.Series(ls, index=[d.year for d, _ in c["mesi"]]).groupby(level=0).mean()
    prima20 = np.array([x for d, x in c["mesi"] if d.year < 2020])
    dopo20 = np.array([x for d, x in c["mesi"] if d.year >= 2020])
    comuni_ls = sorted({d for d, _ in c["mesi"]} & {d for d, _ in c["mesi20"]})
    corr_ls = (float(np.corrcoef([dict(c["mesi"])[d] for d in comuni_ls], [dict(c["mesi20"])[d] for d in comuni_ls])[0, 1])
               if len(comuni_ls) > 2 else float("nan"))
    ma = gc[[in_marzo_aprile_2020(x) for x in gc.index]]
    senza_ma = e["go"]["costi"][[not in_marzo_aprile_2020(x) for x in e["go"]["costi"].index]]
    ls_ma = [(d, x) for d, x in c["mesi"] if in_marzo_aprile_2020(d)]
    costo_tutto = float(c["out"]["senza costi"].valore.iloc[-1] - c["out"]["costi"].valore.iloc[-1])
    testo = ["# Prova 60 — risultati", "",
             (f"Calcolato da `python -m stock.prove.p060` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
              f"`P060_vendite_allo_scoperto_del_giorno.md` (committate prima). Dal {a} al {b}. I file giornalieri di FINRA (CNMS), i prezzi "
              f"di Alpaca con il simbolo di allora, {c['fonte_tassi']} (i contanti del conto al tasso, il valore del giorno prima /360 per "
              f"giorno di calendario). **Ogni Sharpe, il t, i trimestri e l'asticella sono oltre i contanti** (`METODO.md`, sezione 4). "
              f"Nel conto dell'asticella: {len(tutte)} serie, tutte oltre i contanti."), "",
             "**Le ambiguità chiuse così** (scelte nel programma prima della prima esecuzione):", "", *AMBIGUITA, "",
             "## I dati", "", *righe_dei_dati(c), "",
             "## L'esame da sola", "", *tabella(c, e), "",
             "## Per entrare nella miscela", "",
             (f"Giorni in comune con la miscela della prova 25 dal {mi['comuni'].min()} al {mi['comuni'].max()} ({len(mi['comuni'])}), "
              f"tutto oltre i contanti: Sharpe della parte {mi['sr_parte']:.2f}, con i costi doppi {mi['sr_parte2']:.2f}; correlazione con "
              f"la miscela **{mi['corr']:.2f}** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **{mi['sr_nuova']:.2f}** contro "
              f"{mi['sr_miscela']:.2f} della miscela e {mi['sr_spy']:.2f} del tenere lo SPY; **t dello Sharpe della parte "
              f"{mi['t_parte']:.2f}, senza marzo 2020 {mi['t_senza']:.2f}** (soglia 1,3 tutti e due); **miscela nuova più alta nel "
              f"{mi['vinte']:.0%} dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: "
              f"{'entra (prima il revisore)' if mi['entra'] else 'non entra'}**"), "",
             "## Da leggere accanto (non cambiano l'esito)", "",
             (f"* **Comprati meno venduti, il mese dopo, prima dei costi (5 giorni): {media_t(ls)}**; prima del 2020 {media_t(prima20)}, "
              f"dal 2020 {media_t(dopo20)}. Per anno (media al mese): "
              + " ".join(f"{y}: {x:+.2%}" for y, x in ls_anni.items()) + "."),
             (f"* **Lo stesso con i 20 giorni di borsa**: {media_t(l20)}; correlazione con la serie dei 5 giorni {corr_ls:.2f}."),
             f"* **I quinti** (il quinto più basso meno il più alto, tutti i membri con il segnale): {media_t(lq)}.",
             (f"* **Quanto cambia il portafoglio**: ogni mese cambia il {np.nanmean(cambi[:, 0]):.0%} dei comprati e il "
              f"{np.nanmean(cambi[:, 1]):.0%} dei venduti; la parte del conto che passa di mano (somma dei cambi di peso) "
              f"{giri.mean():.0%} al mese in media."),
             (f"* **I costi pagati**: ordini {len(r.esecuzioni)}, liquidati {len(r.liquidati)}, rifiutati {r.rifiutati}; commissioni "
              f"{r.commissioni:,.0f} dollari, scarto e slittamento {r.costo_scarto:,.0f}; in tutto, con il prestito dei venduti, il conto "
              f"finisce {costo_tutto:,.0f} dollari sotto quello senza costi (capitale {CAPITALE:,.0f}; le cifre in dollari sono con i "
              "contanti a zero, come nel simulatore)."),
             (f"* **I contanti al tasso dei buoni del Tesoro**: contanti in media il {cassa_media:.0%} del conto (la vendita allo scoperto "
              f"paga i comprati); guadagno totale con i costi {tot(gc):+.1%} contro {tot(c['zero']['costi']):+.1%} con i contanti a zero."),
             (f"* **Le azioni intere**: ogni mese restano a zero azioni in mediana {np.nanmedian(arr[:, 0]):.0f} comprati e "
              f"{np.nanmedian(arr[:, 2]):.0f} venduti (al massimo {np.nanmax(arr[:, 0]):.0f} e {np.nanmax(arr[:, 2]):.0f}); il peso vero "
              f"mediano è {np.nanmedian(arr[:, 1]):.1%} nei comprati e {np.nanmedian(arr[:, 3]):.1%} nei venduti (voluto 49%)."),
             (f"* **Marzo-aprile 2020 a parte**: la strategia con i costi {tot(ma):+.1%} in quei due mesi; comprati meno venduti "
              + (", ".join(f"{d:%Y-%m} {x:+.2%}" for d, x in ls_ma) if ls_ma else "nessun mese con le posizioni")
              + f"; lo Sharpe oltre i contanti con i costi senza quei due mesi {sr(senza_ma):.2f}."), "",
             "## Esito", "",
             f"* **Da sola: {esito(e['passa'])}.**",
             f"* **Per entrare nella miscela: {'entra (prima il revisore)' if mi['entra'] else 'non entra'}.**", "",
             ("Se passa uno dei due esami: revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) una volta: la "
              "famiglia «vendite allo scoperto» (prove 24 e 32) non l'ha mai usato. Nel conto: 2 prove (la strategia e la miscela).")]
    RISULTATI.write_text("\n".join(testo) + "\n")
    print("\n".join([
        (f"Sharpe oltre i contanti con i costi {sr(e['go']['costi']):.2f} contro {sr(e['spy_o']):.2f} dello SPY; corretto "
         f"{e['ast']['sharpe_corretto']:.2f}; costi doppi {sr(e['go']['costi doppi']):.2f}; trimestri {e['quota']:.0%} → "
         f"{esito(e['passa'])}"),
        (f"miscela: corr {mi['corr']:.2f}, nuova {mi['sr_nuova']:.2f} contro {mi['sr_miscela']:.2f}, t {mi['t_parte']:.2f}/"
         f"{mi['t_senza']:.2f}, campionamenti {mi['vinte']:.0%} → {'entra' if mi['entra'] else 'non entra'}"),
        f"risultati in {RISULTATI.name}"]))


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)
