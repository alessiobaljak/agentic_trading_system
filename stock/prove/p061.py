"""Prova 61 — gli indicatori dei trader: supporti e resistenze (50 sedute), la media di 200 sedute e l'RSI a 2 sedute di Connors, sullo
SPY e sulle 10 azioni più scambiate di allora (`P061_indicatori_dei_trader.md`, regole scritte e committate prima del calcolo; idea I82).

    python -m stock.prove.p061            # DTB3 di FRED, SPY di Yahoo, prezzi di Alpaca: gira su GitHub (azioni-ricerca, prova=p061)
    python -m stock.prove.p061 --finta    # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)

La forma è quella delle prove 58-60: il simulatore a più titoli (decisione alla chiusura, ordini a mercato all'apertura del giorno di
borsa dopo), le tre varianti di costo, i contanti del conto al tasso dei buoni del Tesoro (`riesame_contanti.con_la_cassa`,
`p058.con_i_contanti`), ogni Sharpe, il t, i trimestri e l'asticella oltre i contanti (`p059.esame_da_sola` ed `esame_miscela`), e dalla
prova 61 le tre letture accanto (`simulatore/confronti.py`). Lo SPY anche nel 1994-2015, da leggere (`METODO.md`, sezione 4). I prezzi
restano fuori dal repository: nel repository vanno solo i risultati e le serie dei rendimenti. Nel conto: 12 prove (le sei serie e le sei
miscele).
"""
from __future__ import annotations

import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from itertools import pairwise

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

from stock.prove.p001 import CAPITALE, IB_FISSO, MEZZO_SCARTO, PB, QUI, carica_serie, salva_serie
from stock.prove.p003 import prepara_titolo, scarti_misurati
from stock.prove.p011 import costi_per
from stock.prove.p027 import scarica
from stock.prove.p031 import LIQUIDA_DOPO
from stock.prove.p035 import dd, sr, tot
from stock.prove.p054 import RICERCA, STUDIO, dtb3
from stock.prove.p058 import con_i_contanti
from stock.prove.p059 import esame_da_sola, esame_miscela, esito, oltre, per_anno, sui_giorni
from stock.prove.riesame_contanti import con_la_cassa
from stock.simulatore import asticella, confronti
from stock.simulatore.costi import Costi
from stock.simulatore.motore import Ordine
from stock.simulatore.portafoglio import simula_conto
from stock.universo.costruisci import RINOMINATI

