"""Prova 70 — le azioni lotteria: comprate le azioni dell'S&P 500 con il salto in su più piccolo del mese, vendute allo scoperto quelle
con il salto più grande, ogni fine mese (idea I113; Bali, Cakici e Whitelaw 2011).

    python -m stock.prove.p070            # servono le chiavi di Alpaca e il DTB3 di FRED: gira su GitHub (azioni-ricerca, prova=p070)
    python -m stock.prove.p070 --finta    # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)

Regole: `P070_azioni_lotteria.md` (scritte e committate prima del calcolo). La composizione dell'indice: `dati/P028_membri.csv.gz`; i
prezzi al giorno di Alpaca con il simbolo di allora, fuori dal repository. La forma è quella delle prove 31 e 60 (il simulatore, i costi
con il prestito, le tre varianti di costo, i titoli che spariscono chiusi dopo 5 giorni senza barra); i contanti del conto al tasso dei
buoni del Tesoro (`riesame_contanti.con_la_cassa`, `p058.con_i_contanti`); ogni Sharpe, il t, i trimestri e l'asticella oltre i contanti
(`p059.esame_da_sola` ed `esame_miscela`); le tre letture accanto (`simulatore/confronti.py`). **Il periodo chiuso resta chiuso**: tutto
quello che viene dal 1° gennaio 2025 in poi si toglie appena letto e si controlla (`senza_il_periodo_chiuso`, `controlla_fino`). Nel
repository vanno solo i risultati e le serie dei rendimenti, mai un prezzo. Nel conto: 2 prove (la strategia e la miscela).
"""
from __future__ import annotations

import bisect
import math
import sys
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, timedelta
from itertools import pairwise

import numpy as np
import pandas as pd

from stock.dati import alpaca, archivio, controlli
from stock.dati.integrazioni import azioni_complete
from stock.prove.p001 import CAPITALE, QUI, carica_serie, salva_serie
from stock.prove.p003 import prepara_titolo, rendimenti, scarti_misurati
from stock.prove.p011 import costi_per
from stock.prove.p027 import scarica
from stock.prove.p028 import decisioni as fine_mese
from stock.prove.p028 import ritorno
from stock.prove.p031 import LEVA_PER_IL_CAMBIO, LIQUIDA_DOPO, PRESTITO, conti, strategia
from stock.prove.p032 import t_di
from stock.prove.p035 import dd, sr, tot
from stock.prove.p054 import dtb3
from stock.prove.p055 import arrotondamento, giro, pesi_voluti
from stock.prove.p056 import media_t
from stock.prove.p058 import con_i_contanti
from stock.prove.p059 import esame_da_sola, esame_miscela, esito, oltre, per_anno
from stock.prove.p060 import tabella
from stock.prove.riesame_contanti import con_la_cassa
from stock.simulatore import confronti
from stock.simulatore.costi import Costi
from stock.simulatore.motore import Ordine
from stock.simulatore.portafoglio import simula_conto

