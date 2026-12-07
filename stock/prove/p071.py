"""Prova 71 — il prezzo contro il VWAP sulle candele da 1 minuto (Zarattini e Aziz, «Volume Weighted Average Price (VWAP): The Holy Grail
for Day Trading Systems», SSRN 4631351, 2023), su QQQ e sullo SPY (`P071_vwap_1_minuto.md`, regole scritte e committate prima del
calcolo).

    python -m stock.prove.p071            # DTB3 di FRED, calendario e barre di Alpaca: gira su GitHub (azioni-ricerca, prova=p071)
    python -m stock.prove.p071 --finta    # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)

Il calcolo riusa la prova 68 (`p068.py`): le candele dai minuti della seduta (qui a blocchi da 1 minuto), l'esecuzione all'apertura del
minuto dopo, l'asta di chiusura, il conto con i costi di ogni ordine e lo scarto misurato, i contanti al tasso, l'esame da sola e quello
della miscela, le letture e gli archivi delle barre del 2016-2024 (già scaricati per la 68: un lancio dopo la 68 non riscarica niente).
Dalla 68b: il VWAP su (massimo + minimo + chiusura)/3 (`vwap_hlc3`), i tagli dei periodi, il conto che arriva a zero e il conto
operazione per operazione (per il controllo dello studio da 25'000 dollari). Tutti i prezzi restano fuori dal repository: nel repository
vanno solo i risultati e i rendimenti di ogni giorno.
"""
from __future__ import annotations

import contextlib
import math
import sys
from collections import Counter
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta

import numpy as np
import pandas as pd

from stock.prove import p068, p068b
from stock.prove.p001 import MEZZO_SCARTO, PB, QUI, carica_serie, salva_serie
from stock.prove.p035 import sr, tot
from stock.prove.p059 import esito, sui_giorni
from stock.prove.p063 import correlazione, negli_anni, riga_miscela
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import confronti
from stock.simulatore.costi import Costi

NY = p068.NY
SIMBOLI = ("QQQ", "SPY")
PREFISSO = "P071_"
MINUTI = 1                                   # le candele da 1 minuto (la prova 68: 3)
DATI_DAL, FINO = p068.DATI_DAL, p068.FINO    # il 2016-2024
DECIDE_DAL = date(2016, 2, 1)
CHIUSO_DAL = date(2025, 1, 1)                # il periodo chiuso (2025 - settembre 2026): non si chiede e non si usa
STUDIO_DAL, STUDIO_AL = date(2018, 1, 2), date(2023, 9, 28)          # il controllo dello studio, su QQQ
CAPITALE_STUDIO = 25_000.0
COSTI_STUDIO = Costi(per_azione=0.0005)      # 0,0005 dollari per azione, senza minimo, niente scarto, niente slittamento
STUDIO = {"guadagno": 6.71, "anno": 0.43, "volatilita": 0.18, "sharpe": 2.1, "perdita": -0.094}
TENERE_STUDIO = {"guadagno": 1.26, "anno": 0.15, "volatilita": 0.25, "sharpe": 0.7, "perdita": -0.356}
MISURA_STUDIO = {"quota": 0.56, "sopra": 320.0, "sotto": -280.0}       # QQQ 2018-2023, dollari per azione
TOLLERANZA = 1e-9                            # vedi AMBIGUITA: «uguale al VWAP» entro un miliardesimo del prezzo
COLONNE_MINUTI = ["open", "high", "low", "close", "volume"]
MOTIVI = ("al giro", "alla chiusura del giorno")
EVENTI = ("ingresso dopo la prima candela (quella delle 9:30 manca, è senza volume o chiude uguale al VWAP)",
          "segnale all'ultima candela della seduta: niente (né ingresso né giro)",
          "giorno con le candele ma senza ingresso",
          "asta senza la barra al giorno (la chiusura dell'ultimo minuto)")
GIORNI_CHIUSI_FINTI = 3                      # le fonti finte danno anche 3 giorni del periodo chiuso: i tagli li tolgono
TOLLERANZA_GIORNI = 2                        # vedi AMBIGUITA: i giorni di decisione senza dati che ogni tipo di dato tollera (come la 68b)
QUOTA_MINUTI = 0.95                          # vedi AMBIGUITA: un giorno con candele per meno del 95% dei minuti della seduta è incompleto
ASTA_ENTRO = timedelta(minutes=5)            # da leggere: per QQQ (Nasdaq) gli ordini per l'asta di chiusura si mandano fino alle 15:55
RISULTATI = QUI / "P071_risultati.md"