NY = "America/New_York"
QUOTA, POSTI = 0.98, 10                     # il 98% del conto; un posto da un decimo per ognuna delle 10 azioni
CANALE, LUNGA, CORTA = 50, 200, 5           # le sedute degli studi: il canale di 50, la media di 200, la media di 5
RSI_SEDUTE, RSI_SOTTO = 2, 10.0             # l'RSI di Wilder a 2 sedute, sotto 10
MARGINE = 0.01                              # vedi AMBIGUITA: il prezzo dell'apertura e i costi, nel conto dei contanti che bastano
FINO = date(2024, 12, 31)
CHIUSO_DAL = date(2025, 1, 1)
AVVIO = {"ricerca": date(2015, 6, 1), "studio": date(1993, 1, 1)}      # il conto dello SPY parte prima e si taglia (come la prova 54)
CAMPIONI = {"ricerca": RICERCA, "studio": STUDIO}
TRIMESTRI_DAL = {"ricerca": date(2016, 1, 1), "studio": date(1994, 1, 1)}
DIECI_DAL = date(2016, 5, 1)                # le 10 azioni: dal primo giorno di borsa di maggio 2016
ALPACA_DAL, ALPACA_AL = datetime(2010, 1, 1, tzinfo=UTC), datetime(2025, 1, 1, 5, tzinfo=UTC)
TIPI = {"raw": "1Day_p061", "az": "azioni_p061"}    # un archivio a parte: la storia dalla prima data che Alpaca ha
ESITO_SCARTI = QUI.parent / "dati" / "ESITO_CONTROLLI_UNIVERSO.md"
UNIVERSO = QUI.parent / "universo" / "dieci_di_allora.csv"
RISULTATI = QUI / "P061_risultati.md"
COSTI_SPY = Costi(mezzo_scarto=MEZZO_SCARTO["SPY"], slittamento=0.5 * PB, **IB_FISSO)
VARIANTI = (("costi", lambda c: c), ("costi doppi", lambda c: c.raddoppiati()), ("senza costi", lambda c: Costi()))
INSIEMI = {"SPY": "lo SPY", "dieci": "le 10 azioni"}
NOMI_REGOLE = {"S": "S — supporti e resistenze (50 sedute)", "M": "M — la media di 200 sedute", "R": "R — l'RSI a 2 sedute (Connors)"}
CONTATORI = ("ridotti", "non comprati")
AMBIGUITA = [
    ("* **I giorni di borsa**: per lo SPY quelli delle barre al giorno di Yahoo (dal 29 gennaio 1993); per le 10 azioni l'unione dei "
     "giorni delle barre di Alpaca dei titoli (il simulatore delle prove 31-60). Le regole si calcolano sui giorni di ogni titolo, con le "
     "chiusure rettificate (Yahoo per lo SPY; per le azioni le chiusure di Alpaca rettificate con dividendi e frazionamenti, "
     "`p003.prepara_titolo`)."),
    ("* **S**: «le 50 sedute prima» sono le 50 chiusure prima del giorno, senza quella del giorno; «supera» è strettamente sopra il "
     "massimo, «scende sotto» strettamente sotto il minimo. Prima della prima rottura si è fuori; con meno di 51 chiusure fuori."),
    ("* **M**: la media semplice delle ultime 200 chiusure compresa quella del giorno (somma di ogni finestra fatta da capo, non a "
     "scorrimento); uguale alla media è fuori; con meno di 200 chiusure fuori."),
    ("* **L'RSI di Wilder a 2 sedute**: le variazioni da chiusura a chiusura divise in guadagni e perdite; le medie di Wilder con "
     "α = 1/2 (media nuova = (media di ieri + variazione di oggi) / 2). **Il valore iniziale**: alla terza chiusura (le prime due "
     "variazioni) le due medie sono la media semplice delle prime 2 variazioni, come nel libro di Wilder (1978); il peso del valore "
     "iniziale si dimezza a ogni seduta e la regola R chiede 200 sedute, quindi non conta. RSI = 100 − 100 / (1 + guadagni / perdite); "
     "con la media delle perdite a zero l'RSI è 100 (50 se anche i guadagni sono a zero)."),
    ("* **R**: da fuori si guarda solo l'entrata (RSI sotto 10 e chiusura sopra la media di 200), da dentro solo l'uscita (chiusura sopra "
     "la media semplice delle ultime 5 chiusure, compresa quella del giorno, come la media di 200); un giorno con le due cose da fuori "
     "entra. L'uscita non guarda la media di 200. Con meno di 200 chiusure fuori."),
    ("* **L'esecuzione**: la decisione con la chiusura del giorno, l'ordine a mercato all'apertura del giorno di borsa dopo, con il "
     "simulatore delle prove 31-60 (prima le vendite, poi gli acquisti; i dividendi al giorno di stacco); i rendimenti di ogni giorno "
     "sono dal valore del conto alla chiusura. Per lo SPY si usa il simulatore con le barre di Yahoo (apertura e chiusura come "
     "scambiate e i dividendi), non il conto semplice della prova 54 (che scambiava alla chiusura)."),
    ("* **Lo SPY al 98%**: all'entrata si comprano le azioni intere per il 98% del valore del conto alla chiusura della decisione "
     "(diviso la chiusura); poi si tiene senza riportare la quota al 98% ogni giorno, come il posto delle azioni («non ogni giorno»)."),
    ("* **L'inizio e la fine dei campioni dello SPY**: il conto parte prima (dal 1° giugno 2015 per il 2016-2024, dal primo giorno di "
     "Yahoo per il 1994-2015) e si taglia al primo giorno del campione, come la prova 54: il primo giorno la posizione è già quella della "
     "regola, senza il costo d'entrata; l'ultimo giorno nessuna vendita forzata. Le regole si calcolano su tutta la storia dal 1993."),
    ("* **Le 10 azioni**: alla chiusura di ogni giorno un titolo è voluto se è nell'elenco del mese del giorno di borsa dopo e la sua "
     "regola è dentro a quella chiusura; si vende chi non è voluto (l'ultimo giorno del mese anche chi esce dall'elenco, qualunque sia la "
     "regola), si compra chi è voluto e non è in mano. Lo stato della regola si calcola su tutta la storia di Alpaca del titolo (chiesta "
     "dal 2010: Alpaca dà la sua prima data), anche da prima che entri nell'elenco. Un titolo senza la barra del giorno non cambia per la "
     "regola quel giorno (chi esce dall'elenco si vende lo stesso: il simulatore riprova alla prima barra; un titolo in mano che resta 5 "
     "giorni di borsa senza barra si chiude all'ultima chiusura, come nelle prove 31-60). Il conto è in contanti alla "
     "chiusura dell'ultimo giorno di borsa di aprile 2016; i primi ordini all'apertura del primo giorno di maggio."),
    ("* **Il posto da un decimo**: a ogni entrata le azioni intere per un decimo del 98% del valore del conto alla chiusura della "
     "decisione (diviso la chiusura del titolo); poi il titolo si tiene senza riportarlo a un decimo. **Niente leva — AMBIGUITÀ DA "
     "CHIUDERE NELLE REGOLE**: se i contanti (quelli del conto più le vendite dello stesso giorno, alla chiusura) non bastano per un "
     "decimo, perché i titoli tenuti sono saliti, si comprano le azioni intere che bastano (al prezzo della chiusura più l'1% per "
     "l'apertura e i costi), nell'ordine dell'elenco del mese; le entrate ridotte e quelle senza azioni si contano sotto. Un titolo voluto "
     "e non comprato si riprova ogni giorno; uno comprato ridotto non si completa."),
    ("* **I costi**: lo SPY come la prova 58 (metà dello scarto misurato, 0,185 punti base; slittamento di mezzo punto base; commissioni "
     "di Interactive Brokers «fisso», che la prova 58 pagava anche sullo SPY); le azioni come le prove 31-60 (`p011.costi_per`: metà "
     "dello scarto misurato di ogni titolo, mezzo punto base di slittamento, Interactive Brokers «fisso»). I costi doppi raddoppiano tutto "
     "(`Costi.raddoppiati`)."),
    ("* **I contanti al tasso dei buoni del Tesoro** (come le prove 58-60): ogni giorno la parte del conto in contanti alla chiusura prima "
     "(dal simulatore) per il DTB3 del giorno prima /360 per i giorni di calendario. Senza FRED il programma si ferma, prima di Yahoo e di "
     "Alpaca; senza lo SPY di Yahoo si ferma prima di Alpaca."),
    ("* **Oltre i contanti** (come le prove 59 e 60, con le loro funzioni): ogni Sharpe, il t, l'asticella e i trimestri sono sui "
     "rendimenti meno i contanti dello stesso giorno; le correlazioni restano sui rendimenti. Le serie salvate sono i rendimenti con i "
     "costi e con i contanti al tasso, sul periodo che decide."),
    ("* **L'asticella e l'ordine delle serie**: le 12 serie della prova (le sei parti e le sei miscele) si calcolano tutte prima "
     "dell'esame; ogni asticella usa lo stesso conto, cioè le serie salvate prima del lancio (senza le `P061_` di un lancio di prima) più "
     "tutte e 12 le serie della prova, compresa la candidata, come le prove 59 e 60 contavano la parte e la sua miscela. Così l'ordine in "
     "cui si salvano non cambia nessuna asticella. Il 1994-2015 dello SPY usa lo stesso conto."),
    ("* **Tenere lo SPY** è la chiusura rettificata di Yahoo sui giorni della serie (ogni rendimento sullo stesso intervallo di quello "
     "della strategia), anche per le 10 azioni (i giorni di Alpaca); un giorno senza il prezzo di Yahoo esce dal confronto."),
    ("* **Le stesse 10 tenute sempre** (da leggere): lo stesso simulatore e gli stessi cambi d'elenco con la regola sempre dentro (ogni "
     "titolo che entra ha un decimo, chi esce si vende, nessun riporto a un decimo), con i costi e con i contanti al tasso."),
    ("* **I trimestri**: quelli delle finestre di `METODO.md` dal 2016 (dal 1994 per il 1994-2015) che cominciano dal primo giorno della "
     "serie in poi (`p054.trimestri`, come le prove 59 e 60). **La soglia dello Sharpe corretto** è 0,80, con i gruppi che perdono di "
     "sicuro fuori dalla varianza; accanto il valore con tutti i gruppi."),
    ("* **Le letture**: «la parte dei giorni dentro» è la parte dei giorni con la regola dentro alla chiusura prima (per le 10 azioni la "
     "parte dei posti: titoli dell'elenco dentro diviso 10), accanto l'esposizione media (uno meno la parte in contanti alla chiusura "
     "prima); «le entrate l'anno» sono gli acquisti eseguiti nel periodo diviso gli anni (giorni / 252); i costi pagati sono le "
     "commissioni e lo scarto con lo slittamento del simulatore nel periodo (in dollari, con il capitale di 100'000 all'inizio del conto) "
     "e la differenza all'anno fra il rendimento medio senza costi e con i costi; marzo 2020 e il 2022 sono il mese e l'anno di "
     "calendario."),
]