FINO = date(2024, 12, 31)                # l'ultimo giorno che si usa: dal 1° gennaio 2025 è il periodo chiuso
CHIUSO_DAL = date(2025, 1, 1)
CALENDARIO_DAL = date(2015, 11, 2)       # i giorni di borsa dal novembre 2015, come le barre di Alpaca (`p027.DAL`)
PRIMA_DECISIONE = date(2016, 1, 1)       # la prima decisione è la fine di gennaio 2016: si tiene da febbraio 2016
ULTIMA_DECISIONE = date(2024, 11, 30)    # l'ultima è la fine di novembre 2024: si tiene fino al 31 dicembre 2024
QUOTA, MASSIMO, MINIMO = 0.2, 50, 100    # il 20% per parte, al massimo 50; con meno di 100 titoli con il salto, niente
RENDIMENTI_MINIMI = 15                   # almeno 15 rendimenti di un giorno nel mese
SALTI_LETTURA = 5                        # da leggere: la media dei 5 salti più grandi del mese
ANNI_A_PARTE = (2020, 2022)
TIPI = {"raw": "1Day_allora", "az": "azioni_allora", "asof": "-"}
ESITO_SCARTI = QUI.parent / "dati" / "ESITO_CONTROLLI_UNIVERSO.md"
RISULTATI = QUI / "P070_risultati.md"
NOME, NOME_MISCELA = "P070_lotteria", "P070_miscela"
TRIMESTRI_DAL = date(2016, 1, 1)
FUORI = ("senza prezzi", "senza la barra della decisione", "meno di 15 rendimenti")
QUOTA_FRAZIONI = 1.0                     # da leggere: con le frazioni di azione la regola scritta alla lettera, 50% e 50%
SOGLIA_LATI = 0.02                       # da leggere: l'avviso se i pesi veri dei due lati differiscono di più di 2 punti
AMBIGUITA = [
    ("* **I titoli e i giorni**: la composizione dell'S&P 500 di fine mese di `dati/P028_membri.csv.gz` (fja05680/sp500, con i cambi di "
     "simbolo) e i prezzi al giorno di Alpaca con il simbolo di allora, come la prova 31 (e le 39, 41, 55, 56 e 60). I giorni della "
     "decisione sono le date di quel file (l'ultimo giorno di borsa di ogni mese) dal 29 gennaio 2016 al 29 novembre 2024; il 31 dicembre "
     "2024 è solo la fine. I giorni di borsa sono quelli del calendario di Alpaca (come la prova 12) dal 2 novembre 2015 al 31 dicembre "
     "2024, chiesti solo fino a lì: le barre dello SPY in archivio possono cominciare il 4 gennaio 2016, e il primo rendimento di gennaio "
     "2016 vuole la chiusura del 31 dicembre 2015. **Il periodo "
     "chiuso**: barre, chiusure rettificate, giorni, composizione e SPY con la data dal 1° gennaio 2025 in poi si tolgono appena letti, e "
     "un controllo ferma la prova se ne resta uno (le righe tolte si contano sotto)."),
    ("* **Il rendimento di un giorno** è la chiusura rettificata (dividendi, frazionamenti e scissioni, `p003.prepara_titolo`, come la prova "
     "12) di un giorno di borsa divisa per quella del giorno di borsa prima, meno 1, **solo se il titolo ha tutte e due le chiusure**: dopo "
     "un giorno senza la barra (sospeso, buco dei dati) il rendimento su più giorni non è di un giorno e non si conta. «Il mese che "
     "finisce»: i rendimenti con la data nel mese della decisione, fino al giorno della decisione compreso; il primo è dalla chiusura "
     "dell'ultimo giorno di borsa del mese prima. «Almeno 15 rendimenti» e «la barra del giorno della decisione» si contano così; chi resta "
     "fuori si conta per motivo (senza prezzi, senza la barra della decisione, meno di 15 rendimenti)."),
    ("* **La scelta**: fra i membri con il salto, per parte n = il numero dei titoli con il salto diviso 5, per difetto (il 20%), al massimo "
     "50; comprati gli n con il salto più piccolo, venduti gli n con il più grande, a pari valore in ordine alfabetico (come `p031.scegli`). "
     "Con meno di 100 titoli con il salto, alla decisione si chiude tutto e il mese si passa in contanti (al tasso dei buoni), come le prove "
     "31-60."),
    ("* **L'esecuzione**: il simulatore delle prove 31-60 (`p031.strategia`, `verso_pesi`): la decisione alla chiusura del giorno della "
     "decisione con i soli dati fino a quel giorno, gli ordini a mercato all'apertura del giorno di borsa dopo di ogni titolo; azioni "
     "intere, investito il 98% del valore (49% per parte, come le prove sorelle: le azioni intere si leggono sotto); prima le vendite, poi "
     "gli acquisti; il limite di un conto con margine, 2 volte il valore (un ordine oltre si rifiuta e si conta). Un titolo senza la barra "
     "il giorno dopo non si compra (si conta). Nessun ribilanciamento in mezzo al mese. La serie della strategia comincia dal primo ordine."),
    ("* **Le azioni intere e le frazioni** (dopo la revisione separata del 6 dicembre, prima della prima esecuzione): l'esame resta con "
     "le azioni intere e il 49% per parte, come le prove sorelle. Le azioni care (con 50 titoli per parte, sopra i 980 dollari restano "
     "a zero azioni) possono "
     "stare più spesso in un lato (le tranquille, comprate), e il conto resterebbe un po' venduto sul mercato. Per questo, da leggere: "
     "ogni mese il peso vero di ciascuna parte rifatto con il valore del conto e la chiusura della decisione (`p055.arrotondamento`), e "
     "la differenza comprati meno venduti, in media e in mediana sui mesi; **se una delle due supera 2 punti, i risultati scrivono un "
     "avviso** e l'esito non si accetta prima di aver letto quello con le frazioni. Sempre accanto, **l'esame rifatto con le frazioni di "
     "azione** (sola lettura, non cambia l'esito): la regola scritta alla lettera, il 50% del valore nei comprati e il 50% nei venduti a "
     "pesi uguali, con le quantità frazionarie (`strategia_frazionaria` e il simulatore con `frazionarie=True`: `verso_pesi` da solo "
     "tronca sempre all'azione intera), con i costi e con i costi doppi, la stessa chiusura del 31 dicembre, i contanti al tasso e le "
     "stesse quattro condizioni, con le stesse serie del conto nell'asticella (lì la strategia c'è con le azioni intere). Con le frazioni "
     "ogni posizione si riallinea al peso ogni mese (con le intere solo se cambia di almeno un'azione): più ordini, ciascuno con la "
     "commissione di Interactive Brokers (al massimo l'1% dell'ordine); il 50% invece del 49% quasi non cambia lo Sharpe oltre i contanti "
     "(cambia la scala, non la forma)."),
    ("* **I titoli che spariscono**, come la prova 31 (`liquida_dopo` 5): un titolo in mano senza barre per 5 giorni di borsa di fila si "
     "chiude all'ultima chiusura, senza costi, e si conta; i soldi restano in contanti fino alla decisione dopo."),
    ("* **La chiusura del 31 dicembre 2024**: le posizioni ancora aperte alla chiusura dell'ultimo giorno del conto si chiudono a quella "
     "chiusura **pagando i costi d'uscita** di un ordine a mercato (per ogni titolo metà scarto e slittamento sul valore, più la commissione "
     "di Interactive Brokers; doppi con i costi doppi, niente senza costi), tolti dal valore del conto di quella sera, cioè dall'ultimo "
     "rendimento (come la lettura prudente della prova 67)."),
    ("* **I costi** sono quelli della prova 31 (`p011.costi_per`): per i titoli con lo scarto misurato (`dati/ESITO_CONTROLLI_UNIVERSO.md`) "
     "metà della mediana misurata più 0,5 punti base di slittamento, per gli altri 5 punti base più 2 di slittamento (come scritto nella "
     "prova 11); Interactive Brokers «fisso»; il prestito dei venduti allo scoperto 0,5% l'anno, ogni notte (diviso 252) sul valore venduto "
     "alla chiusura, come il simulatore; i costi doppi raddoppiano tutto (`Costi.raddoppiati`: il prestito all'1%)."),
    ("* **I contanti al tasso dei buoni del Tesoro** (come la prova 60): ogni giorno in più la parte del conto in contanti alla chiusura "
     "prima (contanti diviso valore del conto, letti dal simulatore con `riesame_contanti.con_la_cassa`, compresi i soldi delle vendite allo "
     "scoperto) per il DTB3 del giorno prima /360 per i giorni di calendario. Senza FRED il programma si ferma. Per questa prova il DTB3 si "
     "legge solo fino al 31 dicembre 2024 (tagliato e controllato); **l'asticella** passa oltre i contanti tutte le serie del conto con il "
     "DTB3 intero, come le prove 59-68, perché alcune serie già salvate di altre prove hanno i giorni del periodo chiuso (le serie "
     "«chiuso» delle prove 2, 9, 14, 15, 19, 29 e 45): nessun dato di mercato del periodo chiuso entra nei conti di questa prova."),
    ("* **Oltre i contanti** (come le prove 59 e 60, con `esame_da_sola` ed `esame_miscela`): ogni Sharpe, il t, l'asticella e i trimestri "
     "sono sui rendimenti meno i contanti dello stesso giorno; le correlazioni restano sui rendimenti. Le serie salvate sono i rendimenti con "
     "i costi e con i contanti al tasso. **Tenere lo SPY** è lo SPY rettificato di Alpaca dal primo all'ultimo giorno della serie, come "
     "la prova 60 (`comprare_e_tenere`, qui con le barre dal 2025 tolte prima della rettifica: `spy_vero`)."),
    ("* **La miscela** è 3/4 la miscela della prova 25 e 1/4 la strategia con i costi, ogni giorno, sui giorni in comune; si salvano tutte "
     "e due le serie (`P070_lotteria`, `P070_miscela`), come le prove prima: nel conto 2 prove."),
    ("* **I trimestri**: si contano quelli delle finestre di `METODO.md` che cominciano dal primo giorno della serie in poi (`p054.trimestri` "
     "dal 1° gennaio 2016). **La soglia dello Sharpe corretto** è 0,80, con i gruppi che perdono di sicuro fuori dalla varianza (`METODO.md`, "
     "sezione 1); accanto il valore con tutti i gruppi nella varianza."),
    ("* **I lati da soli contro lo SPY** (da leggere): per ogni mese con le posizioni il guadagno medio del mese dopo dei comprati e quello "
     "dei venduti, a pesi uguali, da chiusura a chiusura (`ritorno` delle prove 28-60: un titolo che sparisce si ferma all'ultimo prezzo "
     "prima del buco), prima dei costi; lo SPY sugli stessi giorni; la media della differenza con il t, e il beta e l'alfa al mese della "
     "regressione sui mesi (minimi quadrati, t semplice). Per i venduti è il guadagno delle azioni vendute: il conto ne perde la metà."),
    ("* **I quinti** (da leggere): ogni mese con le posizioni, tutti i titoli con il salto ordinati dal salto più piccolo al più grande (a "
     "pari valore in ordine alfabetico) e divisi in cinque con i confini a k·n/5 per difetto; il guadagno medio del mese dopo di ogni quinto, "
     "a pesi uguali, da chiusura a chiusura, prima dei costi; la media di ognuno con il t, e la differenza fra il quinto con il salto più "
     "piccolo e quello con il più grande, con il t. Lo stesso con la media dei 5 salti più grandi del mese (stesse regole: almeno 15 "
     "rendimenti), lettura dello studio."),
    ("* **Anno per anno**: la strategia con i costi e i contanti al tasso, lo SPY, e comprati meno venduti (al mese, prima dei costi). **Il "
     "2020 e il 2022 a parte**: il guadagno, lo Sharpe oltre i contanti e la perdita massima della strategia e dello SPY nell'anno di "
     "calendario, e lo Sharpe oltre i contanti senza quei due anni."),
    ("* **I settori**: la composizione storica (`P028_membri.csv.gz`) non ha i settori. Al loro posto, da leggere, il gruppo a due cifre "
     "del codice SIC della SEC (`universo/codici_sec.csv` e `dati/P031_redditivita.csv.gz` della prova 31; il codice è uno per azienda, "
     "non quello di ogni anno); le quote sono sulle posizioni volute di tutti i mesi (un titolo per un mese conta uno); i titoli senza "
     "codice si contano a parte."),
    ("* **I costi pagati** (da leggere): commissioni, scarto e slittamento dal simulatore; il prestito dei venduti, sommato notte per notte "
     "sul valore venduto alla chiusura (lo stesso conto del simulatore); il costo della chiusura del 31 dicembre; e quanto il conto con i "
     "costi finisce sotto quello senza costi. Le cifre in dollari sono con i contanti a zero, come nel simulatore."),
]
NOMI_SIC = {
    1: "colture", 10: "miniere di metalli", 12: "carbone", 13: "petrolio e gas", 14: "cave", 15: "costruzioni", 16: "grandi opere",
    17: "impianti", 20: "alimentari", 21: "tabacco", 22: "tessile", 23: "abbigliamento", 24: "legno", 25: "mobili", 26: "carta",
    27: "stampa ed editoria", 28: "chimica e farmaci", 29: "raffinerie", 30: "gomma e plastica", 31: "cuoio", 32: "vetro e cemento",
    33: "metalli di base", 34: "prodotti in metallo", 35: "macchinari e computer", 36: "elettronica e semiconduttori",
    37: "mezzi di trasporto", 38: "strumenti e apparecchi medici", 39: "manifatture varie", 40: "ferrovie", 42: "trasporti su strada",
    44: "trasporti per acqua", 45: "trasporti aerei", 46: "oleodotti", 47: "servizi di trasporto", 48: "comunicazioni",
    49: "elettricità, gas e acqua", 50: "ingrosso di beni durevoli", 51: "ingrosso di altri beni", 52: "materiali per la casa",
    53: "grandi magazzini", 54: "supermercati", 55: "auto al dettaglio", 56: "negozi di abbigliamento", 57: "negozi di arredamento",
    58: "ristoranti", 59: "dettaglio vario", 60: "banche", 61: "credito non bancario", 62: "intermediari finanziari",
    63: "assicurazioni", 64: "agenti assicurativi", 65: "immobiliare", 67: "società di investimento e fondi immobiliari",
    70: "alberghi", 72: "servizi alla persona", 73: "servizi alle imprese e programmi", 75: "riparazioni", 78: "cinema", 79: "svago",
    80: "sanità", 82: "istruzione", 87: "ingegneria e consulenza", 99: "non classificate",
}