AMBIGUITA = [
    ("* **Le candele da 1 minuto** sono quelle della prova 68 (`p068.candele_da_minuti`) con blocchi da 1 minuto: ogni minuto della "
     "seduta del calendario di Alpaca (apertura ≤ t < chiusura, comprese le chiusure alle 13:00) è una candela; i minuti doppi tengono "
     "l'ultimo, quelli con un prezzo mancante o non positivo non contano; un minuto che manca non c'è e nessun giorno si toglie per i "
     "minuti mancanti (390 candele nei giorni interi, 210 nelle chiusure alle 13:00). Le barre al minuto sono quelle della prova 68 "
     "(`p068.minuti_veri`: l'archivio delle prove 1-23 o gli archivi scaricati per la 68, feed «sip», come scambiate), fino al 31 "
     "dicembre 2024."),
    ("* **Il VWAP** è `p068b.vwap_hlc3`: la somma di (massimo + minimo + chiusura)/3 × volume divisa per la somma dei volumi, dalla prima "
     "candela della seduta a quella compresa; se il volume fino lì è zero il VWAP non c'è e la candela non è né sopra né sotto. Riparte "
     "ogni giorno, quindi non serve correggere i frazionamenti."),
    ("* **Sopra, sotto, uguale**: la chiusura è «uguale» al VWAP se la differenza è entro un miliardesimo del prezzo (|C − VWAP| ≤ "
     "10⁻⁹ × C). Serve solo per gli arrotondamenti dei conti con la virgola: una prima candela con massimo, minimo e chiusura uguali ha il "
     "VWAP uguale alla chiusura, ma il calcolo può dare una differenza all'ultima cifra. Una chiusura uguale non cambia niente."),
    ("* **L'ingresso** è il primo lato della giornata: di norma la chiusura della candela delle 9:30 contro il VWAP calcolato su di lei, "
     "eseguito all'apertura della candela delle 9:31. Se la candela delle 9:30 manca, è senza volume o chiude uguale al VWAP, si entra "
     "alla prima candela dopo che chiude sopra o sotto (le regole: «sempre dentro»; si conta). Ogni ordine si esegue all'apertura del "
     "primo minuto della seduta dopo la candela (se il minuto subito dopo manca, il primo che c'è: come la prova 68)."),
    ("* **Il giro**: alla chiusura di una candela dall'altra parte rispetto alla posizione, all'apertura del minuto dopo **due ordini** "
     "allo stesso prezzo, la chiusura e la nuova apertura, ognuno con i suoi costi (le regole: «un giro costa due volte»); la nuova "
     "posizione è il 98% del conto dopo la chiusura. **Una candela senza un minuto dopo nella seduta** (l'ultima, anche quando mancano gli "
     "ultimi minuti) non fa né ingressi né giri (le regole: «un giro segnato dall'ultima candela prima della chiusura non si fa»; si "
     "conta)."),
    ("* **L'asta di chiusura** come la prova 68: la chiusura della barra al giorno di Alpaca (come scambiata), con i costi di un ordine; "
     "senza la barra al giorno, la chiusura dell'ultimo minuto della seduta (si conta). L'ora dell'asta è la chiusura del calendario."),
    ("* **I dati completi** (prima di salvare le serie e di scrivere i risultati, come la prova 68b): per QQQ e per lo SPY, nei giorni "
     "di borsa del calendario dal 1° febbraio 2016 al 31 dicembre 2024, ci si ferma senza scrivere niente se più di **2 giorni** "
     "(`TOLLERANZA_GIORNI`) sono senza la chiusura della barra al giorno (l'asta), o più di 2 senza candele, o più di 2 con candele per "
     "**meno del 95% dei minuti della seduta** (`QUOTA_MINUTI`: servono almeno 371 candele dei 390 minuti, 200 dei 210 nelle chiusure "
     "alle 13:00; una sosta di 15 minuti di tutto il mercato lascia 375 candele e passa). I tre tipi si contano ognuno per sé. Un archivio "
     "con un anno senza minuti ferma quindi la prova. Entro la tolleranza quei giorni restano come dicono le altre ambiguità (senza "
     "candele in contanti, senza la barra al giorno l'asta dall'ultimo minuto, un minuto che manca non c'è) e si elencano nei dati."),
    ("* **Il conto** è quello della prova 68 (`p068.conto`) con una parte sola: 100'000 dollari in contanti alla chiusura del giorno di "
     "borsa prima del 1° febbraio 2016; ogni ingresso compra o vende allo scoperto per il **98% del conto del momento**, in azioni "
     "frazionarie; ogni ordine paga metà dello scarto misurato (SPY 0,185 e QQQ 0,28 punti base per lato, le prove 1 e 2) e 0,5 punti base "
     "di slittamento sul suo valore, più le commissioni di Interactive Brokers «fisso» (0,005 dollari per azione, almeno 1 dollaro, al "
     "massimo l'1% del valore) sulle azioni arrotondate per eccesso. I costi doppi raddoppiano tutto. Lo scoperto in giornata non paga "
     "prestito. Un conto che arrivasse a zero si chiude come nella prova 68b (`p068b.chiudi_a_zero`)."),
    ("* **I contanti al tasso, oltre i contanti, l'asticella, i trimestri e il tenere lo SPY** come la prova 68 (`p068.con_i_contanti`, "
     "`p068.esami`): il DTB3 del giorno prima /360 per giorno di calendario, sulla parte del periodo senza posizione (1 − minuti con la "
     "posizione / (1440 × giorni di calendario)); ogni Sharpe, il t, l'asticella e i trimestri oltre i contanti; l'asticella con le serie "
     "salvate prima del lancio (senza le `P071_` di un lancio di prima) più le 4 della prova; la soglia dello Sharpe corretto è 0,80."),
    ("* **Il periodo chiuso non si tocca**: il calendario, le barre al giorno, le azioni societarie e i minuti si chiedono solo fino al 31 "
     "dicembre 2024 (le funzioni della prova 68); ogni pezzo si taglia al 2016-2024 appena arriva (`p068b.taglia_*`) e poi si controllano "
     "i giorni del calendario, delle barre, dei minuti, delle candele, delle operazioni, dei rendimenti e delle serie: un giorno dal 1° "
     "gennaio 2025 ferma la prova senza scrivere niente."),
    ("* **Il controllo dello studio** (QQQ dal 2 gennaio 2018 al 28 settembre 2023, da leggere): le stesse operazioni di QQQ della prova "
     "in quei giorni, un conto operazione per operazione (`p068b.conto_operazioni`, gli stessi passi di `p068.conto`) da **25'000 dollari** "
     "in contanti alla chiusura del giorno di borsa prima; ogni posizione il 98% del conto come la regola della prova (lo studio scrive "
     "«tutto il capitale»: la differenza è il 2% della posizione); commissioni di 0,0005 dollari per azione sulle azioni arrotondate per "
     "eccesso, senza minimo né massimo, niente scarto né slittamento; **senza i contanti al tasso** (lo studio non li conta). All'anno: "
     "(1 + guadagno)^(252 / giorni) − 1; volatilità: la deviazione standard dei rendimenti di ogni giorno × √252; Sharpe: la media diviso "
     "la deviazione standard dei rendimenti di ogni giorno × √252, senza togliere il tasso (lo studio non dice come lo conta); perdita "
     "massima sul conto alla chiusura dei giorni, dal picco che comprende il capitale iniziale (una perdita del primo giorno conta; per il "
     "tenere, dalla chiusura del giorno di borsa prima). Accanto lo stesso conto senza costi e con i costi della prova, e il tenere QQQ con i "
     "dividendi (`p068b.chiusure_rettificate`) sugli stessi giorni."),
    ("* **La misura «sopra contro sotto»** (da leggere): ogni candela con il suo lato (sopra, sotto, uguale o senza VWAP); la quota è le "
     "candele sopra diviso tutte le candele; **la variazione del minuto dopo** è la chiusura della candela dopo nella stessa seduta meno "
     "la chiusura della candela, in dollari per azione (prezzi come scambiati) e in punti base (il rapporto − 1); l'ultima candela di ogni "
     "seduta non ha variazione (niente notte); le variazioni si sommano per lato. Per anno dal 1° febbraio 2016, su tutto il periodo e sul "
     "periodo dello studio."),
    ("* **Le letture**: il guadagno di un'operazione prima dei costi è verso × (prezzo d'uscita / prezzo d'ingresso − 1); il t sulla "
     "media di ogni giorno (le operazioni dello stesso giorno non sono indipendenti); **i giri al giorno** sono le operazioni chiuse da un "
     "giro diviso i giorni di borsa; la fascia oraria è quella dell'ingresso (come la prova 68). **La correlazione con la prova 68**: sui "
     "rendimenti con i costi e i contanti, nei giorni in comune, con le serie `P068_` salvate (senza le miscele). **L'asta per le "
     "posizioni aperte negli ultimi 5 minuti** (`ASTA_ENTRO`; per QQQ, al Nasdaq, gli ordini per l'asta di chiusura non si mandano più "
     "dopo le 15:55: la regola chiude all'asta anche loro, e la regola non cambia): le operazioni chiuse all'asta con l'ingresso alla "
     "chiusura del calendario meno 5 minuti o dopo (dalle 15:55, dalle 12:55 nelle chiusure alle 13:00), con il guadagno prima dei costi "
     "all'asta e alla chiusura dell'ultimo minuto della seduta; e per tutte le operazioni chiuse all'asta la differenza fra il prezzo "
     "dell'asta e la chiusura dell'ultimo minuto nel verso della posizione, verso × (asta / ultimo minuto − 1), in punti base."),
]


# --- le candele e il VWAP (senza rete) ---------------------------------------------------------------------------------------------------
@contextlib.contextmanager
def _blocchi_da_un_minuto() -> Iterator[None]:
    """Le funzioni delle candele della prova 68 con blocchi da 1 minuto (`p068.MINUTI` vale 3), solo per la durata della chiamata."""
    prima = p068.MINUTI
    p068.MINUTI = MINUTI
    try:
        yield
    finally:
        p068.MINUTI = prima


def candele_da_minuti(minuti: pd.DataFrame | None, cal: pd.DataFrame) -> p068.Candele:
    """Le candele da 1 minuto della seduta (`p068.candele_da_minuti` con blocchi da 1 minuto), con il VWAP su (H+L+C)/3 dalla prima
    candela della seduta (`p068b.vwap_hlc3`)."""
    with _blocchi_da_un_minuto():
        cd = p068.candele_da_minuti(minuti, cal)
    cd.vwap = p068b.vwap_hlc3(cd)
    return cd


def info_candele(cd: p068.Candele) -> dict:
    """I giorni con candele, quanti con meno candele dei minuti della seduta, le candele (`p068.info_candele` con 1 minuto)."""
    with _blocchi_da_un_minuto():
        return p068.info_candele(cd)


def giorni_parziali(cd: p068.Candele) -> list[date]:
    """I giorni con candele per meno del 95% (`QUOTA_MINUTI`) dei minuti della seduta del calendario (vedi AMBIGUITA)."""
    if not len(cd):
        return []
    gg, primo, quante = np.unique(cd.giorno, return_index=True, return_counts=True)
    attese = (cd.chiusura[primo] - cd.apertura[primo]) / 6e10
    return sorted(gg[quante < QUOTA_MINUTI * attese].astype(object))


def mancanti(giorni: Iterable[date], presenti: Iterable) -> list[date]:
    """I giorni di `giorni` che non sono fra i `presenti`."""
    p = {_come_data(g) for g in presenti}
    return sorted(g for g in giorni if g not in p)