# --- le tre regole (senza rete) ------------------------------------------------------------------------------------------------------
def canale(ch: pd.Series, n: int = CANALE) -> pd.Series:
    """S: dentro dalla chiusura che supera la più alta delle `n` chiusure prima, fuori da quella che scende sotto la più bassa; fra le
    due rotture si resta come si è; con meno di `n` + 1 chiusure fuori."""
    x = ch.to_numpy(float)
    prima = pd.Series(x).shift(1)
    alto, basso = prima.rolling(n).max().to_numpy(), prima.rolling(n).min().to_numpy()
    out, dentro = np.zeros(len(x), bool), False
    for i in range(n, len(x)):
        if x[i] > alto[i]:
            dentro = True
        elif x[i] < basso[i]:
            dentro = False
        out[i] = dentro
    return pd.Series(out, index=ch.index)


def media_semplice(ch: pd.Series, n: int) -> np.ndarray:
    """La media delle ultime `n` chiusure compresa quella del giorno (NaN con meno di `n`); ogni finestra sommata da capo."""
    x = ch.to_numpy(float)
    out = np.full(len(x), np.nan)
    if len(x) >= n:
        out[n - 1:] = sliding_window_view(x, n).sum(axis=1) / n
    return out


def media_200(ch: pd.Series, n: int = LUNGA) -> pd.Series:
    """M: dentro se la chiusura è sopra la media semplice delle ultime `n` chiusure (compresa quella del giorno), fuori se è sotto o
    uguale; con meno di `n` chiusure fuori."""
    m = media_semplice(ch, n)
    x = ch.to_numpy(float)
    return pd.Series(np.where(np.isnan(m), False, x > np.nan_to_num(m, nan=np.inf)), index=ch.index)


def rsi_wilder(ch: pd.Series, n: int = RSI_SEDUTE) -> pd.Series:
    """L'RSI di Wilder a `n` sedute: medie di Wilder (α = 1/n) dei guadagni e delle perdite di ogni giorno; il primo valore (alla
    chiusura `n` + 1) con la media semplice delle prime `n` variazioni. NaN prima."""
    x = ch.to_numpy(float)
    out = np.full(len(x), np.nan)
    d = np.diff(x)
    if len(d) < n:
        return pd.Series(out, index=ch.index)
    su, giu = np.maximum(d, 0.0), np.maximum(-d, 0.0)

    def valore(g: float, p: float) -> float:
        if p == 0:
            return 100.0 if g > 0 else 50.0
        return 100.0 - 100.0 / (1.0 + g / p)
    g, p = float(su[:n].mean()), float(giu[:n].mean())
    out[n] = valore(g, p)
    for k in range(n, len(d)):
        g, p = g + (su[k] - g) / n, p + (giu[k] - p) / n
        out[k + 1] = valore(g, p)
    return pd.Series(out, index=ch.index)


def connors(ch: pd.Series, n: int = LUNGA) -> pd.Series:
    """R: da fuori, dentro se l'RSI a 2 sedute è sotto 10 e la chiusura è sopra la media di 200; da dentro, fuori se la chiusura è
    sopra la media delle ultime 5 chiusure. Con meno di `n` chiusure fuori."""
    x = ch.to_numpy(float)
    lunga, corta, rsi = media_semplice(ch, n), media_semplice(ch, CORTA), rsi_wilder(ch).to_numpy()
    out, dentro = np.zeros(len(x), bool), False
    for i in range(n - 1, len(x)):
        if dentro:
            dentro = not x[i] > corta[i]
        else:
            dentro = bool(rsi[i] < RSI_SOTTO and x[i] > lunga[i])
        out[i] = dentro
    return pd.Series(out, index=ch.index)


REGOLE: dict[str, Callable[[pd.Series], pd.Series]] = {"S": canale, "M": media_200, "R": connors}


def stati_di(rett: Mapping[str, pd.Series], regola: Callable[[pd.Series], pd.Series]) -> dict[str, dict[date, bool]]:
    """Lo stato della regola alla chiusura di ogni giorno di ogni titolo, su tutta la sua storia (anche fuori dall'elenco)."""
    out = {}
    for s, x in rett.items():
        x = x.dropna().sort_index()
        out[s] = dict(zip(x.index, (bool(v) for v in regola(x).to_numpy())))
    return out


# --- la strategia nel simulatore (senza rete) -----------------------------------------------------------------------------------------
def giorni_ny(df: pd.DataFrame) -> np.ndarray:
    idx = df.index
    if isinstance(idx, pd.DatetimeIndex):
        return np.array((idx.tz_convert(NY) if idx.tz is not None else idx).date)
    return np.array(list(idx))


def strategia(elenco_di: Callable[[date], Sequence[str]], stati: Mapping[str, Mapping[date, bool]],
              chiusure: Mapping[str, Mapping[date, float]], dopo: Mapping[date, date], posti: int, quota: float = QUOTA,
              registro: dict | None = None):
    """Alla chiusura di `giorno`: voluti i titoli dell'elenco del giorno di borsa dopo (`elenco_di`) con la regola dentro a questa
    chiusura; si vende chi è in mano e non è voluto, si compra chi è voluto e non è in mano, con le azioni intere per `quota` / `posti`
    del valore del conto (alla chiusura), senza leva: al più quelle che i contanti pagano (vedi AMBIGUITA)."""
    reg = registro if registro is not None else {}
    for k in CONTATORI:
        reg.setdefault(k, 0)

    def decidi(giorno, storia, stato):
        prossimo = dopo.get(giorno)
        if prossimo is None:
            return []
        elenco = list(elenco_di(prossimo))
        v, cassa, ordini = stato.valore(), stato.contanti, []
        for s in sorted(stato.azioni):
            q = stato.azioni[s]
            if q <= 0:
                continue
            p = chiusure.get(s, {}).get(giorno)
            if s not in elenco:
                ordini.append((s, Ordine(-q, "mercato", etichetta="fuori dall'elenco")))
            elif p is not None and not stati.get(s, {}).get(giorno, False):
                ordini.append((s, Ordine(-q, "mercato", etichetta="regola fuori")))
            else:
                continue
            cassa += q * (p if p is not None else stato.ultimo_prezzo.get(s, 0.0))
        for s in elenco:
            p = chiusure.get(s, {}).get(giorno)
            if stato.azioni.get(s, 0.0) or p is None or not stati.get(s, {}).get(giorno, False):
                continue
            voluto = int(quota * v / posti / p)
            n = min(voluto, int(max(cassa, 0.0) / (p * (1 + MARGINE))))
            if 0 < n < voluto:
                reg["ridotti"] += 1
            if n <= 0:
                reg["non comprati"] += 1
                continue
            ordini.append((s, Ordine(n, "mercato", etichetta="entra")))
            cassa -= n * p * (1 + MARGINE)
        return ordini
    return decidi