# --- il periodo chiuso ----------------------------------------------------------------------------------------------------------------
def controlla_fino(giorni: Iterable[date], cosa: str) -> None:
    """Il controllo esplicito: nessun giorno dal 1° gennaio 2025 in poi (il periodo chiuso) in `giorni`; se ce n'è uno, la prova si
    ferma."""
    dopo = [d for d in giorni if d > FINO]
    if dopo:
        raise SystemExit(f"prova 70 fermata: {cosa} ha {len(dopo)} giorni del periodo chiuso (dal {min(dopo)}): non si usano")


def senza_il_periodo_chiuso(barre: Mapping[str, pd.DataFrame], rett: Mapping[str, pd.Series]) -> tuple[dict, dict, int]:
    """Le barre (indice di tempo, giorno di New York) e le chiusure rettificate (indice di giorni) senza niente dal 1° gennaio 2025 in
    poi, tagliate appena lette, poi controllate; con il numero delle righe tolte."""
    tolte = 0
    b2, r2 = {}, {}
    for s, df in barre.items():
        giorni = controlli.date_ny(df.index) if len(df) else pd.Index([])
        dentro = np.array([d <= FINO for d in giorni], dtype=bool)
        tolte += int((~dentro).sum())
        b2[s] = df[dentro]
        controlla_fino(controlli.date_ny(b2[s].index) if len(b2[s]) else [], f"le barre di {s}")
    for s, x in rett.items():
        dentro = np.array([d <= FINO for d in x.index], dtype=bool)
        tolte += int((~dentro).sum())
        r2[s] = x[dentro]
        controlla_fino(r2[s].index, f"le chiusure rettificate di {s}")
    return b2, r2, tolte