def controlla_completi(mancano: Mapping[str, Sequence[date]], quanti: int, cosa: str) -> None:
    """I dati completi (vedi AMBIGUITA): per ogni tipo i giorni di decisione senza quel dato (o incompleti); oltre `TOLLERANZA_GIORNI` in
    un tipo ci si ferma senza scrivere niente."""
    troppi = {k: sorted(v) for k, v in mancano.items() if len(v) > TOLLERANZA_GIORNI}
    if troppi:
        raise SystemExit(f"prova 71 fermata: dati incompleti {cosa}: " + "; ".join(
            f"{k} {len(v)} dei {quanti} giorni del calendario (il primo {v[0]})" for k, v in troppi.items())
            + f" (se ne tollerano {TOLLERANZA_GIORNI} per tipo). La fonte non ha dato tutto: niente si scrive.")


def lati(c: np.ndarray, w: np.ndarray) -> np.ndarray:
    """+1 la chiusura sopra il VWAP, −1 sotto, 0 uguale (entro la tolleranza) o senza VWAP."""
    c, w = np.asarray(c, float), np.asarray(w, float)
    with np.errstate(invalid="ignore"):
        d, tol = c - w, TOLLERANZA * np.abs(c)
        return np.where(d > tol, 1, np.where(d < -tol, -1, 0)).astype(np.int64)


# --- le operazioni (senza rete) ----------------------------------------------------------------------------------------------------------
def operazioni(cd: p068.Candele, asta: Mapping[date, float], dal: date) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Le operazioni nei giorni dal `dal`: alla chiusura di ogni candela, se il lato (sopra o sotto il VWAP) è diverso dalla posizione, si
    entra o si gira all'apertura del minuto dopo; una chiusura uguale non cambia niente; una candela senza minuto dopo nella seduta non fa
    niente; tutto chiuso all'asta. Le righe nelle colonne di `p068.operazioni`; gli eventi contati."""
    righe: list[tuple] = []
    eventi: list[tuple] = []
    n = len(cd)
    if not n:
        return pd.DataFrame(columns=p068.COLONNE_OP), pd.DataFrame(columns=["giorno", "evento"])
    lato = lati(cd.c, cd.vwap).tolist()
    stesso = np.r_[False, cd.giorno[1:] == cd.giorno[:-1]]
    inizi = np.flatnonzero(~stesso)
    fini = np.r_[inizi[1:] - 1, n - 1]
    ok_, te_, pe_, c_, k_ = (cd.t_esec >= 0).tolist(), cd.t_esec.tolist(), cd.p_esec.tolist(), cd.c.tolist(), cd.k.tolist()
    dal64 = np.datetime64(dal, "D")
    for a, b in zip(inizi.tolist(), fini.tolist()):
        if cd.giorno[a] < dal64:
            continue
        g = cd.giorno[a].astype(object)
        ap, ch = int(cd.apertura[a]), int(cd.chiusura[a])
        p_asta = asta.get(g)
        dalla_barra = p_asta is None or not np.isfinite(p_asta) or p_asta <= 0
        if dalla_barra:
            p_asta = c_[b]
        pos, t_in, p_in, entrato = 0, 0, 0.0, False
        for k in range(a, b + 1):
            s = lato[k]
            if s == 0 or s == pos:
                continue
            if not ok_[k]:                              # nessun minuto dopo nella seduta: né ingresso né giro
                eventi.append((g, EVENTI[1]))
                continue
            if pos:
                righe.append(p068._riga(g, pos, t_in, p_in, te_[k], pe_[k], MOTIVI[0], False, ap, ch))
            elif k != a or k_[a] != 0:
                eventi.append((g, EVENTI[0]))
            pos, t_in, p_in, entrato = s, te_[k], pe_[k], True
        if pos:
            if dalla_barra:
                eventi.append((g, EVENTI[3]))
            righe.append(p068._riga(g, pos, t_in, p_in, ch, p_asta, MOTIVI[1], True, ap, ch))
        elif not entrato:
            eventi.append((g, EVENTI[2]))
    return pd.DataFrame(righe, columns=p068.COLONNE_OP), pd.DataFrame(eventi, columns=["giorno", "evento"])


def ultimi_minuti(cd: p068.Candele) -> dict[date, float]:
    """La chiusura dell'ultima candela (l'ultimo minuto che c'è) della seduta di ogni giorno."""
    if not len(cd):
        return {}
    fini = np.r_[np.flatnonzero(cd.giorno[1:] != cd.giorno[:-1]), len(cd) - 1]
    return dict(zip(cd.giorno[fini].astype(object), cd.c[fini].astype(float).tolist()))


def asta_tardi(ops: pd.DataFrame, ultimo: Mapping[date, float]) -> dict:
    """Da leggere (vedi AMBIGUITA, le letture; non cambia l'esito): le operazioni chiuse all'asta con l'ingresso negli ultimi 5 minuti
    della seduta (`ASTA_ENTRO`), con il guadagno prima dei costi all'asta e alla chiusura dell'ultimo minuto; per tutte quelle chiuse
    all'asta, verso × (asta / ultimo minuto − 1). In punti base."""
    a = ops[ops["asta"].astype(bool).to_numpy()] if len(ops) else ops
    verso, p_in, p_out = (a[x].to_numpy(float) for x in ("verso", "p_in", "p_out"))
    u = np.array([ultimo.get(g, np.nan) for g in a["giorno"]], dtype=float)
    tardi = a["t_in"].to_numpy(np.int64) >= a["t_out"].to_numpy(np.int64) - int(ASTA_ENTRO.total_seconds() * 1e9)
    all_asta, all_ultimo, diff = verso * (p_out / p_in - 1) / PB, verso * (u / p_in - 1) / PB, verso * (p_out / u - 1) / PB

    def media(x: np.ndarray) -> float:
        x = x[np.isfinite(x)]
        return float(x.mean()) if len(x) else float("nan")
    return {"all_asta": len(a), "tardi": int(tardi.sum()), "pb_asta": media(all_asta[tardi]), "somma_asta": float(np.nansum(all_asta[tardi])),
            "pb_ultimo": media(all_ultimo[tardi]), "somma_ultimo": float(np.nansum(all_ultimo[tardi])), "differenza": media(diff),
            "differenza_assoluta": media(np.abs(diff))}


def con_lordo(ops: pd.DataFrame, simbolo: str) -> pd.DataFrame:
    """Le operazioni con il simbolo e il guadagno prima dei costi: verso × (uscita / ingresso − 1)."""
    o = ops.assign(simbolo=simbolo)
    o["lordo"] = o["verso"].astype(float) * (o["p_out"].astype(float) / o["p_in"].astype(float) - 1)
    return o


# --- la misura «sopra contro sotto» (senza rete) -----------------------------------------------------------------------------------------
COLONNE_MISURA = ["candele", "sopra", "sotto", "uguali", "quota", "dollari_sopra", "dollari_sotto", "dollari_uguali", "pb_sopra",
                  "pb_sotto", "pb_uguali"]


def sopra_sotto(cd: p068.Candele, dal: date, al: date) -> pd.DataFrame:
    """La misura dello studio sulle candele dal `dal` all'`al`, per anno e in tutto («tutto»): le candele, quante chiudono sopra, sotto e
    uguali (o senza VWAP), la quota sopra, e la somma delle variazioni del minuto dopo (la chiusura della candela dopo nella stessa seduta
    meno la chiusura) per lato, in dollari per azione e in punti base."""
    if not len(cd):
        return pd.DataFrame(columns=COLONNE_MISURA)
    m = (cd.giorno >= np.datetime64(dal, "D")) & (cd.giorno <= np.datetime64(al, "D"))
    dopo = np.r_[cd.giorno[1:] == cd.giorno[:-1], False]
    c_dopo = np.r_[cd.c[1:], np.nan]
    x = pd.DataFrame({"anno": (cd.giorno.astype("datetime64[Y]").astype(np.int64) + 1970).astype(str), "lato": lati(cd.c, cd.vwap),
                      "dc": np.where(dopo, c_dopo - cd.c, 0.0), "db": np.where(dopo, c_dopo / cd.c - 1, 0.0) / PB})[m]

    def riga(y: pd.DataFrame) -> dict:
        su, giu, ug = y["lato"] == 1, y["lato"] == -1, y["lato"] == 0
        return {"candele": len(y), "sopra": int(su.sum()), "sotto": int(giu.sum()), "uguali": int(ug.sum()),
                "quota": float(su.mean()) if len(y) else float("nan"),
                "dollari_sopra": float(y.loc[su, "dc"].sum()), "dollari_sotto": float(y.loc[giu, "dc"].sum()),
                "dollari_uguali": float(y.loc[ug, "dc"].sum()), "pb_sopra": float(y.loc[su, "db"].sum()),
                "pb_sotto": float(y.loc[giu, "db"].sum()), "pb_uguali": float(y.loc[ug, "db"].sum())}
    righe = {a: riga(y) for a, y in x.groupby("anno", sort=True)}
    righe["tutto"] = riga(x)
    return pd.DataFrame.from_dict(righe, orient="index", columns=COLONNE_MISURA)