def conto(barre: Mapping[str, pd.DataFrame], stati: Mapping[str, Mapping[date, bool]], elenco_di: Callable[[date], Sequence[str]],
          posti: int, costi: Mapping[str, Costi], tassi: pd.Series, dal: date, al: date, varianti=VARIANTI) -> dict:
    """Il simulatore con le tre varianti di costo; i rendimenti dal valore del conto, tagliati da `dal` ad `al`, con i contanti a zero
    (`zero`) e al tasso dei buoni del Tesoro (`g`, l'esame)."""
    chiusure = {s: dict(zip(giorni_ny(b), b["close"].to_numpy(float))) for s, b in barre.items()}
    cal = sorted(set().union(*[set(x) for x in chiusure.values()]))
    dopo = dict(pairwise(cal))
    simula = con_la_cassa(simula_conto)
    out, zero, g, reg = {}, {}, {}, {}
    for nome, fn in varianti:
        reg[nome] = {}
        r = simula(dict(barre), strategia(elenco_di, stati, chiusure, dopo, posti, registro=reg[nome]),
                   {s: fn(costi[s]) for s in barre}, capitale=CAPITALE, liquida_dopo=LIQUIDA_DOPO)
        v = r.valore
        z = (v / v.shift(1) - 1).dropna()
        z = z[(z.index >= dal) & (z.index <= al)]
        out[nome], zero[nome], g[nome] = r, z, con_i_contanti(z, r.cassa, tassi)
    return {"out": out, "zero": zero, "g": g, "registro": reg, "cal": cal, "dopo": dopo, "stati": stati, "elenco_di": elenco_di,
            "posti": posti}


# --- le fonti dei dati -----------------------------------------------------------------------------------------------------------------
@dataclass
class Fonti:
    spy: Callable[[], pd.DataFrame]                                    # le barre al giorno di Yahoo, con «rettificata» e «dividendo»
    universo: Callable[[], pd.DataFrame]                               # mese, posizione, simbolo
    azioni: Callable[[list[str]], tuple[dict, dict, list[str]]]        # barre, chiusure rettificate, titoli senza prezzi


def fermata(cosa: str, e: Exception) -> SystemExit:
    return SystemExit(f"prova 61 fermata: {cosa} non è disponibile ({type(e).__name__}: {str(e)[:150]}). L'esame non si fa senza: "
                      "rilanciare il lavoro quando la fonte risponde.")


def tassi_dei_buoni(finta: bool = False) -> tuple[pd.Series, str]:
    """Il DTB3 di FRED (`dtb3` della prova 54) e la fonte; senza FRED, o se non copre il 1993-2024, ci si ferma: l'esame non si fa con i
    contanti a zero. Nella prova locale (`finta`) un DTB3 finto al 2% fisso, senza chiedere niente a FRED."""
    if finta:
        return (pd.Series(2.0, index=[d.date() for d in pd.bdate_range("1990-01-02", "2026-12-31")]),
                "DTB3 finto al 2% fisso (FRED non interrogato)")
    try:
        t = dtb3()
        if t.empty or t.index.min() > AVVIO["studio"] or t.index.max() < FINO - timedelta(days=10):
            raise ValueError(f"il DTB3 non copre il 1993-2024 (dal {t.index.min() if not t.empty else '—'} al "
                             f"{t.index.max() if not t.empty else '—'})")
    except Exception as e:                              # qualsiasi errore della rete o del file: ci si ferma
        raise fermata("il tasso dei buoni del Tesoro (DTB3 di FRED)", e) from e
    return t, f"DTB3 di FRED dal {t.index.min()} al {t.index.max()}"


def spy_barre(dal: str, al: str) -> pd.DataFrame:
    from stock.dati import yahoo
    return yahoo.prezzi("SPY", dal, al)


def spy_storia() -> pd.DataFrame:
    """Le barre al giorno dello SPY di Yahoo dal 1993 al 2024 (mai oltre il 31 dicembre 2024); senza Yahoo ci si ferma."""
    try:
        x = spy_barre(AVVIO["studio"].isoformat(), FINO.isoformat())
        g = giorni_ny(x)
        x = x[g <= FINO]
        if x.empty or g.min() > date(1993, 3, 1) or g.max() < FINO - timedelta(days=10) or x["rettificata"].isna().any():
            raise ValueError("lo SPY di Yahoo non copre il 1993-2024")
    except Exception as e:                              # qualsiasi errore della rete o del file: ci si ferma
        raise fermata("lo SPY di Yahoo", e) from e
    return x


def universo() -> pd.DataFrame:
    """Le 10 azioni di allora, mese per mese (con il simbolo di oggi per chi l'ha cambiato, come la prova 23)."""
    u = pd.read_csv(UNIVERSO)
    u["simbolo"] = u["simbolo"].replace(RINOMINATI)
    return u


def prezzi_veri(simboli: list[str]) -> tuple[dict, dict, list[str]]:
    """Le barre al giorno di Alpaca dalla prima data che ha (chieste dal 2010) al 31 dicembre 2024, in un archivio a parte fuori dal
    repository; un titolo con un errore passeggero ferma la prova (i file già scaricati restano)."""
    try:
        rimandati = scarica(simboli, TIPI["raw"], TIPI["az"], None, dal=ALPACA_DAL, al=ALPACA_AL)
    except Exception as e:                              # qualsiasi errore della rete: ci si ferma
        raise fermata("Alpaca (le barre al giorno delle 10 azioni)", e) from e
    if rimandati:
        raise SystemExit(f"prova 61 fermata: errori passeggeri di Alpaca per {', '.join(rimandati)}; i file già scaricati restano: "
                         "rilanciare il lavoro.")
    barre, rett, senza = {}, {}, []
    for s in simboli:
        try:
            barre[s], rett[s], _ = prepara_titolo(s, FINO, TIPI["raw"], TIPI["az"])
            if barre[s].empty:
                raise ValueError("nessuna barra")
        except Exception as e:  # noqa: BLE001 — titolo senza prezzi: si conta
            barre.pop(s, None)
            rett.pop(s, None)
            senza.append(f"{s} ({type(e).__name__})")
    return barre, rett, senza


def fonti_vere() -> Fonti:
    return Fonti(spy_storia, universo, prezzi_veri)


FESTE_FINTE = {(1, 1), (7, 4), (12, 25)}
INIZI_FINTI = {"PLTR": date(2020, 9, 30), "MRNA": date(2018, 12, 7)}
SENZA_FINTO = "AGN"
FRAZIONAMENTO_FINTO = ("AAPL", date(2020, 8, 31), 4.0)