# --- il segnale e la scelta (senza rete) -----------------------------------------------------------------------------------------------
def rendimenti_di_un_giorno(rett: Mapping[str, pd.Series], calendario: Sequence[date]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Le chiusure rettificate sui giorni di borsa del `calendario` (giorni × titoli, vuoto dove il titolo non ha la barra) e i rendimenti
    di un giorno: la chiusura del giorno diviso quella del giorno di borsa prima, meno 1, vuoto se manca una delle due."""
    cal = pd.Index(list(calendario), dtype=object)
    chiusure = pd.DataFrame({s: x[~x.index.duplicated(keep="last")].reindex(cal) for s, x in rett.items()}, index=cal, dtype=float)
    return chiusure / chiusure.shift(1) - 1, chiusure


def salti(r: pd.DataFrame, chiusure: pd.DataFrame, g: date, membri: Iterable[str]) -> tuple[dict[str, float], dict[str, float], dict]:
    """Per il giorno della decisione `g`, solo con i dati fino a `g`: il salto più grande (il più grande rendimento di un giorno) e la
    media dei 5 più grandi (da leggere) di ogni membro, sui rendimenti dei giorni del mese di `g` fino a `g` compreso. Servono almeno 15
    rendimenti e la chiusura di `g`; chi non li ha resta fuori e si conta per motivo."""
    mese = [d for d in r.index if (d.year, d.month) == (g.year, g.month) and d <= g]
    x = r.loc[mese]
    barra = chiusure.loc[g] if g in chiusure.index else pd.Series(np.nan, index=chiusure.columns)
    mx, mx5, fuori = {}, {}, dict.fromkeys(FUORI, 0)
    for s in sorted(set(membri)):
        if s not in r.columns:
            fuori["senza prezzi"] += 1
            continue
        if pd.isna(barra[s]):
            fuori["senza la barra della decisione"] += 1
            continue
        v = x[s].dropna().to_numpy(float)
        if len(v) < RENDIMENTI_MINIMI:
            fuori["meno di 15 rendimenti"] += 1
            continue
        v = np.sort(v)[::-1]
        mx[s], mx5[s] = float(v[0]), float(v[:SALTI_LETTURA].mean())
    return mx, mx5, fuori


def giorni_quasi_vuoti(chiusure: pd.DataFrame, dal: date) -> list[date]:
    """Controllo dei dati: i giorni del calendario dal `dal` in cui meno della metà dei titoli con una barra quel mese ha la barra (una
    borsa chiusa che il calendario dà aperta toglie due rendimenti di un giorno a tutti)."""
    c = chiusure[[d >= dal for d in chiusure.index]]
    if c.empty:
        return []
    mese = pd.Index([(d.year, d.month) for d in c.index])
    presenti = c.notna()
    attivi = presenti.groupby(mese).transform("any").sum(axis=1)
    n = presenti.sum(axis=1)
    return [d for d, x, a in zip(c.index, n, attivi) if a and x < 0.5 * a]


def scelta(valori: Mapping[str, float], minimo: int = MINIMO, massimo: int = MASSIMO) -> tuple[list[str], list[str]]:
    """(comprati, venduti): il 20% con il salto più piccolo e il 20% con il più grande (il numero dei titoli diviso 5, per difetto), al
    massimo 50 ciascuno, a pari valore in ordine alfabetico; con meno di `minimo` titoli con il salto, niente."""
    if len(valori) < minimo:
        return [], []
    n = min(len(valori) // 5, massimo)
    comprati = sorted(valori, key=lambda s: (valori[s], s))[:n]
    venduti = sorted(valori, key=lambda s: (-valori[s], s))[:n]
    return sorted(comprati), sorted(venduti)


def quinti(valori: Mapping[str, float], ritorni: Mapping[str, float]) -> list[float] | None:
    """Da leggere: i cinque quinti dal salto più piccolo al più grande (a pari valore in ordine alfabetico, confini a k·n/5 per difetto),
    il guadagno medio del mese dopo di ognuno a pesi uguali; con meno di 5 titoli, niente."""
    ordine = sorted(valori, key=lambda s: (valori[s], s))
    n = len(ordine)
    if n < 5:
        return None
    return [float(np.mean([ritorni[s] for s in ordine[a:b]])) for a, b in pairwise([n * k // 5 for k in range(6)])]


def media(lista: Sequence[str], ritorni: Mapping[str, float]) -> float:
    return float(np.mean([ritorni[s] for s in lista]))


def contro_lo_spy(lato: np.ndarray, spy_m: np.ndarray) -> dict:
    """Un lato (il guadagno medio del mese dopo, prima dei costi) contro lo SPY negli stessi mesi: la differenza di ogni mese, e il beta e
    l'alfa al mese della regressione sui mesi (minimi quadrati), con il t semplice dell'alfa."""
    lato, spy_m = np.asarray(lato, float), np.asarray(spy_m, float)
    n = len(lato)
    if n < 3 or float(np.var(spy_m)) == 0:
        return {"diff": lato - spy_m, "beta": float("nan"), "alfa": float("nan"), "t_alfa": float("nan")}
    x = np.column_stack([np.ones(n), spy_m])
    b = np.linalg.lstsq(x, lato, rcond=None)[0]
    e = lato - x @ b
    v = float(e @ e) / (n - 2) * np.linalg.inv(x.T @ x)
    return {"diff": lato - spy_m, "beta": float(b[1]), "alfa": float(b[0]),
            "t_alfa": float(b[0] / math.sqrt(v[0, 0])) if v[0, 0] > 0 else float("nan")}


def mesi_dello_spy(spy_r: pd.Series, coppie: Iterable[tuple[date, date]]) -> dict[date, float]:
    """Il guadagno dello SPY da chiusura a chiusura fra i due giorni di ogni coppia (dai rendimenti giornalieri `spy_r`, che cominciano il
    giorno dopo la prima chiusura): giorno di arrivo → guadagno."""
    s = spy_r.sort_index()
    livello = (1 + s).cumprod()
    giorni = list(livello.index)

    def a(d: date) -> float:
        i = bisect.bisect_right(giorni, d)
        return float(livello.iloc[i - 1]) if i > 0 else 1.0
    return {g1: a(g1) / a(g0) - 1 for g0, g1 in coppie}


# --- i costi ---------------------------------------------------------------------------------------------------------------------------
def costo_d_uscita(azioni: Mapping[str, float], prezzi: Mapping[str, float], costi: Mapping[str, Costi]) -> float:
    """Il costo di chiudere tutto a una chiusura, come ordini a mercato: per ogni posizione metà scarto e slittamento sul valore, più la
    commissione (comprata o venduta allo scoperto, è lo stesso)."""
    out = 0.0
    for s, q in azioni.items():
        if not q:
            continue
        p, c = float(prezzi[s]), costi[s]
        out += abs(q) * p * (c.mezzo_scarto + c.slittamento) + c.commissione(q, p)
    return out


def strategia_frazionaria(elenchi: Mapping[date, tuple[list[str], list[str]]], quota: float = QUOTA_FRAZIONI):
    """Da leggere: la strategia di `p031.strategia` (metà del conto nei comprati, metà venduta allo scoperto nei venduti, a pesi uguali;
    elenchi vuoti: tutto chiuso), con le quantità frazionarie al posto di quelle troncate di `verso_pesi` e il `quota` del valore
    investito (1: la regola scritta alla lettera). Va con il simulatore e `frazionarie=True`."""
    def decidi(giorno: date, storia, stato) -> list:
        scelta_ = elenchi.get(giorno)
        if scelta_ is None:
            return []
        alti, bassi = scelta_
        pesi = {s: 0.5 / len(alti) for s in alti} if alti else {}
        pesi.update({s: -0.5 / len(bassi) for s in bassi} if bassi else {})
        v = stato.valore() * quota
        out = []
        for s in sorted(set(pesi) | set(stato.azioni)):
            h = storia(s)
            p = (float(h["close"].iloc[-1]) if h is not None and not h.empty else None) or stato.ultimo_prezzo.get(s)
            d = (v * pesi.get(s, 0.0) / p if p else 0.0) - stato.azioni.get(s, 0.0)
            if d:
                out.append((s, Ordine(d, "mercato", etichetta="anno")))
        return out
    return decidi


def lati_storti(arr: np.ndarray, soglia: float = SOGLIA_LATI) -> dict:
    """Da leggere: dalle righe di `p055.arrotondamento` (zeri e peso vero dei comprati, zeri e peso vero dei venduti, ogni mese) la
    differenza dei pesi veri, comprati meno venduti, in media e in mediana sui mesi; `avviso` se una delle due supera `soglia`."""
    d = np.asarray(arr, float)[:, 1] - np.asarray(arr, float)[:, 3]
    d = d[~np.isnan(d)]
    if not len(d):
        return {"media": float("nan"), "mediana": float("nan"), "avviso": False}
    media_, mediana = float(d.mean()), float(np.median(d))
    return {"media": media_, "mediana": mediana, "avviso": abs(media_) > soglia or abs(mediana) > soglia}


def con_la_fine(simula: Callable) -> Callable:
    """`simula_conto` che tiene anche, nel risultato, il prestito pagato ogni notte (`.prestito`: il valore venduto allo scoperto alla
    chiusura per il tasso del titolo /252, lo stesso conto del simulatore) e le posizioni e le chiusure dell'ultima sera (`.fine`), letti
    dallo stato che il simulatore passa alla strategia dopo la chiusura. La strategia non cambia."""
    def simula_e_tieni(barre, strategia_, costi, **kw):
        prestito: dict = {}
        fine: dict = {}
        c_di = (lambda s: costi[s]) if isinstance(costi, dict) else (lambda s: costi)

        def decidi(giorno, storia, stato):
            prestito[giorno] = sum(-q * stato.ultimo_prezzo.get(s, 0.0) * c_di(s).prestito_annuo / 252
                                   for s, q in stato.azioni.items() if q < 0)
            fine.update(giorno=giorno, azioni=dict(stato.azioni), prezzi=dict(stato.ultimo_prezzo))
            return strategia_(giorno, storia, stato)
        r = simula(barre, decidi, costi, **kw)
        r.prestito, r.fine = prestito, fine
        return r
    return simula_e_tieni


def chiudi_alla_fine(r, costi: Mapping[str, Costi]) -> float:
    """Le regole: alla chiusura dell'ultimo giorno (il 31 dicembre 2024) si chiude tutto pagando i costi d'uscita. Il costo si toglie dal
    valore del conto dell'ultima sera (quindi dall'ultimo rendimento); restituisce il costo."""
    f = r.fine
    if not len(r.valore) or f.get("giorno") != r.valore.index[-1]:
        raise ValueError("l'ultima sera del conto non è stata vista dalla strategia")
    costo = costo_d_uscita(f["azioni"], f["prezzi"], costi)
    v = r.valore.copy()
    v.iloc[-1] -= costo
    r.valore = v
    return costo


# --- le fonti dei dati -----------------------------------------------------------------------------------------------------------------
@dataclass
class Fonti:
    fini: list[date]
    membri: dict[date, set[str]]
    prezzi: Callable[[list[str]], tuple[dict, dict, list[str]]]
    giorni: Callable[[], list[date]]
    spy: Callable[[date, date], pd.Series]
    settori: Callable[[list[str]], dict[str, int | None]]


def prezzi_veri(simboli: list[str]) -> tuple[dict, dict, list[str]]:
    scarica(["SPY"])
    rimandati = scarica(simboli + ["SPY"], TIPI["raw"], TIPI["az"], TIPI["asof"])
    barre, rett, senza = {}, {}, []
    for s in simboli:
        try:
            barre[s], rett[s], _ = prepara_titolo(s, FINO, TIPI["raw"], TIPI["az"])
        except Exception as e:  # noqa: BLE001 — titolo senza prezzi: si conta
            senza.append(f"{s} ({'errore passeggero di Alpaca' if s in rimandati else type(e).__name__})")
    passeggeri = [x for x in senza if "errore passeggero" in x]
    if passeggeri:
        # la prova si lancia una volta sola: un risultato con titoli tolti da un errore di rete diventerebbe quello ufficiale. Ci si
        # ferma prima di scrivere qualsiasi cosa; i dati già scaricati restano nell'archivio e il lavoro si rilancia (revisione
        # separata del 6 dicembre 2026).
        raise SystemExit(f"prova 70 fermata prima di scrivere: {len(passeggeri)} titoli senza prezzi per un errore passeggero di "
                         f"Alpaca ({', '.join(passeggeri[:10])}). Rilanciare il lavoro.")
    return barre, rett, senza


def giorni_di_borsa() -> list[date]:
    """I giorni di borsa americani del calendario di Alpaca dal 2 novembre 2015 (il primo rendimento di gennaio 2016 vuole la chiusura
    del 31 dicembre 2015: l'archivio dello SPY può cominciare il 4 gennaio 2016) al 31 dicembre 2024, chiesti solo fino a lì."""
    try:
        cal = alpaca.calendario(CALENDARIO_DAL.isoformat(), FINO.isoformat())
    except Exception as e:                              # noqa: BLE001 — senza il calendario non ci sono i rendimenti di un giorno
        raise SystemExit(f"prova 70 fermata: il calendario di Alpaca non è disponibile ({type(e).__name__}: {str(e)[:150]})") from e
    giorni = sorted(cal.index)
    if not giorni or giorni[0] > date(2015, 12, 31) or giorni[-1] < FINO - timedelta(days=5):
        raise SystemExit(f"prova 70 fermata: il calendario di Alpaca non copre il 2015-2024 ({giorni[:1]} → {giorni[-1:]})")
    return giorni


def spy_vero(dal: date, al: date) -> pd.Series:
    """I rendimenti dello SPY rettificato di Alpaca dal giorno dopo `dal` ad `al`, come `p001.comprare_e_tenere`, ma con le barre dal
    1° gennaio 2025 tolte appena lette, prima della rettifica (uno stacco dopo l'ultima barra non tocca niente: `controlli.rettifica`)."""
    raw = archivio.carica("SPY", "1Day_raw")
    if raw is None or raw.empty:
        raise SystemExit("prova 70 fermata: mancano le barre dello SPY di Alpaca")
    raw = raw[np.array([d <= FINO for d in controlli.date_ny(raw.index)], dtype=bool)]
    az = azioni_complete("SPY", archivio.carica("SPY", "azioni"))
    s = pd.Series((raw["close"] * controlli.rettifica(raw, az)).to_numpy(), index=pd.Index(controlli.date_ny(raw.index)))
    s = s[(s.index >= dal) & (s.index <= min(al, FINO))]
    return s.pct_change().dropna()


def settori_veri(simboli: list[str]) -> dict[str, int | None]:
    """Il codice SIC della SEC di ogni simbolo (i file della prova 31, nel repository); None se manca."""
    codice, _, sic = conti()
    return {s: sic.get(codice[s]) if s in codice else None for s in simboli}


def fonti_vere() -> Fonti:
    fini, membri = fine_mese()
    return Fonti(fini, membri, prezzi_veri, giorni_di_borsa, spy_vero, settori_veri)


SPARISCE_FINTO = date(2020, 7, 15)       # l'ultima barra del titolo finto che sparisce


def fonti_finte(seme: int = 70, titoli: int = 140, effetto: float = 0.01) -> Fonti:
    """Solo per la prova locale e i test, senza rete: giorni feriali senza tre feste, dal novembre 2015 al marzo 2025 (i mesi dal 2025 ci
    sono apposta: si devono togliere); `titoli` aziende finte (ogni mese 1 su 20 fuori dall'indice, a giro) più MANCA (senza prezzi), POCHI
    (nel 2017 una barra sì e una no: nessun rendimento di un giorno) e SPARISCE (il salto più grande ogni mese, nell'indice fino a giugno
    2020, le barre finiscono il 15 luglio 2020). Ogni mese ogni titolo fa un salto in su a caso in un giorno a caso; il mese dopo rende
    `effetto` in meno per ogni deviazione standard di salto in più."""
    rng = np.random.default_rng(seme)
    cal = [d.date() for d in pd.bdate_range("2015-11-02", "2025-03-31") if (d.month, d.day) not in {(1, 1), (7, 4), (12, 25)}]
    mesi = sorted({(d.year, d.month) for d in cal})
    pos = {m: j for j, m in enumerate(mesi)}
    mese_di = np.array([pos[(d.year, d.month)] for d in cal])
    giorni_nel_mese = np.bincount(mese_di)
    primo_del_mese = np.searchsorted(mese_di, np.arange(len(mesi)))
    ultimo = {m: cal[primo_del_mese[j] + giorni_nel_mese[j] - 1] for m, j in pos.items()}
    fini = [ultimo[m] for m in mesi if (2016, 1) <= m <= (2024, 12)]
    nomi = [f"T{i:03d}" for i in range(titoli)]
    membri = {}
    for k, g in enumerate(fini):
        m = {s for i, s in enumerate(nomi) if (i + k) % 20 != 0} | {"MANCA", "POCHI"}
        membri[g] = m | ({"SPARISCE"} if g < SPARISCE_FINTO else set())
    tutti = nomi + ["POCHI", "SPARISCE"]
    salto = np.abs(rng.normal(0, 0.04, (len(tutti), len(mesi))))
    salto[tutti.index("SPARISCE")] = 0.25
    z = (salto - salto.mean()) / salto.std()
    mercato = rng.normal(0.006, 0.035, len(mesi))
    deriva = mercato[None, :] - effetto * np.concatenate([np.zeros((len(tutti), 1)), z[:, :-1]], axis=1)
    t = pd.DatetimeIndex([pd.Timestamp(d) + pd.Timedelta(hours=5) for d in cal]).tz_localize("UTC")
    barre, rett = {}, {}
    for i, s in enumerate(tutti):
        r = np.log1p(np.maximum(deriva[i], -0.9))[mese_di] / giorni_nel_mese[mese_di] + rng.normal(0, 0.004 + 0.008 * rng.random(), len(cal))
        dove = primo_del_mese + rng.integers(0, giorni_nel_mese)
        r[dove] += np.log1p(salto[i])
        if s == "SPARISCE":                                     # il salto si riprende il giorno dopo: il prezzo non esplode
            r[np.minimum(dove + 1, len(cal) - 1)] -= np.log1p(salto[i])
        close = (20 + 80 * rng.random()) * np.exp(np.cumsum(r))
        apertura = np.concatenate([[close[0]], close[:-1]]) * (1 + rng.normal(0, 0.002, len(cal)))
        df = pd.DataFrame({"open": apertura, "high": np.maximum(apertura, close) * 1.003, "low": np.minimum(apertura, close) * 0.997,
                           "close": close, "dividendo": 0.0, "frazionamento": 1.0}, index=t)
        x = pd.Series(close, index=pd.Index(cal, dtype=object))
        tieni = np.ones(len(cal), dtype=bool)
        if s == "POCHI":
            tieni = np.array([not (d.year == 2017 and j % 2) for j, d in enumerate(cal)])
        elif s == "SPARISCE":
            tieni = np.array([d <= SPARISCE_FINTO for d in cal])
        barre[s], rett[s] = df[tieni], x[tieni]
    spy_ch = pd.Series(300 * np.exp(np.cumsum(rng.normal(0.0004, 0.01, len(cal)))), index=pd.Index(cal, dtype=object))
    codici = [2834, 3674, 7372, 6022, 4911, 3711]

    def prezzi(simboli: list[str]) -> tuple[dict, dict, list[str]]:
        dentro = [s for s in simboli if s in barre]
        return ({s: barre[s] for s in dentro}, {s: rett[s] for s in dentro},
                [f"{s} (FileNotFoundError)" for s in simboli if s not in barre])

    def spy(a: date, b: date) -> pd.Series:
        return spy_ch[(spy_ch.index >= a) & (spy_ch.index <= b)].pct_change().dropna()

    def settori(simboli: list[str]) -> dict[str, int | None]:
        return {s: codici[int(s[1:]) % len(codici)] if s in nomi else None for s in simboli}
    return Fonti(fini, membri, prezzi, lambda: list(cal), spy, settori)


def tassi_dei_buoni(finta: bool = False) -> tuple[pd.Series, str]:
    """Il DTB3 di FRED (`dtb3` della prova 54) e la fonte; senza FRED, o se non copre il 2015-2024, ci si ferma: l'esame non si fa con i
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
        raise SystemExit(f"prova 70 fermata: il tasso dei buoni del Tesoro (DTB3 di FRED) non è disponibile ({type(e).__name__}: "
                         f"{str(e)[:150]}). L'esame vuole i contanti al tasso e lo Sharpe oltre i contanti (METODO.md, sezione 4): non "
                         "si fa senza. Rilanciare il lavoro quando FRED risponde.") from e
    return t, f"DTB3 di FRED dal {t.index.min()} al {t.index.max()}"


# --- il calcolo ------------------------------------------------------------------------------------------------------------------------
def calcola(finta: bool = False) -> dict:
    tassi, fonte_tassi = tassi_dei_buoni(finta)          # prima dei prezzi: senza FRED ci si ferma subito
    tassi_prova = tassi[[d < CHIUSO_DAL for d in tassi.index]]
    controlla_fino(tassi_prova.index, "il DTB3 della prova")
    f = fonti_finte() if finta else fonti_vere()
    return {**calcola_con(f, tassi_prova), "tassi": tassi, "tassi_prova": tassi_prova, "fonte_tassi": fonte_tassi}


def le_decisioni(f: Fonti) -> tuple[dict, dict]:
    """Le decisioni di ogni fine mese con le fonti `f` (senza il simulatore) e le letture che vengono da loro; con le barre dei titoli."""
    fini = [g for g in f.fini if g <= FINO]
    controlla_fino(fini, "la composizione dell'indice")
    decisioni = [k for k, g in enumerate(fini) if PRIMA_DECISIONE <= g <= ULTIMA_DECISIONE and k + 1 < len(fini)]
    if not decisioni:
        raise SystemExit("prova 70 fermata: nessuna decisione nel file dei membri")
    simboli = sorted(set().union(*[f.membri[fini[k]] for k in decisioni]))
    barre, rett, senza = f.prezzi(simboli)
    barre, rett, tolte = senza_il_periodo_chiuso(barre, rett)
    giorni_letti = f.giorni()
    cal = sorted(d for d in giorni_letti if d <= FINO)
    tolte += len(giorni_letti) - len(cal)
    controlla_fino(cal, "il calendario")
    r1, chiusure = rendimenti_di_un_giorno(rett, cal)
    vuoti = giorni_quasi_vuoti(chiusure, fini[decisioni[0]].replace(day=1))
    ultimo = fini[decisioni[-1]]
    spy_r = f.spy(fini[decisioni[0]], FINO)
    controlla_fino(spy_r.index, "lo SPY")
    spy_m = mesi_dello_spy(spy_r, [(fini[k], fini[k + 1]) for k in decisioni])
    settore = f.settori(simboli)
    elenchi, mesi, lati, q_max, q_max5, cambi, giri, conteggi, saltati, mediane = {}, [], [], [], [], [], [], [], [], []
    posizioni: dict[str, Counter] = {"comprati": Counter(), "venduti": Counter()}
    prima, pesi_prima = (set(), set()), {}
    for k in decisioni:
        g, g_dopo = fini[k], fini[k + 1]
        m = f.membri[g]
        mx, mx5, fuori = salti(r1, chiusure, g, m)
        conteggi.append((g.year, len(m), *(fuori[x] for x in FUORI), len(mx)))
        comprati, venduti = scelta(mx)
        elenchi[g] = (comprati, venduti)
        pesi = pesi_voluti(comprati, venduti)
        giri.append((g_dopo, giro(pesi_prima, pesi)))
        pesi_prima = pesi
        if not comprati:
            saltati.append(g_dopo)
            continue
        rit = {s: ritorno(rett[s], g, g_dopo) for s in mx}
        lc, lv = media(comprati, rit), media(venduti, rit)
        mesi.append((g_dopo, lc - lv))
        lati.append((g_dopo, lc, lv, spy_m[g_dopo]))
        q_max.append((g_dopo, quinti(mx, rit)))
        q_max5.append((g_dopo, quinti(mx5, rit)))
        mediane.append((g.year, float(np.median([mx[s] for s in comprati])), float(np.median([mx[s] for s in venduti]))))
        for lato, lista in (("comprati", comprati), ("venduti", venduti)):
            posizioni[lato].update(settore.get(s) // 100 if settore.get(s) else None for s in lista)
        if prima[0]:
            cambi.append((len(set(comprati) - prima[0]) / len(comprati), len(set(venduti) - prima[1]) / len(venduti)))
        prima = (set(comprati), set(venduti))
    base_dati = {"decisioni": len(decisioni), "prima_decisione": fini[decisioni[0]], "ultima_decisione": ultimo, "simboli": len(simboli),
                 "senza": senza, "tolte": tolte, "giorni": len(cal), "vuoti": vuoti, "mesi": mesi, "lati": lati, "quinti": q_max,
                 "quinti5": q_max5,
                 "cambi": cambi, "giri": giri, "conteggi": conteggi, "saltati": saltati, "mediane": mediane, "posizioni": posizioni,
                 "elenchi": elenchi}
    return base_dati, barre


def calcola_con(f: Fonti, tassi: pd.Series) -> dict:
    """Il conto con le fonti `f` e il DTB3 `tassi` (già senza il periodo chiuso)."""
    controlla_fino(tassi.index, "il DTB3")
    base_dati, barre = le_decisioni(f)
    elenchi = base_dati["elenchi"]
    usati = set().union(*[set(a) | set(b) for a, b in elenchi.values()])
    if not usati:
        return {**base_dati, "g": None}
    b = {s: barre[s] for s in sorted(usati)}
    base = costi_per(sorted(b), scarti_misurati(ESITO_SCARTI), 1)
    base = {s: replace(cc, prestito_annuo=PRESTITO) for s, cc in base.items()}
    varianti = (("costi", lambda x: x), ("costi doppi", lambda x: x.raddoppiati()), ("senza costi", lambda x: Costi()))
    simula = con_la_cassa(con_la_fine(simula_conto))    # la parte in contanti, il prestito e l'ultima sera, senza toccare la strategia
    out, uscita = {}, {}
    for nome, fn in varianti:
        costi = {s: fn(base[s]) for s in b}
        out[nome] = simula(b, strategia(elenchi), costi, capitale=CAPITALE, liquida_dopo=LIQUIDA_DOPO, leva_massima=LEVA_PER_IL_CAMBIO)
        uscita[nome] = chiudi_alla_fine(out[nome], costi)
    controlla_fino(out["costi"].valore.index, "il conto")
    primo = out["costi"].esecuzioni["giorno"].min()
    zero = {k: rendimenti(v.valore[v.valore.index >= primo]) for k, v in out.items()}      # i contanti a zero (da leggere)
    g = {k: con_i_contanti(zero[k], out[k].cassa, tassi) for k in zero}                    # i contanti al tasso: l'esame
    fr, uscita_fr = {}, {}                  # da leggere, non cambia l'esito: le frazioni di azione, con i costi e con i costi doppi
    for nome, fn in varianti[:2]:
        costi = {s: fn(base[s]) for s in b}
        fr[nome] = simula(b, strategia_frazionaria(elenchi), costi, capitale=CAPITALE, liquida_dopo=LIQUIDA_DOPO,
                          leva_massima=LEVA_PER_IL_CAMBIO, frazionarie=True)
        uscita_fr[nome] = chiudi_alla_fine(fr[nome], costi)
    controlla_fino(fr["costi"].valore.index, "il conto con le frazioni")
    primo_fr = fr["costi"].esecuzioni["giorno"].min()
    g_fr = {k: con_i_contanti(rendimenti(v.valore[v.valore.index >= primo_fr]), v.cassa, tassi) for k, v in fr.items()}
    spy_g = f.spy(g["costi"].index.min(), g["costi"].index.max())
    controlla_fino(spy_g.index, "lo SPY")
    arr = arrotondamento(elenchi, b, out["costi"].valore)
    return {**base_dati, "g": g, "zero": zero, "out": out, "uscita": uscita, "spy": spy_g,
            "prestito": {k: float(sum(v.prestito.values())) for k, v in out.items()}, "fine": out["costi"].valore.index[-1],
            "arrotondamento": arr, "lati_storti": lati_storti(arr),
            "frazioni": {"g": g_fr, "out": fr, "uscita": uscita_fr}}


def esami(c: dict, tutte: Mapping[str, pd.Series], tassi_tutti: pd.Series, tassi: pd.Series) -> tuple[dict, dict, dict]:
    """L'esame da sola e quello della miscela, tutto oltre i contanti (le funzioni della prova 59): la strategia e lo SPY con il DTB3
    senza il periodo chiuso (`tassi`); l'asticella con tutte le serie del conto passate da `oltre_i_contanti` con il DTB3 intero, come
    le prove 59-68 (alcune serie salvate hanno i giorni del periodo chiuso). Con il conto con le frazioni di azione (`c["frazioni"]`), in
    `e["frazioni"]` lo stesso esame da sola rifatto su quello: da leggere, non cambia l'esito."""
    g = c["g"]
    tutte_o = oltre(tutte, tassi_tutti)
    e = esame_da_sola(g, c["spy"], tutte_o, tassi, TRIMESTRI_DAL, CHIUSO_DAL)
    if c.get("frazioni"):
        e["frazioni"] = esame_da_sola(c["frazioni"]["g"], c["spy"], tutte_o, tassi, TRIMESTRI_DAL, CHIUSO_DAL)
    mi = esame_miscela(g["costi"], g["costi doppi"], tutte["P025_miscela"], c["spy"], tassi)
    return e, mi, tutte_o


# --- i risultati ---------------------------------------------------------------------------------------------------------------------
def serie_mesi(x: Sequence[tuple[date, float]]) -> np.ndarray:
    return np.array([v for _, v in x], dtype=float)


def righe_dei_dati(c: dict) -> list[str]:
    """Le righe sui dati, che si scrivono anche se nessun mese ha le posizioni."""
    cont = pd.DataFrame(c["conteggi"], columns=["anno", "membri", *FUORI, "con_il_salto"])
    per = cont.groupby("anno").mean()
    med = pd.DataFrame(c["mediane"], columns=["anno", "comprati", "venduti"]).groupby("anno").median() if c["mediane"] else None
    return [
        (f"* Decisioni {c['decisioni']} ({c['prima_decisione']} → {c['ultima_decisione']}); giorni di borsa {c['giorni']}; membri "
         f"dell'indice nelle decisioni {c['simboli']}, senza prezzi {len(c['senza'])}"
         + (f" ({', '.join(c['senza'][:10])}{'…' if len(c['senza']) > 10 else ''})" if c["senza"] else "")
         + f". **Righe del periodo chiuso tolte appena lette** (barre, chiusure e giorni dal 1° gennaio 2025): {c['tolte']}. Giorni del "
         f"calendario in cui meno della metà dei titoli ha la barra: {', '.join(map(str, c['vuoti'])) or 'nessuno'}."),
        (f"* Mesi senza posizioni (meno di {MINIMO} titoli con il salto): {len(c['saltati'])}"
         + (f" ({', '.join(f'{d:%Y-%m}' for d in c['saltati'][:24])}{'…' if len(c['saltati']) > 24 else ''})" if c["saltati"] else "")
         + "."),
        "* **I membri, per anno** (media per decisione): " + "; ".join(
            f"{y}: membri {x.membri:.0f}, senza prezzi {x['senza prezzi']:.1f}, senza la barra della decisione "
            f"{x['senza la barra della decisione']:.1f}, meno di 15 rendimenti {x['meno di 15 rendimenti']:.1f}, con il salto "
            f"{x.con_il_salto:.0f}" for y, x in per.iterrows()) + ".",
        ("* **Il salto più grande mediano** dei comprati e dei venduti, per anno: "
         + ("; ".join(f"{y}: {x.comprati:+.1%} / {x.venduti:+.1%}" for y, x in med.iterrows()) if med is not None else "—") + "."),
    ]


def righe_quinti(q: Sequence[tuple[date, list[float] | None]], nome: str) -> str:
    x = np.array([v for _, v in q if v is not None], dtype=float)
    if not len(x):
        return f"* **{nome}**: nessun mese."
    parti = ", ".join(f"{k + 1}° {x[:, k].mean():+.2%} (t {t_di(x[:, k]):.2f})" for k in range(5))
    return (f"* **{nome}**, dal salto più piccolo al più grande, al mese, prima dei costi: {parti}; **il più piccolo meno il più grande "
            f"{media_t(x[:, 0] - x[:, 4])}**.")


def righe_lati(c: dict) -> list[str]:
    lati = np.array([(a, b, s) for _, a, b, s in c["lati"]], dtype=float)
    comprati, venduti, spy_m = lati[:, 0], lati[:, 1], lati[:, 2]
    out = []
    for nome, x in (("Il lato comprato", comprati), ("Il lato venduto (il guadagno delle azioni vendute: il conto ne perde la metà)",
                                                     venduti)):
        r = contro_lo_spy(x, spy_m)
        out.append(f"* **{nome}**: {media_t(x)}; lo SPY negli stessi mesi {spy_m.mean():+.2%} al mese; **meno lo SPY "
                   f"{media_t(r['diff'])}**; beta {r['beta']:.2f}, alfa {r['alfa']:+.2%} al mese (t {r['t_alfa']:.2f}).")
    return out


def nome_sic(k: int | None) -> str:
    return "senza codice" if k is None else f"{k:02d} {NOMI_SIC.get(k, 'altro')}"


def righe_settori(c: dict) -> str:
    parti = []
    for lato in ("comprati", "venduti"):
        n = sum(c["posizioni"][lato].values())
        if not n:
            continue
        piu = c["posizioni"][lato].most_common(6)
        parti.append(f"{lato}: " + ", ".join(f"{nome_sic(k)} {v / n:.0%}" for k, v in piu))
    return ("* **I settori più presenti** (gruppo SIC a due cifre, quota delle posizioni di tutti i mesi): " + "; ".join(parti) + ".")


def righe_degli_anni(c: dict, e: dict) -> list[str]:
    gc, sp, go, spo = c["g"]["costi"], c["spy"], e["go"]["costi"], e["spy_o"]
    anni, anni_spy = per_anno(gc), per_anno(sp)
    ls = pd.Series(serie_mesi(c["mesi"]), index=[d.year for d, _ in c["mesi"]]).groupby(level=0).mean()
    out = ["| Anno | La strategia (costi, contanti al tasso) | Tenere lo SPY | Comprati meno venduti, al mese, prima dei costi |",
           "|---|---|---|---|"]
    for y in anni.index:
        out.append(f"| {y} | {anni[y]:+.1%} | {anni_spy.get(y, float('nan')):+.1%} | {ls.get(y, float('nan')):+.2%} |")
    out.append("")
    nell = lambda x, y: x[[d.year == y for d in x.index]]  # noqa: E731
    for y in ANNI_A_PARTE:
        x, s, xo, so = nell(gc, y), nell(sp, y), nell(go, y), nell(spo, y)
        if not len(x):
            continue
        out.append(f"* **Il {y} a parte**: la strategia {tot(x):+.1%} (Sharpe oltre i contanti {sr(xo):.2f}, perdita massima "
                   f"{dd(x):.1%}); lo SPY {tot(s):+.1%} ({sr(so):.2f}, {dd(s):.1%}).")
    fuori = lambda x: x[[d.year not in ANNI_A_PARTE for d in x.index]]  # noqa: E731
    out.append(f"* **Senza il 2020 e il 2022**: Sharpe oltre i contanti con i costi {sr(fuori(go)):.2f}, lo SPY {sr(fuori(spo)):.2f}.")
    return out


def righe_frazioni(c: dict, e: dict) -> list[str]:
    """Da leggere: la differenza dei pesi veri dei due lati con le azioni intere (l'avviso oltre 2 punti) e l'esame rifatto con le
    frazioni di azione, accanto a quello con le azioni intere."""
    ls, ef = c["lati_storti"], e.get("frazioni")
    out = [(f"* **I due lati con le azioni intere**: il peso vero dei comprati meno quello dei venduti, mese per mese, "
            f"{ls['media'] * 100:+.1f} punti in media e {ls['mediana'] * 100:+.1f} in mediana (avviso oltre {SOGLIA_LATI * 100:.0f} punti: "
            + ("**sopra: prima di accettare l'esito si legge quello con le frazioni**" if ls["avviso"] else "sotto") + ").")]
    if ef is None:
        return out
    go, gf, spo = e["go"], ef["go"], e["spy_o"]
    b_i, b_f = confronti.alfa_beta(go["costi"], spo)["beta"], confronti.alfa_beta(gf["costi"], spo)["beta"]
    gfc, fr = c["frazioni"]["g"]["costi"], c["frazioni"]["out"]["costi"]
    out.append(
        f"* **L'esame con le frazioni di azione** (sola lettura, non cambia l'esito: 50% e 50% a pesi uguali come la regola scritta, "
        f"quantità frazionarie; {len(fr.esecuzioni)} ordini, rifiutati {fr.rifiutati}): Sharpe oltre i contanti con i costi "
        f"{sr(gf['costi']):.2f} (con le azioni intere {sr(go['costi']):.2f}, lo SPY {sr(spo):.2f}); corretto "
        f"{ef['ast']['sharpe_corretto']:.2f} ({e['ast']['sharpe_corretto']:.2f}); costi doppi {sr(gf['costi doppi']):.2f} "
        f"({sr(go['costi doppi']):.2f}); trimestri {ef['quota']:.0%} ({e['quota']:.0%}); beta contro lo SPY {b_f:.2f} ({b_i:.2f}); "
        f"guadagno totale con i costi {tot(gfc):+.1%} ({tot(c['g']['costi']):+.1%}) → **{esito(ef['passa'])}**.")
    return out


def esito_frazioni(c: dict, e: dict) -> list[str]:
    """La riga dell'esito con le frazioni (da leggere) e, se i lati sono storti oltre la soglia, l'avviso."""
    ef = e.get("frazioni")
    if ef is None:
        return []
    out = [f"* Con le frazioni di azione (sola lettura, non cambia l'esito): {esito(ef['passa'])}."]
    if c["lati_storti"]["avviso"]:
        out.append(f"* **Avviso**: con le azioni intere i pesi veri dei due lati differiscono di più di {SOGLIA_LATI * 100:.0f} punti"
                   + (" e con le frazioni l'esito cambia: l'esito non si accetta prima che la sessione principale e il revisore separato "
                      "abbiano letto i due esami." if ef["passa"] != e["passa"] else "; con le frazioni l'esito è lo stesso."))
    return out


def risultati(c: dict, e: dict, mi: dict, tutte: Mapping[str, pd.Series]) -> list[str]:
    g, r = c["g"], c["out"]["costi"]
    gc = g["costi"]
    a, b = gc.index.min(), gc.index.max()
    ls = serie_mesi(c["mesi"])
    cambi = np.array(c["cambi"]) if c["cambi"] else np.full((1, 2), np.nan)
    giri = serie_mesi(c["giri"])
    arr = c["arrotondamento"]
    cassa_media = float(pd.Series(r.cassa, dtype=float).reindex(gc.index).mean())
    costo_tutto = float(c["out"]["senza costi"].valore.iloc[-1] - r.valore.iloc[-1])
    return [
        "# Prova 70 — risultati", "",
        (f"Calcolato da `python -m stock.prove.p070` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
         f"`P070_azioni_lotteria.md` (committate prima). Dal {a} al {b}. La composizione dell'S&P 500 di fine mese, i prezzi di Alpaca con "
         f"il simbolo di allora, {c['fonte_tassi']} (i contanti del conto al tasso, il valore del giorno prima /360 per giorno di "
         f"calendario; per questa prova solo fino al 31 dicembre 2024). **Ogni Sharpe, il t, i trimestri e l'asticella sono oltre i "
         f"contanti** (`METODO.md`, sezione 4). Nel conto dell'asticella: {len(tutte)} serie, tutte oltre i contanti."), "",
        "**Le ambiguità chiuse così** (scelte nel programma prima della prima esecuzione):", "", *AMBIGUITA, "",
        "## I dati", "", *righe_dei_dati(c),
        (f"* Ordini eseguiti {len(r.esecuzioni)}; senza barra {r.senza_barra}; rifiutati per il limite di margine {r.rifiutati}; chiusi "
         f"all'ultimo prezzo perché spariti dal listino {len(r.liquidati)}; uscite rimandate {r.uscite_rimandate}; rimasti in mano "
         f"{', '.join(r.bloccati) or 'nessuno'}. Chiusura di tutto il {c['fine']}."), "",
        "## L'esame da sola", "", *tabella(c, e), "", *confronti.righe(e["go"]["costi"], e["spy_o"]), "",
        "## Per entrare nella miscela", "",
        (f"Giorni in comune con la miscela della prova 25 dal {mi['comuni'].min()} al {mi['comuni'].max()} ({len(mi['comuni'])}), tutto "
         f"oltre i contanti: Sharpe della parte {mi['sr_parte']:.2f}, con i costi doppi {mi['sr_parte2']:.2f}; correlazione con la "
         f"miscela **{mi['corr']:.2f}** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **{mi['sr_nuova']:.2f}** contro "
         f"{mi['sr_miscela']:.2f} della miscela e {mi['sr_spy']:.2f} del tenere lo SPY; **t dello Sharpe della parte {mi['t_parte']:.2f}, "
         f"senza marzo 2020 {mi['t_senza']:.2f}** (soglia 1,3 tutti e due); **miscela nuova più alta nel {mi['vinte']:.0%} dei "
         f"campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: "
         f"{'entra (prima il revisore)' if mi['entra'] else 'non entra'}**"), "",
        "## Da leggere accanto (non cambiano l'esito)", "",
        f"* **Comprati meno venduti, il mese dopo, prima dei costi: {media_t(ls)}**.",
        *righe_lati(c),
        righe_quinti(c["quinti"], "I quinti del salto più grande"),
        righe_quinti(c["quinti5"], "I quinti della media dei 5 salti più grandi (lettura dello studio)"), "",
        *righe_degli_anni(c, e),
        righe_settori(c),
        (f"* **Quanto cambia il portafoglio**: ogni mese cambia il {np.nanmean(cambi[:, 0]):.0%} dei comprati e il "
         f"{np.nanmean(cambi[:, 1]):.0%} dei venduti; la parte del conto che passa di mano (somma dei cambi di peso) {np.nanmean(giri):.0%} "
         "al mese in media."),
        (f"* **I costi pagati**: commissioni {r.commissioni:,.0f} dollari, scarto e slittamento {r.costo_scarto:,.0f}, prestito dei venduti "
         f"{c['prestito']['costi']:,.0f} (con i costi doppi {c['prestito']['costi doppi']:,.0f}), chiusura del {c['fine']} "
         f"{c['uscita']['costi']:,.0f}; in tutto il conto con i costi finisce {costo_tutto:,.0f} dollari sotto quello senza costi "
         f"(capitale {CAPITALE:,.0f}; cifre con i contanti a zero, come nel simulatore)."),
        (f"* **I contanti al tasso dei buoni del Tesoro**: contanti in media il {cassa_media:.0%} del conto (la vendita allo scoperto paga i "
         f"comprati); guadagno totale con i costi {tot(gc):+.1%} contro {tot(c['zero']['costi']):+.1%} con i contanti a zero."),
        (f"* **Le azioni intere**: ogni mese restano a zero azioni in mediana {np.nanmedian(arr[:, 0]):.0f} comprati e "
         f"{np.nanmedian(arr[:, 2]):.0f} venduti (al massimo {np.nanmax(arr[:, 0]):.0f} e {np.nanmax(arr[:, 2]):.0f}); il peso vero mediano "
         f"è {np.nanmedian(arr[:, 1]):.1%} nei comprati e {np.nanmedian(arr[:, 3]):.1%} nei venduti (voluto 49%)."),
        *righe_frazioni(c, e), "",
        "## Esito", "",
        f"* **Da sola: {esito(e['passa'])}.**",
        f"* **Per entrare nella miscela: {'entra (prima il revisore)' if mi['entra'] else 'non entra'}.**",
        *esito_frazioni(c, e), "",
        ("Se passa uno dei due esami: revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) una volta: è la "
         "prima apertura della famiglia «la volatilità del singolo titolo» (la prova 12 non l'ha mai aperto). Nel conto: 2 prove (la "
         "strategia e la miscela)."),
    ]


def main(finta: bool = False):
    c = calcola(finta)
    if c["g"] is None:
        testo = ["# Prova 70 — risultati", "",
                 (f"Calcolato da `python -m stock.prove.p070` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
                  f"`P070_azioni_lotteria.md` (committate prima). **Nessun mese con almeno {MINIMO} titoli con il salto: niente da "
                  "esaminare** (da controllare i prezzi e la composizione)."), "",
                 "**Le ambiguità chiuse così**:", "", *AMBIGUITA, "", *righe_dei_dati(c)]
        if not finta:
            RISULTATI.write_text("\n".join(testo) + "\n")
        print("\n".join(x[:300] for x in testo[2:3]))
        return
    g, tassi_tutti, tassi = c["g"], c["tassi"], c["tassi_prova"]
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
    e, mi, _ = esami(c, tutte, tassi_tutti, tassi)
    testo = risultati(c, e, mi, tutte)                         # anche nella prova locale: così si prova tutto il testo
    riassunto = [
        (f"Sharpe oltre i contanti con i costi {sr(e['go']['costi']):.2f} contro {sr(e['spy_o']):.2f} dello SPY; corretto "
         f"{e['ast']['sharpe_corretto']:.2f}; costi doppi {sr(e['go']['costi doppi']):.2f}; trimestri {e['quota']:.0%} → "
         f"{esito(e['passa'])}"),
        (f"miscela: corr {mi['corr']:.2f}, nuova {mi['sr_nuova']:.2f} contro {mi['sr_miscela']:.2f}, t {mi['t_parte']:.2f}/"
         f"{mi['t_senza']:.2f}, campionamenti {mi['vinte']:.0%} → {'entra' if mi['entra'] else 'non entra'}"),
        f"comprati meno venduti, prima dei costi: {media_t(serie_mesi(c['mesi']))}",
        (f"lati con le azioni intere: comprati meno venduti {c['lati_storti']['mediana'] * 100:+.1f} punti in mediana"
         f"{' (AVVISO)' if c['lati_storti']['avviso'] else ''}; con le frazioni (sola lettura): Sharpe "
         f"{sr(e['frazioni']['go']['costi']):.2f} → {esito(e['frazioni']['passa'])}")]
    if finta:
        r = c["out"]["costi"]
        print(f"PROVA LOCALE con dati finti, senza rete (FRED e Alpaca non interrogati; {c['fonte_tassi']}): non è il risultato, nessun "
              "file scritto.")
        print(f"decisioni {c['decisioni']}, mesi con le posizioni {len(c['mesi'])}, saltati {len(c['saltati'])}; senza prezzi "
              f"{len(c['senza'])}; righe del periodo chiuso tolte {c['tolte']}; dal {gc.index.min()} al {gc.index.max()}")
        print("\n".join(riassunto))
        print(f"ordini {len(r.esecuzioni)}, rifiutati {r.rifiutati}, liquidati {len(r.liquidati)}, commissioni {r.commissioni:,.0f}, "
              f"prestito {c['prestito']['costi']:,.0f}, chiusura finale {c['uscita']['costi']:,.0f}; testo dei risultati {len(testo)} "
              "righe (non scritto)")
        return
    RISULTATI.write_text("\n".join(testo) + "\n")
    print("\n".join([*riassunto, f"risultati in {RISULTATI.name}"]))


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)