# --- il conto (senza rete) ---------------------------------------------------------------------------------------------------------------
def conto_tre(ops: pd.DataFrame, giorni: list[date], prima: date, costi: Costi, tassi: pd.Series, simbolo: str) -> dict:
    """Il conto della prova 68 (`p068.conto`, una parte) con i costi, i costi doppi e senza costi, e i contanti al tasso; un conto che
    arriva a zero o sotto si chiude (`p068b.chiudi_a_zero`)."""
    def elenco_di(d: date) -> tuple[str, ...]:
        return (simbolo,)
    per = {simbolo: p068.per_giorno(ops)}
    out = {nome: p068b.chiudi_a_zero(p068.conto(giorni, prima, elenco_di, 1, per, {simbolo: cc}))
           for nome, cc in (("costi", costi), ("costi doppi", costi.raddoppiati()), ("senza costi", Costi()))}
    zero = {k: x["rendimenti"] for k, x in out.items()}
    g = {k: p068b.chiudi(p068.con_i_contanti(zero[k], out[k]["fuori"], prima, tassi), out[k]["chiuso"]) for k in zero}
    return {"out": out, "zero": zero, "g": g}


def perdita(r: pd.Series) -> float:
    """La perdita massima dal picco sui valori alla chiusura dei giorni, dal valore del giorno prima del primo rendimento (1): una perdita
    del primo giorno conta (`dd` della prova 35 parte dal primo giorno e non la vede)."""
    if not len(r):
        return float("nan")
    return p068b.perdita_massima(np.r_[1.0, np.cumprod(1 + np.asarray(r, dtype=float))])


def numeri(r: pd.Series) -> dict:
    """Guadagno totale, all'anno ((1 + guadagno)^(252 / giorni) − 1), volatilità annua, Sharpe annuo sui rendimenti di ogni giorno (senza
    togliere il tasso) e perdita massima sulle chiusure dei giorni, dal capitale iniziale (`perdita`)."""
    nan = float("nan")
    n = len(r)
    t = tot(r) if n else nan
    return {"guadagno": t, "anno": (1 + t) ** (252 / n) - 1 if n and 1 + t > 0 else nan,
            "volatilita": float(r.std(ddof=1)) * math.sqrt(252) if n > 1 else nan, "sharpe": sr(r) if n > 1 else nan,
            "perdita": perdita(r), "giorni": n}


def controllo_studio(ops: pd.DataFrame, cal: list[date], rett_qqq: pd.Series, costi_prova: Costi) -> dict | None:
    """Il controllo dello studio (da leggere): le operazioni di QQQ dal 2 gennaio 2018 al 28 settembre 2023 su un conto operazione per
    operazione da 25'000 dollari (`p068b.conto_operazioni`), con i costi dello studio, senza costi e con i costi della prova, senza i
    contanti al tasso; accanto il tenere QQQ con i dividendi. None se il periodo non è nei dati."""
    giorni = [g for g in cal if STUDIO_DAL <= g <= STUDIO_AL]
    if not giorni or cal.index(giorni[0]) == 0:
        return None
    prima = cal[cal.index(giorni[0]) - 1]
    dentro = set(giorni)
    o = ops[[g in dentro for g in ops["giorno"]]] if len(ops) else ops
    versioni = {"studio": COSTI_STUDIO, "senza": Costi(), "prova": costi_prova}
    conti = {}
    for k, cc in versioni.items():
        x = p068b.conto_operazioni(o, giorni, prima, cc, CAPITALE_STUDIO)
        conti[k] = {**numeri(x["rendimenti"]), "soldi": x["soldi"], "chiuso": x["chiuso"], "finale": float(x["valori"].iloc[-1])}
    return {"giorni": giorni, "prima": prima, "conti": conti, "tenere": numeri(sui_giorni(rett_qqq, [prima, *giorni])[0]),
            "operazioni": len(o), "giri": int((o["motivo"] == MOTIVI[0]).sum()) if len(o) else 0}


# --- il periodo chiuso (senza rete) ------------------------------------------------------------------------------------------------------
def _come_data(g) -> date:
    return g if isinstance(g, date) and not isinstance(g, datetime) else pd.Timestamp(g).date()


def controlla_periodo(dal: date, al: date) -> None:
    """Un periodo da calcolare deve stare nel 2016-2024: il periodo chiuso (dal 1° gennaio 2025) non si usa."""
    if dal < DATI_DAL or al >= CHIUSO_DAL or al < dal:
        raise SystemExit(f"prova 71 fermata: il periodo dal {dal} al {al} esce dal {DATI_DAL} - {FINO} (il periodo chiuso comincia il "
                         f"{CHIUSO_DAL} e non si usa). Niente si scrive.")


def controlla_date(giorni: Iterable, dal: date, al: date, cosa: str) -> None:
    """Il controllo dei tagli: ogni giorno dal `dal` all'`al` (dentro il 2016-2024); un giorno fuori, e soprattutto uno del periodo
    chiuso, ferma la prova senza scrivere niente."""
    controlla_periodo(dal, al)
    fuori = sorted({g for g in map(_come_data, giorni) if not dal <= g <= al})
    if fuori:
        chiusi = [g for g in fuori if g >= CHIUSO_DAL]
        raise SystemExit(f"prova 71 fermata: {cosa}: {len(fuori)} giorni fuori dal {dal} - {al} (il primo {fuori[0]}"
                         + (f"; {len(chiusi)} nel periodo chiuso, il primo {chiusi[0]}" if chiusi else "")
                         + "). Un taglio non ha funzionato: niente si scrive.")


# --- le fonti dei dati -------------------------------------------------------------------------------------------------------------------
@dataclass
class Fonti:
    calendario: Callable[[], pd.DataFrame]                                      # data → apertura, chiusura (ora di New York)
    giorno: Callable[[list[str]], dict[str, pd.DataFrame | None]]               # barre al giorno come scambiate
    azioni: Callable[[list[str]], dict[str, pd.DataFrame | None]]               # azioni societarie (i dividendi del tenere)
    minuti: Callable[[str, pd.DataFrame, list[date]], tuple[pd.DataFrame | None, dict[int, str]]]   # i minuti, la fonte per anno


def fonti_vere() -> Fonti:
    """Le fonti della prova 68, con i suoi archivi fuori dal repository (si chiede solo il 2016-2024)."""
    return Fonti(p068.calendario_vero, p068.giorno_vero, p068.azioni_vere, p068.minuti_veri)