def fonti_finte(seme: int = 61) -> Fonti:
    """Solo per la prova locale e i test, senza rete: giorni feriali senza tre feste; lo SPY dal 29 gennaio 1993 con un dividendo ogni
    trimestre (la chiusura come scambiata scende del dividendo, la rettificata no); le azioni dell'elenco vero (`dieci_di_allora.csv`,
    nessun prezzo) con prezzi a caso dal 4 gennaio 2016, PLTR e MRNA da più tardi, AGN senza prezzi, AAPL con un frazionamento 4:1."""
    rng = np.random.default_rng(seme)
    cal = [d.date() for d in pd.bdate_range("1993-01-29", FINO.isoformat()) if (d.month, d.day) not in FESTE_FINTE]
    n = len(cal)
    r = rng.normal(0.0003, 0.011, n)
    close, div = np.empty(n), np.zeros(n)
    close[0] = 44.0
    for i in range(1, n):
        d = cal[i]
        if d.month in (3, 6, 9, 12) and 15 <= d.day <= 21 and d.weekday() == 4:
            div[i] = 0.004 * close[i - 1]
        close[i] = close[i - 1] * np.exp(r[i]) - div[i]
    tr = np.r_[1.0, np.cumprod((close[1:] + div[1:]) / close[:-1])]
    apertura = np.r_[close[0], close[:-1]] * (1 + rng.normal(0, 0.003, n))
    spy_df = pd.DataFrame({"open": apertura, "high": np.maximum(apertura, close) * 1.002, "low": np.minimum(apertura, close) * 0.998,
                           "close": close, "volume": 1e6, "rettificata": tr * close[-1] / tr[-1], "dividendo": div,
                           "frazionamento": 1.0}, index=pd.DatetimeIndex([pd.Timestamp(d) for d in cal]).tz_localize(NY))
    cal_az = [d for d in cal if d >= date(2016, 1, 4)]

    def azioni(simboli: list[str]) -> tuple[dict, dict, list[str]]:
        barre, rett, senza = {}, {}, []
        for k, s in enumerate(sorted(simboli)):
            if s == SENZA_FINTO:
                senza.append(f"{s} (FileNotFoundError)")
                continue
            giorni = [d for d in cal_az if d >= INIZI_FINTI.get(s, cal_az[0])]
            m = len(giorni)
            x = np.random.default_rng(seme + k).normal(0.0005, 0.02, m)
            aggiustata = (20 + 80 * rng.random()) * np.exp(np.cumsum(x))
            fattore = np.ones(m)
            fr = np.ones(m)
            if s == FRAZIONAMENTO_FINTO[0]:
                j = giorni.index(FRAZIONAMENTO_FINTO[1])
                fattore[:j], fr[j] = FRAZIONAMENTO_FINTO[2], FRAZIONAMENTO_FINTO[2]
            ch = aggiustata * fattore
            ap = np.r_[ch[0], ch[:-1] / fr[1:]] * (1 + rng.normal(0, 0.003, m))       # l'apertura dopo il frazionamento: divisa
            t = pd.DatetimeIndex([pd.Timestamp(d) + pd.Timedelta(hours=5) for d in giorni]).tz_localize("UTC")
            barre[s] = pd.DataFrame({"open": ap, "high": np.maximum(ap, ch) * 1.003, "low": np.minimum(ap, ch) * 0.997, "close": ch,
                                     "dividendo": 0.0, "frazionamento": fr}, index=t)
            rett[s] = pd.Series(aggiustata, index=pd.Index(giorni))
        return barre, rett, senza
    return Fonti(lambda: spy_df, universo, azioni)


# --- il calcolo -----------------------------------------------------------------------------------------------------------------------
def calcola(finta: bool = False) -> dict:
    tassi, fonte_tassi = tassi_dei_buoni(finta)          # prima di Yahoo e di Alpaca: senza FRED ci si ferma subito
    f = fonti_finte() if finta else fonti_vere()
    return {**calcola_con(f, tassi), "tassi": tassi, "fonte_tassi": fonte_tassi}


def elenchi_del_mese(u: pd.DataFrame) -> dict[str, list[str]]:
    """Per ogni mese («AAAA-MM») i simboli dell'elenco nell'ordine della posizione (1 = il più scambiato)."""
    return {m: list(x.sort_values("posizione")["simbolo"]) for m, x in u.groupby("mese")}


def calcola_con(f: Fonti, tassi: pd.Series) -> dict:
    sb = f.spy()                                         # prima Yahoo, poi Alpaca: senza lo SPY ci si ferma prima di Alpaca
    gs = giorni_ny(sb)
    sb, gs = sb[gs <= FINO], gs[gs <= FINO]
    rett_spy = pd.Series(sb["rettificata"].to_numpy(float), index=pd.Index(gs))
    barre_spy = sb[["open", "high", "low", "close", "dividendo", "frazionamento"]]
    u = f.universo()
    simboli = sorted(u["simbolo"].unique())
    barre, rett, senza = f.azioni(simboli)
    elenchi = elenchi_del_mese(u)

    def elenco_dieci(d: date) -> list[str]:
        return elenchi.get(f"{d:%Y-%m}", [])

    def elenco_spy(d: date) -> tuple[str]:
        return ("SPY",)
    giorni_az = sorted(set().union(*[set(giorni_ny(b)) for b in barre.values()]))
    primo = min(d for d in giorni_az if d >= DIECI_DAL)
    avvio = max(d for d in giorni_az if d < primo)       # l'ultimo giorno di borsa di aprile 2016: la prima decisione
    barre_dieci = {s: b[giorni_ny(b) >= avvio] for s, b in barre.items()}
    barre_dieci = {s: b for s, b in barre_dieci.items() if len(b)}
    costi_dieci = costi_per(sorted(barre_dieci), scarti_misurati(ESITO_SCARTI), 1)
    parti, studio = {}, {}
    for regola, fn in REGOLE.items():
        st_spy = stati_di({"SPY": rett_spy}, fn)
        for camp, (dal, al) in CAMPIONI.items():
            m = (gs >= AVVIO[camp]) & (gs <= al)
            p = conto({"SPY": barre_spy[m]}, st_spy, elenco_spy, 1, {"SPY": COSTI_SPY}, tassi, dal, al)
            sp = sui_giorni(rett_spy, p["cal"])[0]
            p["spy"] = sp[(sp.index >= dal) & (sp.index <= al)]
            p.update(regola=regola, insieme="SPY", campione=camp, trimestri_dal=TRIMESTRI_DAL[camp])
            (parti if camp == "ricerca" else studio)[nome_serie(regola, "SPY")] = p
        st = stati_di(rett, fn)
        p = conto(barre_dieci, st, elenco_dieci, POSTI, costi_dieci, tassi, primo, FINO)
        sp = sui_giorni(rett_spy, p["cal"])[0]
        p["spy"] = sp[(sp.index >= primo) & (sp.index <= FINO)]
        p.update(regola=regola, insieme="dieci", campione="ricerca", trimestri_dal=TRIMESTRI_DAL["ricerca"])
        parti[nome_serie(regola, "dieci")] = p
    sempre = {s: {d: True for d in x.index} for s, x in rett.items()}
    tenere = conto(barre_dieci, sempre, elenco_dieci, POSTI, costi_dieci, tassi, primo, FINO, varianti=VARIANTI[:1])
    storia = {s: (x.index.min(), x.index.max(), len(x)) for s, x in rett.items()}
    return {"parti": parti, "studio": studio, "tenere": tenere, "simboli": simboli, "senza": senza, "storia": storia,
            "senza_storia": senza_storia(elenchi, rett), "elenchi": elenchi, "primo": primo, "avvio": avvio,
            "spy_dal": gs.min(), "spy_al": gs.max(), "giorni_spy": len(gs)}