def fonti_finte(seme: int = 71, fine: date = FINO, effetto: float = 0.08) -> Fonti:
    """Solo per la prova locale e i test, senza rete (nessun prezzo vero: i dati inventati di `p068.fonti_finte` dal 4 gennaio 2016 a
    `fine`). Le fonti finte **danno più del chiesto**: 3 giorni del periodo chiuso (gennaio 2025) nel calendario, nelle barre al giorno e
    nei minuti, e un dividendo del 2025 nelle azioni societarie; i tagli del programma devono toglierli."""
    base = p068.fonti_finte(seme, fine, effetto)
    cal_base = base.calendario()
    chiusi = [d.date() for d in pd.bdate_range(CHIUSO_DAL + timedelta(days=1), periods=GIORNI_CHIUSI_FINTI)]
    ap = pd.DatetimeIndex([pd.Timestamp(datetime.combine(d, time(9, 30))) for d in chiusi]).tz_localize(NY)
    ch = pd.DatetimeIndex([pd.Timestamp(datetime.combine(d, time(16, 0))) for d in chiusi]).tz_localize(NY)
    cal_df = pd.concat([cal_base, pd.DataFrame({"apertura": ap, "chiusura": ch}, index=pd.Index(chiusi))])
    fatti: dict[str, tuple[pd.DataFrame, pd.DataFrame]] = {}

    def nel_chiuso(s: str) -> tuple[pd.DataFrame, pd.DataFrame]:
        if s not in fatti:
            rng = np.random.default_rng(seme * 1_000 + sum(map(ord, s)))
            pezzi, giorno = [], []
            for d, a in zip(chiusi, ap):
                cl = 100.0 * np.exp(np.cumsum(rng.normal(0, 7e-4, 390)))
                op = np.r_[100.0, cl[:-1]]
                t = (a + pd.to_timedelta(np.arange(390), unit="min")).tz_convert("UTC")
                pezzi.append(pd.DataFrame({"open": op, "high": np.maximum(op, cl) * 1.0002, "low": np.minimum(op, cl) * 0.9998,
                                           "close": cl, "volume": 1_000.0}, index=t.rename("t")))
                giorno.append({"open": op[0], "high": float(np.max(cl)), "low": float(np.min(cl)), "close": float(cl[-1]),
                               "volume": 390_000.0})
            gi = pd.DatetimeIndex([p068.mezzanotte_ny(d) for d in chiusi]).rename("t")
            fatti[s] = (pd.concat(pezzi), pd.DataFrame(giorno, index=gi))
        return fatti[s]

    def giorno(simboli: list[str]) -> dict[str, pd.DataFrame | None]:
        b = base.giorno(simboli)
        return {s: pd.concat([b[s], nel_chiuso(s)[1]]).sort_index() for s in simboli}

    def azioni(simboli: list[str]) -> dict[str, pd.DataFrame | None]:
        a = base.azioni(simboli)
        riga = pd.DataFrame([{"data": chiusi[1], "tipo": "dividendo", "rapporto": 1.0, "importo": 0.5, "nuovo": ""}])
        return {s: pd.concat([a[s], riga], ignore_index=True) if len(a[s]) else riga for s in simboli}

    def minuti(s: str, cal: pd.DataFrame, giorni: list[date]) -> tuple[pd.DataFrame | None, dict[int, str]]:
        m, fonte = base.minuti(s, cal, giorni)
        return pd.concat([m, nel_chiuso(s)[0]]).sort_index(), {**fonte, CHIUSO_DAL.year: "finte (periodo chiuso: i tagli le tolgono)"}
    return Fonti(lambda: cal_df, giorno, azioni, minuti)


# --- il calcolo --------------------------------------------------------------------------------------------------------------------------
def nome_serie(simbolo: str) -> str:
    return f"{PREFISSO}{simbolo}"


def calcola_con(f: Fonti, tassi: pd.Series) -> dict:
    """Il 2016-2024 di QQQ e dello SPY: le candele, le operazioni, la misura, i conti, il controllo dello studio (solo dati tagliati al
    2016-2024 e controllati)."""
    controlla_periodo(DATI_DAL, FINO)
    cal_df = p068b.taglia_calendario(f.calendario().sort_index(), DATI_DAL, FINO)
    cal = p068.controlla_calendario(cal_df)
    cal_df = cal_df.loc[cal]
    controlla_date(cal, DATI_DAL, FINO, "il calendario")
    barre = {s: p068b.taglia_ny(x, DATI_DAL, FINO) for s, x in f.giorno(list(SIMBOLI)).items()}
    az = {s: p068b.taglia_azioni(x, DATI_DAL, FINO) for s, x in f.azioni(list(SIMBOLI)).items()}
    for s in SIMBOLI:
        controlla_date(p068b.giorni_ny(barre.get(s)), DATI_DAL, FINO, f"le barre al giorno di {s}")
        x = az.get(s)
        controlla_date([] if x is None or x.empty else x["data"], DATI_DAL, FINO, f"le azioni societarie di {s}")
    giorni = [g for g in cal if g >= DECIDE_DAL]
    if not giorni or cal.index(giorni[0]) == 0:
        raise SystemExit(f"prova 71 fermata: nessun giorno di decisione dal {DECIDE_DAL} con un giorno di borsa prima.")
    prima = cal[cal.index(giorni[0]) - 1]
    mancano = {s: {"senza la barra al giorno (l'asta)": mancanti(giorni, p068.chiusure(barre.get(s)))} for s in SIMBOLI}
    for s in SIMBOLI:                                    # prima dei minuti: le barre al giorno incomplete fermano subito
        controlla_completi(mancano[s], len(giorni), f"di {s} dal {giorni[0]} al {giorni[-1]}")
    spy = p068.spy_rettificato(barre.get("SPY"), az.get("SPY"))
    rett_qqq = p068b.chiusure_rettificate(barre.get("QQQ"), az.get("QQQ"))
    costi = p068.costi_di({s: MEZZO_SCARTO[s] for s in SIMBOLI})
    titoli, parti = {}, {}
    for s in SIMBOLI:
        minuti, fonte = f.minuti(s, cal_df, p068.giorni_di(barre.get(s)))
        minuti = p068b.taglia_ny(minuti, DATI_DAL, FINO)
        controlla_date(p068b.giorni_ny(minuti), DATI_DAL, FINO, f"i minuti di {s}")
        cd = candele_da_minuti(minuti[COLONNE_MINUTI] if minuti is not None and len(minuti) else None, cal_df)
        del minuti
        if not len(cd):
            raise SystemExit(f"prova 71 fermata: nessuna barra al minuto di {s} nel 2016-2024: l'esame non si può fare.")
        controlla_date(np.unique(cd.giorno).astype(object), DATI_DAL, FINO, f"le candele di {s}")
        info = info_candele(cd)
        dentro = set(giorni)
        mancano[s]["senza candele"] = mancanti(giorni, info["giorni"])
        mancano[s][f"con candele per meno del {QUOTA_MINUTI:.0%} dei minuti della seduta"] = [
            g for g in giorni_parziali(cd) if g in dentro]
        controlla_completi(mancano[s], len(giorni), f"di {s} dal {giorni[0]} al {giorni[-1]}")
        op, ev = operazioni(cd, p068.chiusure(barre.get(s)), DECIDE_DAL)
        op = con_lordo(op, s)
        controlla_date(op["giorno"], DECIDE_DAL, FINO, f"le operazioni di {s}")
        titoli[s] = {"fonte": fonte, "frazionamenti": p068.frazionamenti(az.get(s)), **info, "mancano": mancano[s],
                     "misura": sopra_sotto(cd, DECIDE_DAL, FINO), "misura_studio": sopra_sotto(cd, STUDIO_DAL, STUDIO_AL)}
        tardi = asta_tardi(op, ultimi_minuti(cd))
        del cd
        k3 = conto_tre(op, giorni, prima, costi[s], tassi, s)
        for nome, x in k3["g"].items():
            controlla_date(x.index, DECIDE_DAL, FINO, f"i rendimenti di {s} ({nome})")
        parti[nome_serie(s)] = {"simbolo": s, "giorni": giorni, "prima": prima, **k3, "spy": sui_giorni(spy, [prima, *giorni])[0],
                                "ops": op, "eventi": Counter(ev["evento"]), "senza_candele": mancano[s]["senza candele"],
                                "asta_tardi": tardi}
    studio = controllo_studio(parti[nome_serie("QQQ")]["ops"], cal, rett_qqq, costi["QQQ"])
    return {"cal": cal, "cal_df": cal_df, "titoli": titoli, "parti": parti, "costi": costi, "studio": studio}


def calcola(finta: bool = False) -> dict:
    tassi, fonte_tassi = p068.tassi_dei_buoni(finta)     # prima di Alpaca: senza FRED ci si ferma subito
    f = fonti_finte() if finta else fonti_vere()
    return {**calcola_con(f, tassi), "tassi": tassi, "fonte_tassi": fonte_tassi}


def correlazioni_68(parti: Mapping[str, dict], serie: Mapping[str, pd.Series]) -> dict[str, dict[str, float]]:
    """La correlazione dei rendimenti con i costi di ogni parte con le serie salvate della prova 68 (senza le miscele)."""
    altre = {k: v for k, v in serie.items() if k.startswith("P068_") and not k.endswith("_miscela")}
    return {n: {k: correlazione(p["g"]["costi"], v) for k, v in sorted(altre.items())} for n, p in parti.items()}


# --- i testi -----------------------------------------------------------------------------------------------------------------------------
_pc, _n = p068b._pc, p068b._n


def tabella_studio(st: dict | None) -> list[str]:
    if st is None:
        return ["Il periodo dello studio non è nei dati."]
    k = st["conti"]
    col = ["Lo studio (dichiarato)", "Rifatto: i costi dello studio", "Rifatto: senza costi", "Rifatto: i costi della prova",
           "Tenere QQQ: lo studio", "Tenere QQQ: rifatto"]
    serie = [STUDIO, k["studio"], k["senza"], k["prova"], TENERE_STUDIO, st["tenere"]]

    def riga(nome: str, fn: Callable[[dict], str]) -> str:
        return f"| {nome} | " + " | ".join(fn(x) for x in serie) + " |"
    righe = ["| | " + " | ".join(col) + " |", "|---|" + "---|" * len(col),
             riga("Guadagno totale", lambda x: _pc(x["guadagno"])),
             riga("All'anno", lambda x: _pc(x["anno"])),
             riga("Volatilità annua", lambda x: _pc(x["volatilita"], False)),
             riga("Sharpe annuo (senza togliere il tasso)", lambda x: _n(x["sharpe"])),
             riga("Perdita massima", lambda x: _pc(x["perdita"])),
             ("| Il conto alla fine (dollari, da 25'000) | " + f"{CAPITALE_STUDIO * (1 + STUDIO['guadagno']):,.0f} | "
              + " | ".join(f"{k[v]['finale']:,.0f}" for v in ("studio", "senza", "prova")) + " | — | — |"),
             ("| Commissioni / scarto e slittamento (dollari) | — | "
              + " | ".join(f"{k[v]['soldi']['commissioni']:,.0f} / {k[v]['soldi']['scarto e slittamento']:,.0f}"
                           for v in ("studio", "senza", "prova")) + " | — | — |")]
    nd = len(st["giorni"])
    chiusi = [f"{v} il {k[v]['chiuso']}" for v in k if k[v]["chiuso"] is not None]
    righe += ["", (f"{nd} giorni di borsa dal {st['giorni'][0]} al {st['giorni'][-1]} (in contanti alla chiusura del {st['prima']}); "
                   f"{st['operazioni']} operazioni, {st['giri']} giri (**{st['giri'] / max(nd, 1):.1f} al giorno**)."
                   + (f" Conti arrivati a zero: {', '.join(chiusi)}." if chiusi else ""))]
    return righe


def _riga_misura(nome: str, r: Mapping) -> str:
    n = max(int(r["candele"]), 1)
    return (f"| {nome} | {int(r['candele']):,} | {r['sopra'] / n:.1%} | {r['sotto'] / n:.1%} | {r['uguali'] / n:.2%} | "
            f"{r['dollari_sopra']:+,.1f} / {r['pb_sopra']:+,.0f} | {r['dollari_sotto']:+,.1f} / {r['pb_sotto']:+,.0f} | "
            f"{r['dollari_uguali']:+,.1f} / {r['pb_uguali']:+,.0f} |")


def righe_misura(titoli: Mapping[str, dict]) -> list[str]:
    out = []
    for s in SIMBOLI:
        m, ms = titoli[s]["misura"], titoli[s]["misura_studio"]
        out += [f"#### {s}", "",
                ("| | Candele | Chiudono sopra il VWAP | Sotto | Uguali o senza VWAP | Il minuto dopo una chiusura sopra: dollari per azione "
                 "/ punti base | Dopo una chiusura sotto | Dopo una uguale |"), "|---|---|---|---|---|---|---|---|",
                *(_riga_misura(a if a != "tutto" else f"**{DECIDE_DAL} → {FINO}**", r) for a, r in m.iterrows())]
        if len(ms) and "tutto" in ms.index:
            out.append(_riga_misura(f"Il periodo dello studio ({STUDIO_DAL} → {STUDIO_AL})", ms.loc["tutto"]))
        if s == "QQQ":
            out.append(f"| **Lo studio, dichiarato** (QQQ 2018-2023) | — | {MISURA_STUDIO['quota']:.0%} | — | — | circa "
                       f"{MISURA_STUDIO['sopra']:+,.0f} / — | circa {MISURA_STUDIO['sotto']:+,.0f} / — | — |")
        out.append("")
    return out


def tabella_anni(p: dict) -> list[str]:
    """Per anno: giri al giorno, operazioni, guadagno prima dei costi, vincenti, comprate e vendute, il guadagno con i costi."""
    ops, gc = p["ops"], p["g"]["costi"]
    righe = [("| Anno | Giri al giorno | Operazioni | Prima dei costi (punti base a operazione, t per operazione) | Vincenti | Comprate "
              "(punti base, operazioni) | Vendute | Guadagno con i costi e i contanti |"), "|---|---|---|---|---|---|---|---|"]
    anni_g = Counter(g.year for g in p["giorni"])
    o = ops.assign(anno=[g.year for g in ops["giorno"]]) if len(ops) else ops.assign(anno=[])
    for y in sorted(anni_g):
        x = o[o["anno"] == y]
        v = x["lordo"].to_numpy(float)
        giri = int((x["motivo"] == MOTIVI[0]).sum())
        t = p068.t_di(v) if len(v) > 2 else float("nan")

        def pb(z: pd.DataFrame) -> str:
            return f"{z['lordo'].mean() / PB:+.2f} ({len(z)})" if len(z) else "—"
        righe.append(f"| {y} | {giri / anni_g[y]:.1f} | {len(x)} | {(v.mean() / PB if len(v) else float('nan')):+.2f} ({_n(t)}) | "
                     f"{_pc(float((v > 0).mean()) if len(v) else float('nan'), False)} | {pb(x[x['verso'] > 0])} | "
                     f"{pb(x[x['verso'] < 0])} | {_pc(tot(negli_anni(gc, {y})))} |")
    return righe