def senza_storia(elenchi: Mapping[str, Sequence[str]], rett: Mapping[str, pd.Series]) -> dict[str, int]:
    """Quanti titolo-mesi dell'elenco non hanno, prima del primo giorno del mese, le chiusure che la regola chiede (51 per S, 200 per M
    e R): per la regola sono fuori (un titolo senza prezzi conta per tutte e tre)."""
    serve = {"S": CANALE + 1, "M": LUNGA, "R": LUNGA}
    out = dict.fromkeys(serve, 0)
    for mese, el in elenchi.items():
        inizio = date.fromisoformat(mese + "-01")
        for s in el:
            n = sum(1 for d in rett[s].index if d < inizio) if s in rett else 0
            for r, k in serve.items():
                out[r] += n < k
    return out


def nome_serie(regola: str, insieme: str, miscela: bool = False) -> str:
    return f"P061_{regola}_{insieme}" + ("_miscela" if miscela else "")


def serie_nuove(parti: Mapping[str, dict], miscela: pd.Series) -> dict[str, pd.Series]:
    """Le 12 serie della prova: le sei parti (con i costi e i contanti al tasso, sul periodo che decide) e le sei miscele nuove (3/4 la
    miscela della prova 25, 1/4 la parte, sui giorni in comune)."""
    out = {}
    for nome, p in parti.items():
        gc = p["g"]["costi"]
        comuni = miscela.index.intersection(gc.index)
        out[nome] = gc
        out[nome + "_miscela"] = 0.75 * miscela.loc[comuni] + 0.25 * gc.loc[comuni]
    return out


def esami(c: dict, tutte: Mapping[str, pd.Series], tassi: pd.Series) -> dict:
    """L'esame da sola e quello della miscela di ogni parte, e lo stesso esame da sola dello SPY nel 1994-2015 (da leggere): tutto
    oltre i contanti, con lo stesso conto delle serie (`tutte`, passate da `oltre_i_contanti`)."""
    tutte_o = oltre(tutte, tassi)
    miscela = tutte["P025_miscela"]
    for p in c["parti"].values():
        p["e"] = esame_da_sola(p["g"], p["spy"], tutte_o, tassi, p["trimestri_dal"], CHIUSO_DAL)
        p["mi"] = esame_miscela(p["g"]["costi"], p["g"]["costi doppi"], miscela, p["spy"], tassi)
    for p in c["studio"].values():
        p["e"] = esame_da_sola(p["g"], p["spy"], tutte_o, tassi, p["trimestri_dal"], date(2016, 1, 1))
    t = c["tenere"]
    t["o"] = oltre({"costi": t["g"]["costi"]}, tassi)["costi"]
    return tutte_o


# --- le letture e i testi ---------------------------------------------------------------------------------------------------------------
def letture(p: dict) -> dict:
    """Da leggere: la parte dei giorni (o dei posti) dentro, l'esposizione, le entrate l'anno, i costi pagati, marzo 2020 e il 2022."""
    gc = p["g"]["costi"]
    giorni = list(gc.index)
    prima = {b: a for a, b in p["dopo"].items()}
    r = p["out"]["costi"]
    cassa = pd.Series(r.cassa, dtype=float)
    dentro = np.mean([sum(bool(p["stati"].get(s, {}).get(prima[d], False)) for s in p["elenco_di"](d)) / p["posti"] for d in giorni])
    esposizione = float(np.mean([1 - float(cassa.get(prima[d], 1.0)) for d in giorni]))
    es = r.esecuzioni
    es = es[(es["giorno"] >= giorni[0]) & (es["giorno"] <= giorni[-1])]
    anni = len(giorni) / 252
    z = p["zero"]
    sp = p["spy"]

    def nel(x: pd.Series, anno: int, mese: int | None = None) -> float:
        m = [d.year == anno and (mese is None or d.month == mese) for d in x.index]
        return tot(x[m]) if any(m) else float("nan")
    reg = p["registro"]["costi"]
    return {"dentro": float(dentro), "esposizione": esposizione, "entrate": int((es["quantita"] > 0).sum()), "anni": anni,
            "commissioni": float(es["commissione"].sum()), "scarto": float(es["scarto"].sum()),
            "costo_anno": float((z["senza costi"].mean() - z["costi"].mean()) * 252) if "senza costi" in z else float("nan"),
            "marzo_2020": (nel(gc, 2020, 3), nel(sp, 2020, 3)), "anno_2022": (nel(gc, 2022), nel(sp, 2022)),
            "ridotti": reg.get("ridotti", 0), "non_comprati": reg.get("non comprati", 0), "rifiutati": r.rifiutati,
            "senza_barra": r.senza_barra, "liquidati": len(r.liquidati), "rimandate": r.uscite_rimandate}


def titolo(p: dict) -> str:
    anni = "2016-2024 (decide)" if p["campione"] == "ricerca" else "1994-2015 (gli anni degli studi: si legge)"
    return f"{NOMI_REGOLE[p['regola']]}, {INSIEMI[p['insieme']]}, {anni}"


def tabella(p: dict) -> list[str]:
    g, e, sp = p["g"], p["e"], p["spy"]
    go, ast, gc = e["go"], e["ast"], g["costi"]
    le = letture(p)
    anni, anni_spy = per_anno(gc), per_anno(sp)
    posti = "dei posti" if p["insieme"] == "dieci" else "dei giorni"
    righe = [f"| {titolo(p)} | La strategia | Tenere lo SPY |", "|---|---|---|",
             f"| Giorni | {len(gc)} ({gc.index.min()} → {gc.index.max()}) | {len(sp)} |",
             (f"| Guadagno totale senza costi / con i costi / costi doppi | {tot(g['senza costi']):+.1%} / {tot(gc):+.1%} / "
              f"{tot(g['costi doppi']):+.1%} | {tot(sp):+.1%} |"),
             (f"| **1.** Sharpe annuo oltre i contanti, con i costi | **{sr(go['costi']):.2f}** (senza costi {sr(go['senza costi']):.2f}) "
              f"| {sr(e['spy_o']):.2f} |"),
             (f"| **2.** Sharpe corretto (soglia {asticella.SOGLIA:.2f}) | {ast['sharpe_corretto']:.2f} (lo Sharpe annuo del migliore fra "
              f"prove senza vantaggio {ast['soglia_giornaliera'] * np.sqrt(252):.2f}; gruppi {ast['gruppi']}, di cui "
              f"{ast['gruppi_perdenti']} perdenti fuori dalla varianza; con tutti i gruppi nella varianza "
              f"{ast['sharpe_corretto_tutti']:.2f}; t dello Sharpe {ast['t_sharpe']:.2f}) | — |"),
             f"| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | {sr(go['costi doppi']):.2f} | — |",
             (f"| **4.** Trimestri in guadagno oltre i contanti (60%) | {sum(x > 0 for x in e['q'])} su {len(e['q'])} ({e['quota']:.0%}) "
              "| — |"),
             (f"| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i "
              f"contanti a zero | {sr(gc):.2f} / {sr(g['senza costi']):.2f} / {sr(g['costi doppi']):.2f}; {sr(p['zero']['costi']):.2f} | "
              f"{sr(sp):.2f} |"),
             f"| Volatilità annua | {gc.std(ddof=1) * np.sqrt(252):.1%} | {sp.std(ddof=1) * np.sqrt(252):.1%} |",
             f"| Perdita massima dal picco | {dd(gc):.1%} | {dd(sp):.1%} |",
             (f"| La parte {posti} dentro; l'esposizione media | {le['dentro']:.1%}; {le['esposizione']:.1%} | 100% |"),
             (f"| Entrate l'anno (acquisti eseguiti) | {le['entrate'] / le['anni']:.1f} ({le['entrate']} in {le['anni']:.1f} anni) | — |"),
             (f"| I costi pagati (commissioni; scarto e slittamento; in rendimento l'anno) | {le['commissioni']:,.0f} $; "
              f"{le['scarto']:,.0f} $; {le['costo_anno']:.2%} | — |"),
             (f"| Anno per anno | {' '.join(f'{y}: {x:+.1%}' for y, x in anni.items())} | "
              f"{' '.join(f'{y}: {x:+.1%}' for y, x in anni_spy.items())} |")]
    if p["campione"] == "ricerca":
        righe.append(f"| Marzo 2020; il 2022 | {le['marzo_2020'][0]:+.1%}; {le['anno_2022'][0]:+.1%} | "
                     f"{le['marzo_2020'][1]:+.1%}; {le['anno_2022'][1]:+.1%} |")
    if p["insieme"] == "dieci":
        righe.append(f"| Entrate ridotte per i contanti; voluti e non comprati (giorni); ordini rifiutati; senza barra; uscite "
                     f"rimandate; liquidati | {le['ridotti']}; {le['non_comprati']}; {le['rifiutati']}; {le['senza_barra']}; "
                     f"{le['rimandate']}; {le['liquidati']} | — |")
    else:
        righe.append(f"| Ordini rifiutati (l'apertura troppo sopra la chiusura) | {le['rifiutati']} | — |")
    righe.append(f"| **Esito da sola** | **{esito(e['passa'])}** | |")
    return righe


def riga_miscela(mi: dict) -> str:
    return (f"**Per entrare nella miscela** (giorni in comune con la miscela della prova 25 dal {mi['comuni'].min()} al "
            f"{mi['comuni'].max()}, {len(mi['comuni'])}; tutto oltre i contanti): Sharpe della parte {mi['sr_parte']:.2f}, con i costi "
            f"doppi {mi['sr_parte2']:.2f}; correlazione con la miscela **{mi['corr']:.2f}** (soglia 0,3); miscela nuova (3/4 la miscela, "
            f"1/4 la parte) **{mi['sr_nuova']:.2f}** contro {mi['sr_miscela']:.2f} della miscela e {mi['sr_spy']:.2f} del tenere lo SPY; "
            f"**t dello Sharpe della parte {mi['t_parte']:.2f}, senza marzo 2020 {mi['t_senza']:.2f}** (soglia 1,3 tutti e due); "
            f"**miscela nuova più alta nel {mi['vinte']:.0%} dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della "
            f"miscela: {'entra (prima il revisore)' if mi['entra'] else 'non entra'}**")


def riga_tenere(p: dict, t: dict) -> str:
    """Per le 10 azioni: la strategia contro le stesse 10 tenute sempre (oltre i contanti)."""
    o = p["e"]["go"]["costi"]
    ds = confronti.differenza_sharpe(o, t["o"])
    return (f"* **Contro le stesse 10 tenute sempre** (oltre i contanti, {ds['giorni']} giorni): Sharpe {ds['sr_a']:.2f} contro "
            f"{ds['sr_b']:.2f}, differenza {ds['differenza_anno']:+.2f}, correlazione {ds['rho']:.2f}, z {ds['z']:.2f} (p a una coda "
            f"{ds['p']:.3f}).")


def righe_dei_dati(c: dict) -> list[str]:
    st = c["storia"]
    inizi = pd.Series({s: x[0] for s, x in st.items()})
    tardi = inizi[inizi > inizi.min()].sort_values()
    t = c["tenere"]
    tg = t["g"]["costi"]
    return [
        (f"* **Lo SPY**: {c['giorni_spy']} giorni di Yahoo dal {c['spy_dal']} al {c['spy_al']}; le regole dal primo giorno, i due conti "
         f"dal {AVVIO['ricerca']} e dal primo giorno di Yahoo."),
        (f"* **Le 10 azioni**: {len(c['simboli'])} titoli in {len(c['elenchi'])} mesi (dal {min(c['elenchi'])} al {max(c['elenchi'])}); "
         f"senza prezzi {len(c['senza'])}" + (f" ({', '.join(c['senza'])})" if c["senza"] else "")
         + f". La storia di Alpaca parte dal {inizi.min()} per {int((inizi == inizi.min()).sum())} titoli"
         + (f"; più tardi: {', '.join(f'{s} {d}' for s, d in tardi.items())}" if len(tardi) else "")
         + f". Il conto parte in contanti alla chiusura del {c['avvio']}, i primi ordini il {c['primo']}."),
        ("* **Titolo-mesi dell'elenco senza la storia che serve** al primo giorno del mese (fuori per la regola): "
         + "; ".join(f"{r} {n} su {sum(len(x) for x in c['elenchi'].values())}" for r, n in c["senza_storia"].items()) + "."),
        (f"* **Le stesse 10 tenute sempre** (un decimo a ogni entrata nell'elenco, con i costi e i contanti al tasso): guadagno "
         f"{tot(tg):+.1%}, Sharpe oltre i contanti {sr(t['o']):.2f} (grezzo {sr(tg):.2f}), volatilità "
         f"{tg.std(ddof=1) * np.sqrt(252):.1%}, perdita massima {dd(tg):.1%}; marzo 2020 "
         f"{tot(tg[[d.year == 2020 and d.month == 3 for d in tg.index]]):+.1%}, il 2022 "
         f"{tot(tg[[d.year == 2022 for d in tg.index]]):+.1%}; entrate ridotte per i contanti {t['registro']['costi'].get('ridotti', 0)}."),
    ]