def righe_letture(p: dict, tassi: pd.Series, corr: Mapping[str, float]) -> list[str]:
    ops, gc, sp = p["ops"], p["g"]["costi"], p["spy"]
    nd = len(p["giorni"])
    soldi, soldi2 = p["out"]["costi"]["soldi"], p["out"]["costi doppi"]["soldi"]
    costi_tot = soldi["commissioni"] + soldi["scarto e slittamento"]
    sotto = float(p["out"]["senza costi"]["valori"].iloc[-1] - p["out"]["costi"]["valori"].iloc[-1])
    motivi = Counter(ops["motivo"])
    giri = motivi.get(MOTIVI[0], 0)
    fuori = pd.Series(p["out"]["costi"]["fuori"], dtype=float)
    con_ingresso = int(ops["giorno"].nunique()) if len(ops) else 0
    righe = [
        (f"* **Le operazioni**: {len(ops)} in {nd} giorni di borsa ({con_ingresso} con un ingresso); **{giri / max(nd, 1):.1f} giri al "
         f"giorno** ({giri} in tutto); durata media {ops['minuti'].astype(float).mean():.0f} minuti." if len(ops)
         else "* **Le operazioni**: nessuna."),
        (f"* **Il guadagno di un'operazione prima dei costi**: **{p068.media_pb(ops['lordo'])}**{p068.t_per_giorno(ops)}; mediana "
         f"{np.median(ops['lordo'].to_numpy(float)) / PB:+.2f} punti base." if len(ops) else "* **Il guadagno prima dei costi**: —."),
        (f"* **Comprate contro vendute** (prima dei costi): comprate {p068.media_pb(ops.loc[ops['verso'] > 0, 'lordo'])}"
         f"{p068.t_per_giorno(ops.loc[ops['verso'] > 0])}; vendute {p068.media_pb(ops.loc[ops['verso'] < 0, 'lordo'])}"
         f"{p068.t_per_giorno(ops.loc[ops['verso'] < 0])}."),
        f"* **Per ora del giorno** (all'ingresso; punti base prima dei costi, operazioni): {p068.parti_di(ops, 'fascia', p068.FASCE)}.",
        ("* **Le uscite**: " + ", ".join(f"{m} {motivi.get(m, 0)}" for m in MOTIVI) + "."),
        ("* **Gli eventi contati**: " + ", ".join(f"{k} {p['eventi'].get(k, 0)}" for k in EVENTI)
         + f"; giorni di borsa senza candele (in contanti) {len(p['senza_candele'])}."),
        (f"* **I costi pagati** (con i costi): commissioni {soldi['commissioni']:,.0f} dollari, scarto e slittamento "
         f"{soldi['scarto e slittamento']:,.0f}, su {soldi['scambiato']:,.0f} dollari scambiati (**{costi_tot / max(soldi['scambiato'], 1) / PB:.2f} "
         f"punti base per lato** in media); il conto finisce {sotto:,.0f} dollari sotto quello senza costi. Con i costi doppi: commissioni "
         f"{soldi2['commissioni']:,.0f}, scarto e slittamento {soldi2['scarto e slittamento']:,.0f}."),
        (f"* **I contanti al tasso**: la parte del periodo senza posizione in media il {fuori.mean():.1%}; guadagno totale con i costi "
         f"{tot(gc):+.1%} contro {tot(p['zero']['costi']):+.1%} con i contanti a zero."),
        ("* **La correlazione con la prova 68** (rendimenti con i costi, giorni in comune): "
         + (", ".join(f"{k} {v:.2f}" for k, v in corr.items()) if corr else "nessuna serie `P068_` salvata") + "."),
        riga_asta_tardi(p["asta_tardi"], nd),
    ]
    so = oltre_i_contanti(sp, tassi)
    for nome, anno in (("Il 2020", 2020), ("Il 2022", 2022)):
        x, s = negli_anni(gc, {anno}), negli_anni(sp, {anno})
        oa = ops[[g.year == anno for g in ops["giorno"]]] if len(ops) else ops
        if len(x) > 2:
            righe.append(f"* **{nome}**: la strategia {tot(x):+.1%} (Sharpe oltre i contanti {sr(oltre_i_contanti(x, tassi)):.2f}, perdita "
                         f"massima {perdita(x):.1%}), lo SPY {tot(s):+.1%} ({sr(negli_anni(so, {anno})):.2f}); prima dei costi "
                         f"{p068.media_pb(oa['lordo'])}; comprate {p068.media_pb(oa.loc[oa['verso'] > 0, 'lordo'])}, vendute "
                         f"{p068.media_pb(oa.loc[oa['verso'] < 0, 'lordo'])}.")
        else:
            righe.append(f"* **{nome}**: non c'è nel periodo.")
    return righe


def riga_asta_tardi(a: Mapping, nd: int) -> str:
    """La lettura dell'asta per le posizioni aperte negli ultimi 5 minuti (`asta_tardi`)."""
    return (f"* **L'asta per le posizioni aperte negli ultimi 5 minuti** (da leggere: la regola chiude all'asta anche loro, ma per QQQ, al "
            f"Nasdaq, gli ordini per l'asta di chiusura non si mandano più dopo le 15:55): {a['tardi']} operazioni delle {a['all_asta']} "
            f"chiuse all'asta ({a['tardi'] / max(nd, 1):.2f} al giorno); prima dei costi all'asta {a['pb_asta']:+.2f} punti base a "
            f"operazione ({a['somma_asta']:+,.0f} in tutto), alla chiusura dell'ultimo minuto {a['pb_ultimo']:+.2f} "
            f"({a['somma_ultimo']:+,.0f}). Su tutte le operazioni chiuse all'asta, l'asta contro la chiusura dell'ultimo minuto nel verso "
            f"della posizione: {a['differenza']:+.2f} punti base in media ({a['differenza_assoluta']:.2f} in valore assoluto).")


def righe_dei_dati(c: dict) -> list[str]:
    cal, cal_df, titoli = c["cal"], c["cal_df"], c["titoli"]
    anticipate = sum(1 for g in cal if pd.Timestamp(cal_df.loc[g, "chiusura"]).tz_convert(NY).time() != time(16, 0))

    def fonte(f: Mapping) -> str:
        return "/".join(f"{k} {n} anni" for k, n in Counter(f.values()).items()) or "nessun minuto"
    return [
        (f"* **Il calendario di Alpaca**: {len(cal)} giorni di borsa dal {cal[0]} al {cal[-1]}, di cui {anticipate} chiusure anticipate "
         "(210 candele)."),
        ("* **Le candele da 1 minuto** (giorni con candele; giorni con meno candele dei minuti della seduta; candele; la fonte dei "
         "minuti): " + "; ".join(f"{s} {len(titoli[s]['giorni'])}, {titoli[s]['incompleti']}, {titoli[s]['candele']:,}, "
                                 f"{fonte(titoli[s]['fonte'])}" for s in SIMBOLI) + "."),
        (f"* **I dati completi** (i giorni di borsa dal {DECIDE_DAL}; ci si ferma oltre {TOLLERANZA_GIORNI} giorni per tipo): "
         + "; ".join(f"{s} " + ", ".join(f"{k} {len(v)}" + (f" ({', '.join(map(str, v))})" if v else "")
                                        for k, v in titoli[s]["mancano"].items()) for s in SIMBOLI) + "."),
        ("* **I frazionamenti** (il VWAP riparte ogni giorno: non servono): "
         + (", ".join(f"{s} {d} ({r:g})" for s in SIMBOLI for d, r in titoli[s]["frazionamenti"]) or "nessuno") + "."),
        ("* **Lo scarto** (metà per lato, le prove 1 e 2): " + ", ".join(f"{s} {MEZZO_SCARTO[s] / PB:.3f} punti base" for s in SIMBOLI)
         + f"; slittamento {p068.SLITTAMENTO / PB:.1f} punti base per ordine; commissioni di Interactive Brokers «fisso»."),
        ("* **Il periodo chiuso**: i dati si chiedono fino al 31 dicembre 2024, si tagliano al 2016-2024 appena arrivano e i giorni si "
         "controllano (nessun giorno dal 1° gennaio 2025)."),
        ("* **I conti arrivati a zero o sotto** (le commissioni minime sulle azioni arrotondate per eccesso pesano su un conto che scende: "
         "il conto si chiude, quel giorno −100% e poi 0, come nella prova 68b; con i costi doppi a zero la condizione 3 dell'esame e quella "
         "dei costi doppi della miscela non passano): " + ("; ".join(f"{n} {k} il {d}" for n, p in c["parti"].items()
                                                              for k, d in p068b.azzerati(p["out"]).items()) or "nessuno") + "."),
    ]


def titolo_parte(p: dict) -> str:
    return f"{p['simbolo']}, il prezzo contro il VWAP sulle candele da 1 minuto"


def testo_risultati(c: dict, tutte: Mapping[str, pd.Series]) -> list[str]:
    parti, tassi = c["parti"], c["tassi"]
    blocchi, letture = [], []
    for nome, p in parti.items():
        blocchi += [f"### {nome} — {titolo_parte(p)}", "", *p068.tabella(p), "", *confronti.righe(p["e"]["go"]["costi"], p["e"]["spy_o"]),
                    "", riga_miscela(p["mi"]), ""]
        letture += [f"### {nome} — {titolo_parte(p)}", "", *righe_letture(p, tassi, c["corr_68"][nome]), "", "Per anno:", "",
                    *tabella_anni(p), ""]
    q, s = (parti[nome_serie(x)]["g"]["costi"] for x in SIMBOLI)
    passa = [n for n, p in parti.items() if p["e"]["passa"] or p["mi"]["entra"]]
    return [
        "# Prova 71 — risultati", "",
        (f"Calcolato da `python -m stock.prove.p071` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di `P071_vwap_1_minuto.md` "
         "(committate prima) e le funzioni delle prove 68 e 68b. Il calendario, le barre al minuto e al giorno (come scambiate, feed «sip») e "
         f"le azioni societarie da Alpaca (gli archivi della prova 68); {c['fonte_tassi']} (i contanti al tasso nelle ore senza posizione, il "
         "valore del giorno prima /360 per giorno di calendario). **Ogni Sharpe dell'esame, il t, i trimestri e l'asticella sono oltre i "
         f"contanti** (`METODO.md`, sezione 4). Nel conto dell'asticella: {len(tutte)} serie, tutte oltre i contanti (le serie salvate "
         "prima del lancio più le 4 della prova). Il periodo chiuso (dal 1° gennaio 2025) non si è chiesto né usato."), "",
        "**Le ambiguità chiuse così** (nel programma, prima della prima esecuzione; la lettura più prudente dove le regole non dicono):", "",
        *AMBIGUITA, "",
        "## I dati", "", *righe_dei_dati(c), "",
        "## In breve", "",
        ("| Serie | Sharpe oltre i contanti, con i costi | SPY | Sharpe corretto | Costi doppi | Trimestri | Da sola | Miscela: corr / t / "
         "campionamenti | Miscela |"), "|---|---|---|---|---|---|---|---|---|",
        *(p068.riga_sintesi(n, p) for n, p in parti.items()), "",
        "## L'esame da sola e quello della miscela (il 2016-2024, decide)", "", *blocchi,
        "## Il controllo dello studio, da leggere (QQQ dal 2 gennaio 2018 al 28 settembre 2023)", "",
        ("Le stesse operazioni di QQQ della prova, un conto da 25'000 dollari senza i contanti al tasso. Se i costi dello studio rifanno i "
         "suoi numeri, il resto è una questione di costi; se non li rifanno, lo diciamo."), "",
        *tabella_studio(c["studio"]), "",
        "## Da leggere accanto (non cambiano l'esito)", "",
        "### La misura dello studio sui nostri dati: sopra contro sotto il VWAP", "", *righe_misura(c["titoli"]),
        *letture,
        f"La correlazione fra QQQ e lo SPY della prova (rendimenti con i costi): {correlazione(q, s):.2f}.", "",
        "## Esito", "",
        *(f"* **{n}** ({titolo_parte(p)}): da sola {esito(p['e']['passa'])}; miscela "
          f"{'entra (prima il revisore)' if p['mi']['entra'] else 'non entra'}." for n, p in parti.items()), "",
        (f"Passano un esame: {', '.join(passa)}. Prima il revisore separato senza il risultato atteso (con la lettura dell'asta per le "
         "posizioni aperte negli ultimi 5 minuti: per QQQ gli ordini per l'asta non si mandano più dopo le 15:55), poi il periodo chiuso una volta "
         "(per lo SPY la conferma verrebbe solo dai giorni in avanti: la famiglia della prova 68 ha già aperto il periodo del video, prova "
         "68c)." if passa else "Nessuna delle due serie passa un esame."), "",
        "Nel conto: 4 prove (QQQ e lo SPY, ciascuno da solo e per la miscela)."]


def righe_corte(c: dict) -> list[str]:
    out = []
    for n, p in c["parti"].items():
        nd = len(p["giorni"])
        giri = int((p["ops"]["motivo"] == MOTIVI[0]).sum()) if len(p["ops"]) else 0
        out.append(f"{n}: Sharpe {sr(p['e']['go']['costi']):.2f} (SPY {sr(p['e']['spy_o']):.2f}), corretto "
                   f"{p['e']['ast']['sharpe_corretto']:.2f}, doppi {sr(p['e']['go']['costi doppi']):.2f}, senza costi "
                   f"{sr(p['e']['go']['senza costi']):.2f}, trimestri {p['e']['quota']:.0%} → {esito(p['e']['passa'])}; miscela corr "
                   f"{p['mi']['corr']:.2f}, t {p['mi']['t_parte']:.2f}, {p['mi']['vinte']:.0%} → {esito(p['mi']['entra'])}; "
                   f"{giri / max(nd, 1):.1f} giri al giorno, prima dei costi {p['ops']['lordo'].mean() / PB:+.2f} pb a operazione; "
                   f"aperte negli ultimi 5 minuti {p['asta_tardi']['tardi']}: all'asta {p['asta_tardi']['pb_asta']:+.2f} pb, all'ultimo "
                   f"minuto {p['asta_tardi']['pb_ultimo']:+.2f} pb"
                   + "".join(f"; a zero con {k} il {d}" for k, d in p068b.azzerati(p["out"]).items()))
    st = c["studio"]
    if st is not None:
        x = st["conti"]["studio"]
        out.append(f"studio QQQ {st['giorni'][0]} → {st['giorni'][-1]}, costi dello studio: {_pc(x['guadagno'])} ({_pc(x['anno'])} l'anno, "
                   f"volatilità {_pc(x['volatilita'], False)}, Sharpe {_n(x['sharpe'])}, perdita {_pc(x['perdita'])}); con i costi della "
                   f"prova {_pc(st['conti']['prova']['guadagno'])}; tenere QQQ {_pc(st['tenere']['guadagno'])} (lo studio: +671.0%, "
                   "+43.0%, 18.0%, 2.10, -9.4%)")
    for s in SIMBOLI:
        ms = c["titoli"][s]["misura_studio"]
        if len(ms) and "tutto" in ms.index:
            r = ms.loc["tutto"]
            out.append(f"misura {s} {STUDIO_DAL} → {STUDIO_AL}: sopra {r['sopra'] / max(int(r['candele']), 1):.1%}, dopo sopra "
                       f"{r['dollari_sopra']:+,.1f} $, dopo sotto {r['dollari_sotto']:+,.1f} $"
                       + (" (lo studio su QQQ: 56%, +320 $, -280 $)" if s == "QQQ" else ""))
    out.append("correlazione con la prova 68: " + "; ".join(
        f"{n} " + ", ".join(f"{k.removeprefix('P068_')} {v:.2f}" for k, v in x.items()) for n, x in c["corr_68"].items()))
    return out


def _main(finta: bool = False) -> None:
    if not finta:
        p068._INIZIO[:] = [datetime.now(UTC)]
    c = calcola(finta)
    tassi = c["tassi"]
    prima = {k: v for k, v in carica_serie().items() if not k.startswith(PREFISSO)}
    nuove = p068.serie_nuove(c["parti"], prima["P025_miscela"])
    for k, v in nuove.items():
        controlla_date(v.index, DECIDE_DAL, FINO, f"la serie {k}")
    c["corr_68"] = correlazioni_68(c["parti"], prima)
    if finta:                                                  # nella prova locale niente si scrive: le 4 serie in memoria
        tutte = {**prima, **nuove}
    else:
        for k, v in nuove.items():
            salva_serie(k, v)
        salvate = carica_serie()
        tutte = {k: salvate[k] for k in [*prima, *nuove]}
    p068.esami(c, tutte, tassi)
    p068b.chiusi_nell_esame(c["parti"])
    corto = righe_corte(c)
    if finta:
        print(f"PROVA LOCALE con dati finti, senza rete (FRED e Alpaca non interrogati; {c['fonte_tassi']}): non è il risultato, nessun "
              "file scritto.")
        print("\n".join(corto))
        return
    RISULTATI.write_text("\n".join(testo_risultati(c, tutte)) + "\n")
    print("\n".join(corto + [f"risultati in {RISULTATI.name}"]))


def main(finta: bool = False) -> None:
    """Come `_main`; le fermate delle funzioni delle prove 68 e 68b si dicono della prova 71."""
    try:
        _main(finta)
    except SystemExit as e:
        if isinstance(e.code, str):
            for vecchio in ("prova 68b fermata", "prova 68 fermata"):
                if e.code.startswith(vecchio):
                    raise SystemExit("prova 71 fermata" + e.code[len(vecchio):]) from None
        raise


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)