def riga_sintesi(nome: str, p: dict) -> str:
    e = p["e"]
    mi = p.get("mi")
    return (f"| {nome} | {sr(e['go']['costi']):.2f} | {sr(e['spy_o']):.2f} | {e['ast']['sharpe_corretto']:.2f} | "
            f"{sr(e['go']['costi doppi']):.2f} | {e['quota']:.0%} | **{esito(e['passa'])}** | "
            + (f"{mi['corr']:.2f} / {mi['t_parte']:.2f} / {mi['vinte']:.0%} | **{esito(mi['entra'])}** |" if mi else "— | — |"))


def testo_risultati(c: dict, tutte: Mapping[str, pd.Series]) -> list[str]:
    parti, studio = c["parti"], c["studio"]
    blocchi = []
    for nome, p in list(parti.items()):
        blocchi += [f"### {nome}", "", *tabella(p), "", *confronti.righe(p["e"]["go"]["costi"], p["e"]["spy_o"])]
        if p["insieme"] == "dieci":
            blocchi.append(riga_tenere(p, c["tenere"]))
        blocchi += ["", riga_miscela(p["mi"]), ""]
    blocchi_studio = []
    for nome, p in studio.items():
        blocchi_studio += [f"### {nome}, 1994-2015", "", *tabella(p), "", *confronti.righe(p["e"]["go"]["costi"], p["e"]["spy_o"]), ""]
    passa = [n for n, p in parti.items() if p["e"]["passa"] or p["mi"]["entra"]]
    return [
        "# Prova 61 — risultati", "",
        (f"Calcolato da `python -m stock.prove.p061` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
         f"`P061_indicatori_dei_trader.md` (committate prima). Lo SPY di Yahoo (barre al giorno e chiusura rettificata), le 10 azioni di "
         f"allora con i prezzi di Alpaca, {c['fonte_tassi']} (i contanti del conto al tasso, il valore del giorno prima /360 per giorno di "
         f"calendario). **Ogni Sharpe, il t, i trimestri e l'asticella sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto "
         f"dell'asticella: {len(tutte)} serie, tutte oltre i contanti (le serie salvate prima del lancio più le 12 della prova)."), "",
        "**Le ambiguità chiuse così** (scelte nel programma prima della prima esecuzione):", "", *AMBIGUITA, "",
        "## I dati", "", *righe_dei_dati(c), "",
        "## In breve", "",
        ("| Serie | Sharpe oltre i contanti, con i costi | SPY | Sharpe corretto | Costi doppi | Trimestri | Da sola | Miscela: corr / t / "
         "campionamenti | Miscela |"), "|---|---|---|---|---|---|---|---|---|",
        *(riga_sintesi(n, p) for n, p in parti.items()), *(riga_sintesi(n + " (1994-2015, si legge)", p) for n, p in studio.items()), "",
        "## L'esame da sola e quello della miscela (2016-2024; le 10 azioni da maggio 2016)", "", *blocchi,
        "## Lo SPY nel 1994-2015 con lo stesso esame (da leggere: sono gli anni degli studi)", "", *blocchi_studio,
        "## Esito", "",
        *(f"* **{n}**: da sola {esito(p['e']['passa'])}; miscela {'entra (prima il revisore)' if p['mi']['entra'] else 'non entra'}."
          for n, p in parti.items()), "",
        (f"Passano un esame: {', '.join(passa)}. Prima il revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre "
         "2026) una volta: la famiglia «indicatori sul prezzo» non l'ha mai usato." if passa else
         "Nessuna delle sei serie passa un esame: la famiglia «indicatori sul prezzo» non apre il periodo chiuso."), "",
        "Nel conto: 12 prove (3 regole × 2 insiemi, ciascuna da sola e per la miscela)."]


def main(finta: bool = False):
    c = calcola(finta)
    tassi = c["tassi"]
    prima = {k: v for k, v in carica_serie().items() if not k.startswith("P061_")}
    nuove = serie_nuove(c["parti"], prima["P025_miscela"])
    if finta:                                                  # nella prova locale niente si scrive: le 12 serie in memoria
        tutte = {**prima, **nuove}
    else:
        for k, v in nuove.items():
            salva_serie(k, v)
        salvate = carica_serie()
        tutte = {k: salvate[k] for k in [*prima, *nuove]}
    esami(c, tutte, tassi)
    corto = [f"{n}: Sharpe {sr(p['e']['go']['costi']):.2f} (SPY {sr(p['e']['spy_o']):.2f}), corretto "
             f"{p['e']['ast']['sharpe_corretto']:.2f}, doppi {sr(p['e']['go']['costi doppi']):.2f}, trimestri {p['e']['quota']:.0%} → "
             f"{esito(p['e']['passa'])}; miscela corr {p['mi']['corr']:.2f}, t {p['mi']['t_parte']:.2f}, {p['mi']['vinte']:.0%} → "
             f"{esito(p['mi']['entra'])}" for n, p in c["parti"].items()]
    corto += [f"{n} 1994-2015 (si legge): Sharpe {sr(p['e']['go']['costi']):.2f} (SPY {sr(p['e']['spy_o']):.2f}) → "
              f"{esito(p['e']['passa'])}" for n, p in c["studio"].items()]
    if finta:
        print(f"PROVA LOCALE con dati finti, senza rete (FRED, Yahoo e Alpaca non interrogati; {c['fonte_tassi']}): non è il risultato, "
              "nessun file scritto.")
        print("\n".join(corto))
        return
    RISULTATI.write_text("\n".join(testo_risultati(c, tutte)) + "\n")
    print("\n".join(corto + [f"risultati in {RISULTATI.name}"]))


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)
