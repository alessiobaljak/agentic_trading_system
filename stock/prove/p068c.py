"""Prova 68c — la strategia del video (la media esponenziale a 9 contro il VWAP sulle candele da 3 minuti) sullo SPY nel periodo vero del
video, con un contratto: 500 quote fisse a operazione su un conto da 10'000 dollari, quattro versioni dei costi
(`P068c_video_su_spy_2026.md`, regole scritte e committate prima del calcolo). Si legge e non decide niente: non c'è un esame.

    python -m stock.prove.p068c            # calendario, barre al minuto e al giorno, azioni societarie di Alpaca: gira su GitHub (prova=p068c)
    python -m stock.prove.p068c --finta    # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)

La regola è quella delle prove 68 e 68b, con le loro funzioni importate (`p068.py`, `p068b.py`): le candele, la EMA, il VWAP su ohlc4, le
operazioni delle varianti A e B, i tagli dei periodi, lo Sharpe alla TradingView, le statistiche, la leva, il tenere, le sedute chiuse, lo
scarico dei minuti. Qui in più: **l'apertura del periodo chiuso solo per lo SPY dal 1° ottobre 2025 all'11 settembre 2026** (il periodo
del video dal 10 novembre 2025 con il riscaldamento della EMA; ogni altro giorno del periodo chiuso resta vietato e il programma si ferma
se lo tocca), il **conto a 500 quote fisse** con le quattro versioni dei costi, le letture senza costi in punti dell'indice e la tabella
per anno del 2016-2024 con un contratto. Tutti i prezzi restano fuori dal repository: il 2016-2024 dagli archivi della prova 68, il resto
in archivi nuovi (`<cartella dati>/SPY/p068c_*`, `azioni_p068c_*`).
"""
from __future__ import annotations

import math
import sys
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta

import numpy as np
import pandas as pd

from stock.dati import alpaca, archivio
from stock.prove import p068, p068b
from stock.prove.p001 import IB_FISSO, MEZZO_SCARTO, PB, QUI
from stock.prove.p027 import scarica
from stock.prove.p032 import t_di
from stock.prove.p059 import sui_giorni
from stock.simulatore.costi import Costi

NY = p068.NY
SIMBOLO = "SPY"
VARIANTI = p068.VARIANTI
QUOTE = 500                                   # 500 quote SPY: l'equivalente di 1 contratto ES (50 dollari per punto dell'indice)
PUNTI = 10                                    # lo SPY vale circa un decimo dell'indice: un dollaro dello SPY è circa 10 punti
CAPITALE_VIDEO = p068b.CAPITALE_VIDEO         # 10'000 dollari
DATI_DAL, FINO = p068.DATI_DAL, p068.FINO      # il 2016-2024, da leggere per anno
DECIDE_DAL = p068b.DECIDE_DAL                  # come la prova 68: decisioni dal 1° febbraio 2016
CHIUSO_DAL, CHIUSO_AL = p068b.CHIUSO_DAL, p068b.CHIUSO_AL            # il periodo chiuso (`METODO.md`, sezione 4)
APERTO_DAL, APERTO_AL = date(2025, 10, 1), date(2026, 9, 11)        # la sola parte del periodo chiuso che si apre, solo per lo SPY
VIDEO_DAL, VIDEO_AL = date(2025, 11, 10), date(2026, 9, 11)         # il periodo del video (dal 1° ottobre solo il riscaldamento)
PARTE_DAL, PARTE_AL = date(2026, 2, 10), date(2026, 5, 29)          # le due date leggibili sull'asse del video
NUOVI_DAL = p068b.NUOVI_DAL                    # 1° ottobre 2026
DIVIDENDI_ATTESI = 3                           # gli stacchi dello SPY dal 1° ottobre 2025 all'11 settembre 2026 (dicembre, marzo, giugno)
VIDEO = {**p068b.VIDEO, "media": 115.0, "rapporto": 1.73, "fili": (5, 4), "per_seduta": 0.83, "quota_sedute": 0.37,
         "per_seduta_attiva": 2.2, "punti_vinc": 7.6, "punti_perd": 4.4}
OBIETTIVO_NETTO = p068b.VIDEO["netto"]         # i +20'010 dollari del video
VICINO = 1.0                                   # vedi AMBIGUITA: «niente vicino al +200%» vuol dire sotto il +100%
T_MINIMO = 2.0                                 # «un t di almeno 2 a operazione» (le regole)
TIPI_GIORNO = {"video": "p068c_1Day_video", "nuovi": "p068c_1Day_nuovi_{fine}"}
TIPI_AZIONI = {"video": "azioni_p068c_video", "nuovi": "azioni_p068c_nuovi_{fine}"}     # «azioni…»: l'archivio le legge come tali
TIPI_MINUTI = {"video": "p068c_1Min_video_{anno}", "nuovi": "p068c_1Min_nuovi_{fine}"}
_ALTRI = {*p068b.TIPI_VIETATI, *p068b.TIPI_GIORNO.values(), *p068b.TIPI_AZIONI.values(), *p068b.TIPI_MINUTI.values(),
          p068.TIPO_GIORNO, p068.TIPO_AZIONI, p068.TIPO_ARCHIVIO, p068.TIPO_MINUTI}   # gli archivi di altre prove (la 68b ha lo SPY
assert not {*TIPI_GIORNO.values(), *TIPI_AZIONI.values(), *TIPI_MINUTI.values()} & _ALTRI   # anche nei giorni vietati qui)
COLONNE_MINUTI = p068b.COLONNE_MINUTI
FINE_FINTA, ADESSO_FINTO = p068b.FINE_FINTA, p068b.ADESSO_FINTO
RISULTATI = QUI / "P068c_risultati.md"
PREVISIONE = {"operazioni": (450, 650), "vincenti": (0.25, 0.35), "pb": (-0.5, 0.5)}


@dataclass(frozen=True)
class Versione:
    """Una versione dei costi: dollari fissi per ordine (commissioni e slittamento) o i costi in proporzione della prova 68 (`spy`)."""
    commissione: float = 0.0                   # dollari per ordine (per lato)
    slittamento: float = 0.0                   # dollari per ordine (per lato)
    spy: Costi | None = None


SLITTAMENTO_SPY = p068.SLITTAMENTO
VERSIONI = {
    "senza costi": Versione(),
    "costi del video": Versione(commissione=1.5),                       # 3 dollari a operazione (522 / 174), nessuno slittamento
    "costi di un future ES": Versione(commissione=2.25, slittamento=6.25),   # 17 dollari a operazione: 2,25 + mezzo tick (6,25) per lato
    "costi dello SPY": Versione(spy=Costi(mezzo_scarto=MEZZO_SCARTO[SIMBOLO], slittamento=SLITTAMENTO_SPY, **IB_FISSO)),
}
ES_A_OPERAZIONE = 2 * (VERSIONI["costi di un future ES"].commissione + VERSIONI["costi di un future ES"].slittamento)   # 17 dollari

AMBIGUITA = [
    ("* **La regola è quella delle prove 68 e 68b** (`p068.AMBIGUITA`, ristampate più sotto): le candele da 3 minuti della seduta, la EMA "
     "a 9 continua, il VWAP della seduta su ohlc4, l'esecuzione all'apertura del minuto dopo, l'uscita sulla media, l'asta di chiusura, "
     "la variante B, le barre al minuto. **Non valgono** le scelte sul conto in proporzione (il 98% del conto), sui gruppi, sullo scarto "
     "di IWM, DIA e MS, sui contanti al tasso, sull'esame e sull'asticella: qui non c'è un esame, nessuna serie si salva, il DTB3 di FRED "
     "non si chiede (TradingView non paga i contanti)."),
    ("* **Il conto a 500 quote fisse**: ogni operazione compra o vende allo scoperto **500 quote** ai prezzi d'esecuzione della prova 68; "
     "il netto è verso × 500 × (uscita − ingresso) meno i costi dei due ordini; il conto parte da **10'000 dollari** alla chiusura della "
     "seduta prima e somma i netti in dollari (niente interesse sui contanti, niente costo del prestito per lo scoperto, niente margine). "
     "Il conto si guarda **alla chiusura di ogni operazione**: se è a zero o sotto **si ferma lì**, nessun'altra operazione, e si scrive "
     "il giorno. Il valore resta quello vero, anche sotto zero (con un contratto fisso si può perdere più del conto): la perdita massima "
     "può passare il −100%; i rendimenti di ogni giorno (per lo Sharpe annuo) quel giorno sono −100% e poi 0, come la 68b. Dentro "
     "un'operazione la curva può scendere sotto zero senza fermare il conto: la regola somma il netto di ogni operazione."),
    ("* **I costi per ordine** (metà all'ingresso, metà all'uscita; i costi dell'ingresso contano già nella curva della perdita massima): "
     "il video 1,5 dollari di commissioni per ordine (3 a operazione); il future ES 2,25 dollari di commissioni e tasse e 6,25 dollari di "
     "slittamento (mezzo tick, 0,125 punti × 50) per ordine (17 a operazione); lo SPY `p068.costo` su 500 quote, cioè la metà dello "
     "scarto delle prove 1 e 2 (0,185 punti base) e lo slittamento di 0,5 punti base sul valore dell'ordine, più Interactive Brokers "
     "«fisso» (0,005 dollari per quota: 2,5 dollari per ordine). Il prezzo è sempre quello dello SPY, anche con i costi del future: lo SPY "
     "segue l'ES da vicino nella seduta regolare, non alla perfezione (dividendi, base): è la lettura delle regole («lo SPY, che segue il "
     "future»)."),
    ("* **I periodi e i tagli** (`taglia_*` della 68b e `controlla_date` di qui): si apre solo lo SPY **dal 1° ottobre 2025 all'11 "
     "settembre 2026**; ogni altro giorno dal 1° gennaio 2025 al 30 settembre 2026 è vietato. Prima il 2016-2024 (solo dati dal 1° gennaio "
     "2016 al 31 dicembre 2024), poi il periodo del video (il calendario, le barre al giorno e al minuto e le azioni societarie si chiedono "
     "solo dal 1° ottobre 2025 all'11 settembre 2026: le azioni societarie **senza i 120 giorni oltre la fine** che Alpaca aggiunge di "
     "serie, come la 68b), poi i giorni nuovi (dal 1° ottobre 2026). Ogni pezzo si taglia appena arriva; poi si controllano i giorni delle "
     "candele, delle operazioni, dei conti e del tenere: **un giorno vietato ferma il programma senza scrivere niente**. Alpaca filtra le "
     "azioni societarie sulla data di pagamento: un dividendo staccato prima del 1° ottobre 2025 e pagato dopo arriva lo stesso; è un "
     "importo, non un prezzo, e il taglio lo toglie appena arriva (non si usa). Come nelle prove 68 e 68b, le azioni societarie del "
     "2016-2024 (se l'archivio della 68 manca) si chiedono fino a 120 giorni oltre la fine e si tengono solo gli stacchi fino al 31 "
     "dicembre 2024. Il calendario del periodo aperto deve andare dal 1° ottobre 2025 all'11 settembre 2026, quello dei giorni nuovi "
     "cominciare il 1° ottobre 2026."),
    ("* **La EMA**: nel periodo del video parte dalla **prima candela del 1° ottobre 2025** (prima è vietato) e le decisioni dal 10 "
     "novembre 2025: 28 sedute di riscaldamento, il peso della prima chiusura scende sotto l'1% dopo 21 candele. Nel 2016-2024 come la "
     "prova 68 (dalla prima candela del 2016, decisioni dal 1° febbraio 2016). Nei giorni nuovi dalla prima candela del 1° ottobre 2026, "
     "come la 68b (dal 12 al 30 settembre 2026 è vietato)."),
    ("* **La parte dal 10 febbraio al 29 maggio 2026**: un conto nuovo da 10'000 dollari alla chiusura della seduta prima (il 9 febbraio), "
     "con le stesse operazioni del periodo del video in quei giorni (la EMA continua). I numeri del video sono di tutto il suo periodo: "
     "qui non si mettono accanto."),
    ("* **La tabella alla maniera del video** (`p068b.statistiche`, senza i contanti al tasso): un'operazione è **vincente se il netto "
     "della sua versione dei costi è sopra zero** (a zero non è né vincente né perdente, e rompe tutti e due i fili); guadagni / perdite è "
     "la somma dei netti positivi diviso quella dei negativi; il guadagno medio a operazione è il netto medio di tutte le operazioni; "
     "vincita media diviso perdita media in dollari; **il filo più lungo** è il numero più alto di operazioni di fila con il netto sopra "
     "zero (o sotto); i costi pagati sono le commissioni più lo scarto e lo slittamento. Lo Sharpe in due letture, come la 68b: alla "
     "TradingView (mesi, tasso 2%, non annuo) e annuo sui rendimenti di ogni giorno; la perdita massima anche dentro le operazioni (alla "
     "chiusura di ogni candela con la posizione aperta) e solo sulle operazioni chiuse."),
    ("* **Le letture senza costi**: il guadagno di un'operazione è verso × (uscita / ingresso − 1), come la prova 68; **i punti "
     "dell'indice** sono verso × (uscita − ingresso) × 10 (lo SPY vale circa un decimo dell'indice: il rapporto non è esatto); una "
     "vincita è un'operazione sopra zero; le operazioni per seduta e la quota delle sedute con almeno un'operazione sono sulle sedute del "
     "calendario del periodo; la fascia oraria è quella della prova 68 (l'esecuzione dell'ingresso); il mese è quello di calendario."),
    ("* **Il t a operazione**: due t della stessa media (il guadagno medio a operazione): quello semplice (le operazioni come "
     "indipendenti) e quello con **l'errore raggruppato per giorno** (le operazioni dello stesso giorno non sono indipendenti: la somma "
     "per giorno degli scarti dalla media, con la correzione G/(G−1)). Il «t sulla media di ogni giorno» delle prove 68 e 68b misura "
     "un'altra cosa (la media delle medie dei giorni: un giorno con un'operazione pesa come uno con dieci) e qui non si usa. La frase "
     "scritta prima («guadagna prima dei costi con un t di almeno 2 a operazione») si legge sul **periodo del video intero**, per ciascuna "
     "variante, con **la media sopra zero e il più piccolo dei due t almeno 2** (la lettura più prudente)."),
    ("* **Tenere lo SPY**: le chiusure della barra al giorno con i dividendi (`p068.spy_rettificato`) su 10'000 dollari dalla chiusura "
     "della seduta prima (il periodo del video dal 7 novembre 2025, la parte dal 9 febbraio 2026); nei giorni nuovi dall'apertura del 1° "
     "ottobre, come la 68b (il 30 settembre è vietato). Nel periodo aperto si aspettano **3 stacchi** dello SPY (dicembre 2025, marzo e "
     "giugno 2026, pagati entro luglio). Se Alpaca ne dà meno **il programma non si ferma** (il tenere è una lettura accanto, non "
     "decide) e lo scrive accanto al tenere: ogni stacco mancante toglie circa lo 0,3% al tenere."),
    ("* **La leva che servirebbe** (solo un conto, solo sul periodo del video intero: il +200,1% è il suo): `p068b.leva_necessaria` sui "
     "guadagni senza costi di ogni operazione (verso × (uscita / ingresso − 1)): la leva è il valore della posizione diviso il conto, "
     "rimessa a ogni operazione. Accanto: la leva di un contratto all'inizio (500 quote al primo prezzo d'ingresso diviso 10'000) e "
     "quanti contratti fissi servirebbero per i +20'010 dollari del video senza costi (20'010 diviso il netto senza costi di un "
     "contratto)."),
    ("* **Il 2016-2024 per anno**: le operazioni dal 1° febbraio 2016 (come la prova 68), le sedute del calendario dell'anno da quella "
     "data; i dollari per un contratto sono la somma di verso × 500 × (uscita − ingresso), senza conto (nessuna fermata a zero); con i "
     "costi del future meno 17 dollari per operazione. Nella stessa forma, sotto, il periodo del video, la parte e i giorni nuovi."),
    ("* **I dati completi**, come la 68b: ci si ferma senza scrivere niente se la barra al giorno o le candele dello SPY mancano in **più "
     "di 2 giorni** del calendario di un periodo (nel periodo del video su tutto il tratto aperto, dal 1° ottobre 2025); un archivio di "
     "minuti appena scaricato vuoto o con più di 2 giorni senza barre non si salva (`p068b.scarica_minuti`)."),
    ("* **Gli archivi** hanno nomi propri (`p068c_1Day_video`, `azioni_p068c_video`, `p068c_1Min_video_<anno>` e per i giorni nuovi gli "
     "stessi con la data della fine), diversi da quelli di ogni altra prova (l'archivio della 68b per lo SPY copre giorni vietati qui); "
     "il 2016-2024 viene dagli archivi della prova 68 (`p068.giorno_vero`, `p068.minuti_veri`). Per questo lo scarico delle barre al "
     "giorno, delle azioni societarie e dei minuti per periodo è riscritto qui con questi nomi; `p068b.scarica_minuti` si usa com'è."),
    ("* **L'ultima seduta chiusa dei giorni nuovi**: come la 68b (`p068b.sedute_chiuse`: la chiusura almeno un'ora prima del calcolo)."),
    ("* **La previsione scritta prima**, confrontata così: «450-650 operazioni» sono le operazioni della regola nel periodo del video; "
     "«25-35% di vincenti» e «fra −0,5 e +0,5 punti base» senza costi; «con i costi di un future perde» vuol dire il netto del conto con i "
     "costi del future sotto zero; «niente vicino al +200%» vuol dire il guadagno senza costi sotto il +100% (metà strada)."),
]


# --- i periodi e i tagli (senza rete) ----------------------------------------------------------------------------------------------------
def vietato(d: date) -> bool:
    """Un giorno del periodo chiuso fuori dalla parte aperta per lo SPY (1° ottobre 2025 - 11 settembre 2026): non si guarda."""
    return CHIUSO_DAL <= d <= CHIUSO_AL and not APERTO_DAL <= d <= APERTO_AL


def controlla_date(giorni: Iterable, dal: date, al: date, cosa: str) -> None:
    """Ogni giorno dal `dal` all'`al` e nessuno nel periodo chiuso che non si guarda; se no ci si ferma senza scrivere niente."""
    fuori = sorted({g for g in map(p068b._come_data, giorni) if not dal <= g <= al or vietato(g)})
    if fuori:
        raise SystemExit(f"prova 68c fermata: {cosa}: {len(fuori)} giorni fuori dal {dal} - {al} o nel periodo chiuso che non si "
                         f"guarda (il primo {fuori[0]}). Un taglio non ha funzionato: niente si scrive.")


def controlla_completi(cal: Iterable, barre: Mapping[str, pd.DataFrame | None], giorni_candele: Iterable, cosa: str) -> None:
    """La barra al giorno e le candele dello SPY in ogni giorno del calendario `cal`, salvo al più `p068b.TOLLERANZA_GIORNI` giorni
    ciascuna; se no ci si ferma senza scrivere niente (vedi AMBIGUITA)."""
    cal = {p068b._come_data(g) for g in cal}
    mancano = {"la barra al giorno dello SPY": cal - set(p068b.giorni_ny(barre.get(SIMBOLO))),
               "le candele dello SPY": cal - {p068b._come_data(g) for g in giorni_candele}}
    troppi = {k: sorted(v) for k, v in mancano.items() if len(v) > p068b.TOLLERANZA_GIORNI}
    if troppi:
        raise SystemExit(f"prova 68c fermata: dati incompleti {cosa}: " + "; ".join(
            f"senza {k} {len(v)} dei {len(cal)} giorni del calendario (il primo {v[0]})" for k, v in troppi.items())
            + f" (se ne tollerano {p068b.TOLLERANZA_GIORNI}). La fonte non ha dato tutto: niente si scrive.")


def controlla_barre_e_azioni(barre: Mapping[str, pd.DataFrame | None], az: Mapping[str, pd.DataFrame | None], dal: date, al: date,
                             cosa: str) -> None:
    """I giorni delle barre al giorno e delle azioni societarie dello SPY dopo il taglio (`controlla_date`)."""
    controlla_date(p068b.giorni_ny(barre.get(SIMBOLO)), dal, al, f"le barre al giorno dello SPY {cosa}")
    x = az.get(SIMBOLO)
    controlla_date([] if x is None or x.empty else x["data"], dal, al, f"le azioni societarie dello SPY {cosa}")


def _giorni_candele(cd: p068.Candele) -> list[date]:
    return list(np.unique(cd.giorno).astype(object)) if len(cd) else []


# --- le operazioni con un contratto, i costi e il conto (senza rete) ---------------------------------------------------------------------
def arricchisci(ops: pd.DataFrame) -> pd.DataFrame:
    """Le operazioni di `p068.operazioni` con il guadagno senza costi (`lordo`), i punti dell'indice e i dollari di un contratto."""
    o = ops.copy()
    a, b, v = (o[x].astype(float) for x in ("p_in", "p_out", "verso"))
    o["lordo"] = v * (b / a - 1)
    o["punti"] = v * (b - a) * PUNTI
    o["dollari"] = v * (b - a) * QUOTE
    return o


def costo_ordine(ver: Versione, quote: float, prezzo: float, soldi: dict) -> float:
    """I costi di un ordine di `quote` al `prezzo` nella versione `ver`, sommati in `soldi` (come `p068.costo`)."""
    if ver.spy is not None:
        return p068.costo(quote, prezzo, ver.spy, soldi)
    soldi["commissioni"] += ver.commissione
    soldi["scarto e slittamento"] += ver.slittamento
    soldi["scambiato"] += quote * prezzo
    return ver.commissione + ver.slittamento


def conto_quote(ops: pd.DataFrame, giorni: Sequence[date], prima: date, ver: Versione, capitale: float = CAPITALE_VIDEO,
                quote: int = QUOTE, cd: p068.Candele | None = None) -> dict:
    """Il conto da `capitale` dollari alla chiusura di `prima`: ogni operazione con `quote` quote fisse, il netto in dollari sommato; se
    alla chiusura di un'operazione il conto è a zero o sotto, si ferma (`chiuso`, il giorno) e non fa più niente. Con le candele `cd`, il
    conto alla chiusura di ogni candela con la posizione aperta (`curva`, per la perdita massima). Le chiavi di `p068b.conto_operazioni`."""
    per: dict[date, list] = {}
    for r in ops.itertuples(index=False):
        per.setdefault(r.giorno, []).append(r)
    tc = cd.apertura + (cd.k + 1) * p068.MINUTI * 60 * 10**9 if cd is not None and len(cd) else None    # la fine di ogni candela
    v, valori, curva, righe = capitale, {prima: capitale}, [capitale], []
    soldi = {"commissioni": 0.0, "scarto e slittamento": 0.0, "scambiato": 0.0}
    chiuso = None
    for d in giorni:
        for r in (per.get(d, ()) if chiuso is None else ()):
            s_in, s_out = dict.fromkeys(soldi, 0.0), dict.fromkeys(soldi, 0.0)
            ci, co = costo_ordine(ver, quote, r.p_in, s_in), costo_ordine(ver, quote, r.p_out, s_out)
            lordo = r.verso * quote * (r.p_out - r.p_in)
            if tc is not None:
                i0, i1 = np.searchsorted(tc, r.t_in, "right"), np.searchsorted(tc, r.t_out, "right")
                curva.extend((v - ci + r.verso * quote * (cd.c[i0:i1] - r.p_in)).tolist())
            netto = lordo - ci - co
            righe.append((d, int(r.verso), float(r.p_in), float(r.p_out), v, quote, lordo, s_in["commissioni"] + s_out["commissioni"],
                          s_in["scarto e slittamento"] + s_out["scarto e slittamento"], netto, netto / v, v + netto))
            for k in soldi:
                soldi[k] += s_in[k] + s_out[k]
            v += netto
            curva.append(v)
            if v <= 0:                                  # il conto si ferma (vedi AMBIGUITA)
                chiuso = d
                break
        valori[d] = v
    val = pd.Series(valori, dtype=float)
    return {"operazioni": pd.DataFrame(righe, columns=p068b.COLONNE_CONTO), "valori": val,
            "rendimenti": p068b.chiudi((val / val.shift(1) - 1).iloc[1:], chiuso), "soldi": soldi,
            "curva": np.asarray(curva, dtype=float), "chiuso": chiuso}


def fili(netti: Iterable[float]) -> tuple[int, int]:
    """Il filo più lungo di operazioni vincenti (netto sopra zero) e di perdenti (sotto zero); un'operazione a zero li rompe tutti e due."""
    w = lo = mw = ml = 0
    for x in netti:
        w, lo = (w + 1, 0) if x > 0 else (0, lo + 1) if x < 0 else (0, 0)
        mw, ml = max(mw, w), max(ml, lo)
    return mw, ml


def statistiche(k: dict, capitale: float = CAPITALE_VIDEO) -> dict:
    """I numeri del video (`p068b.statistiche`) più il guadagno medio a operazione, i fili, i costi pagati e il giorno della fermata."""
    st = p068b.statistiche(k, capitale)
    netti = k["operazioni"]["netto"].to_numpy(float)
    w, lo = fili(netti)
    vm, pm = st["vincita_media"], st["perdita_media"]
    st.update({"media": float(netti.mean()) if len(netti) else float("nan"), "fili": (w, lo), "costi": st["commissioni"] + st["scarto"],
               "rapporto": vm / pm if np.isfinite(vm) and np.isfinite(pm) and pm > 0 else float("nan"), "chiuso": k["chiuso"]})
    return st


# --- le letture senza costi (senza rete) -------------------------------------------------------------------------------------------------
def t_raggruppato(x: Iterable[float], gruppi: Iterable) -> float:
    """Il t della media con l'errore raggruppato per gruppo (il giorno): √(G/(G−1) · Σ_g (Σ_{i∈g} (x_i − media))²) / n."""
    x = np.asarray(list(x), dtype=float)
    g = list(gruppi)
    n = len(x)
    if n < 3:
        return float("nan")
    somme = pd.Series(x - x.mean()).groupby(pd.Index(g)).sum().to_numpy(float)
    gg = len(somme)
    if gg < 2:
        return float("nan")
    var = gg / (gg - 1) * float((somme ** 2).sum()) / n ** 2
    return float(x.mean() / math.sqrt(var)) if var > 0 else float("nan")


def riassunto(o: pd.DataFrame) -> dict:
    """Senza costi: operazioni, punti base medi e i due t, vincenti, mediana, vincita e perdita media in punti dell'indice, dollari di un
    contratto."""
    nan = float("nan")
    if not len(o):
        return {"n": 0, "pb": nan, "t": nan, "t_giorni": nan, "vincenti": nan, "mediana": nan, "punti_vinc": nan, "punti_perd": nan,
                "dollari": 0.0}
    x, pt = o["lordo"].to_numpy(float), o["punti"].to_numpy(float)
    return {"n": len(o), "pb": float(x.mean()) / PB, "t": t_di(x), "t_giorni": t_raggruppato(x, o["giorno"]),
            "vincenti": float((x > 0).mean()), "mediana": float(np.median(x)) / PB,
            "punti_vinc": float(pt[pt > 0].mean()) if (pt > 0).any() else nan,
            "punti_perd": float(-pt[pt < 0].mean()) if (pt < 0).any() else nan, "dollari": float(o["dollari"].sum())}


def letture(o: pd.DataFrame, giorni: Sequence[date]) -> dict:
    """Le letture senza costi di un periodo: per seduta, la quota delle sedute con un'operazione, il riassunto, comprate e vendute, per
    ora del giorno e per mese, le uscite."""
    nd = len(giorni)
    attive = len(set(o["giorno"])) if len(o) else 0
    mesi = o.assign(mese=[f"{g:%Y-%m}" for g in o["giorno"]]) if len(o) else o.assign(mese=[])
    return {"sedute": nd, "per_seduta": len(o) / nd if nd else float("nan"), "quota_sedute": attive / nd if nd else float("nan"),
            "per_seduta_attiva": len(o) / attive if attive else float("nan"), "tutte": riassunto(o),
            "comprate": riassunto(o[o["verso"] > 0]), "vendute": riassunto(o[o["verso"] < 0]),
            "fasce": {f: riassunto(o[o["fascia"] == f]) for f in p068.FASCE},
            "mesi": {m: riassunto(x) for m, x in mesi.groupby("mese")} if len(o) else {},
            "motivi": Counter(o["motivo"]) if len(o) else Counter()}


def riga_anno(o: pd.DataFrame, sedute: int) -> dict:
    """Una riga della tabella per anno: per seduta, la quota delle sedute con un'operazione, il riassunto, i dollari di un contratto senza
    costi e con i costi del future."""
    r = riassunto(o)
    attive = len(set(o["giorno"])) if len(o) else 0
    return {"sedute": sedute, "per_seduta": len(o) / sedute if sedute else float("nan"),
            "quota_sedute": attive / sedute if sedute else float("nan"), **r, "dollari_es": r["dollari"] - ES_A_OPERAZIONE * r["n"]}


def tabella_anni(o: pd.DataFrame, giorni: Sequence[date]) -> dict:
    """Le righe per anno (e «insieme») delle operazioni `o` sulle sedute `giorni`."""
    anni = sorted({g.year for g in giorni})
    anno_op = np.array([g.year for g in o["giorno"]]) if len(o) else np.array([], dtype=int)
    out = {a: riga_anno(o[anno_op == a] if len(o) else o, sum(1 for g in giorni if g.year == a)) for a in anni}
    out["insieme"] = riga_anno(o, len(giorni))
    return out


def leva(o: pd.DataFrame) -> dict:
    """La leva che servirebbe per il +200,1% (`p068b.leva_necessaria` sui guadagni senza costi), la leva di un contratto all'inizio e i
    contratti fissi per i +20'010 dollari senza costi (vedi AMBIGUITA)."""
    lv = p068b.leva_necessaria(o["lordo"].to_numpy(float) if len(o) else [])
    netto = float(o["dollari"].sum()) if len(o) else float("nan")
    lv.update({"iniziale": QUOTE * float(o["p_in"].iloc[0]) / CAPITALE_VIDEO if len(o) else float("nan"), "netto_contratto": netto,
               "contratti": OBIETTIVO_NETTO / netto if len(o) and netto > 0 else float("nan")})
    return lv


def leggi(ops: pd.DataFrame, giorni: list[date], prima: date, cd: p068.Candele | None) -> dict:
    """Un periodo da leggere: il conto da 10'000 dollari a 500 quote con le quattro versioni dei costi e le letture senza costi."""
    dentro = set(giorni)
    o = ops[[g in dentro for g in ops["giorno"]]] if len(ops) else ops
    conti = {n: conto_quote(o, giorni, prima, ver, cd=cd) for n, ver in VERSIONI.items()}
    return {"ops": o, "giorni": giorni, "prima": prima, "conti": conti, "st": {n: statistiche(k) for n, k in conti.items()},
            "letture": letture(o, giorni)}


def condizione(lett: dict) -> bool:
    """La frase scritta prima: la media senza costi sopra zero e il più piccolo dei due t almeno 2 (vedi AMBIGUITA)."""
    r = lett["letture"]["tutte"]
    return bool(r["n"] and r["pb"] > 0 and np.isfinite(r["t"]) and np.isfinite(r["t_giorni"]) and min(r["t"], r["t_giorni"]) >= T_MINIMO)


# --- le fonti dei dati -------------------------------------------------------------------------------------------------------------------
def _tipo(tipi: Mapping[str, str], periodo: str, al: date, **k) -> str:
    return tipi[periodo].format(fine=f"{al:%Y%m%d}", **k)


def fermata(cosa: str, e: Exception) -> SystemExit:
    return SystemExit(f"prova 68c fermata: {cosa} non è disponibile ({type(e).__name__}: {str(e)[:150]}). Il calcolo non si fa senza: "
                      "rilanciare il lavoro quando la fonte risponde (i dati già scaricati restano).")


def giorno_vero(periodo: str, simboli: list[str], dal: date, al: date) -> dict[str, pd.DataFrame | None]:
    """Le barre al giorno come scambiate e le azioni societarie: nel 2016-2024 quelle della prova 68 (`p068.giorno_vero`), nel periodo del
    video e nei giorni nuovi in archivi propri, chieste solo dal `dal` all'`al` (le azioni societarie del video senza i 120 giorni dopo
    la fine, come `p068b.giorno_vero`)."""
    if periodo == "ricerca":
        return p068.giorno_vero(simboli)
    tg, ta = _tipo(TIPI_GIORNO, periodo, al), _tipo(TIPI_AZIONI, periodo, al)
    if any(archivio.carica(s, tg) is None or archivio.carica(s, ta) is None for s in simboli):
        p068.controlla_tempo()
        fine = p068.mezzanotte_ny(al + timedelta(days=1))
        oltre = alpaca.OLTRE_LA_FINE
        if periodo == "video":                          # vedi AMBIGUITA: le azioni societarie chieste solo fino all'`al` (11 settembre)
            alpaca.OLTRE_LA_FINE = al - fine.date()
        try:
            rimandati = scarica(simboli, tg, ta, None, dal=p068.mezzanotte_ny(dal), al=fine)
        except Exception as e:                          # qualsiasi errore della rete: ci si ferma
            raise fermata(f"Alpaca (le barre al giorno e le azioni societarie dal {dal} al {al})", e) from e
        finally:
            alpaca.OLTRE_LA_FINE = oltre
        if rimandati:
            raise SystemExit(f"prova 68c fermata: errori passeggeri di Alpaca per {', '.join(rimandati)}; i file già scaricati restano: "
                             "rilanciare il lavoro.")
    return {s: archivio.carica(s, tg) for s in simboli}


def azioni_vere(periodo: str, simboli: list[str], dal: date, al: date) -> dict[str, pd.DataFrame | None]:
    if periodo == "ricerca":
        return p068.azioni_vere(simboli)
    return {s: archivio.carica(s, _tipo(TIPI_AZIONI, periodo, al)) for s in simboli}


def minuti_veri(periodo: str, simbolo: str, cal: pd.DataFrame, giorni: list[date], dal: date, al: date
                ) -> tuple[pd.DataFrame | None, dict]:
    """I minuti: nel 2016-2024 quelli della prova 68 (`p068.minuti_veri`); nel periodo del video un archivio per anno (2025 dal 1°
    ottobre, 2026 fino all'11 settembre); nei giorni nuovi un archivio con la data della fine (`p068b.scarica_minuti`)."""
    if periodo == "ricerca":
        return p068.minuti_veri(simbolo, cal, giorni)
    pezzi, fonte = [], {}
    if periodo == "video":
        for anno in range(dal.year, al.year + 1):
            a, b = max(dal, date(anno, 1, 1)), min(al, date(anno, 12, 31))
            pezzi.append(p068b.scarica_minuti(simbolo, cal, a, b, TIPI_MINUTI["video"].format(anno=anno)))
            fonte[anno] = "scaricate"
    else:
        pezzi.append(p068b.scarica_minuti(simbolo, cal, dal, al, _tipo(TIPI_MINUTI, "nuovi", al)))
        fonte[al.year] = "scaricate"
    pezzi = [p for p in pezzi if p is not None and len(p)]
    return (pd.concat(pezzi).sort_index() if pezzi else None), fonte


def _nessuno_scarto(*a, **k) -> dict:
    return {}


def fonti_vere() -> p068b.Fonti:
    return p068b.Fonti(p068b.calendario_vero, giorno_vero, azioni_vere, minuti_veri, _nessuno_scarto)


def fonti_finte(seme: int = 68, fine: date = FINE_FINTA, effetto: float = 0.08) -> p068b.Fonti:
    """Solo per la prova locale e i test, senza rete (nessun prezzo vero: le fonti finte della 68b, che **danno più del chiesto**: il
    calendario 7 giorni in più dalle due parti, le barre e i minuti di tutti gli anni, anche dei giorni vietati; i tagli devono toglierlo)."""
    return p068b.fonti_finte(seme, fine, effetto)


# --- il calcolo --------------------------------------------------------------------------------------------------------------------------
def _candele(minuti: pd.DataFrame | None, cal_df: pd.DataFrame, az: pd.DataFrame | None) -> tuple[p068.Candele, list]:
    cd = p068.candele_da_minuti(minuti[COLONNE_MINUTI] if minuti is not None and len(minuti) else minuti, cal_df)
    fraz = p068.frazionamenti(az)
    p068.con_indicatori(cd, fraz)
    return cd, fraz


def _operazioni(cd: p068.Candele, barre: pd.DataFrame | None, dal: date) -> dict[str, tuple[pd.DataFrame, pd.DataFrame]]:
    asta = p068.chiusure(barre)
    out = {}
    for v in VARIANTI:
        o, ev = p068.operazioni(cd, asta, v, dal)
        out[v] = (arricchisci(o), ev)
    return out


def calcola_ricerca(f: p068b.Fonti) -> dict:
    """Il 2016-2024, da leggere per anno: solo dati dal 1° gennaio 2016 al 31 dicembre 2024 (prima di chiedere altro)."""
    cal_df = p068b.taglia_calendario(f.calendario(DATI_DAL, FINO), DATI_DAL, FINO)
    cal = p068.controlla_calendario(cal_df)
    cal_df = cal_df.loc[cal]
    controlla_date(cal, DATI_DAL, FINO, "il calendario del 2016-2024")
    barre = p068b._tagliati(f.giorno("ricerca", [SIMBOLO], DATI_DAL, FINO), DATI_DAL, FINO)
    az = p068b._tagliati(f.azioni("ricerca", [SIMBOLO], DATI_DAL, FINO), DATI_DAL, FINO, azioni=True)
    controlla_barre_e_azioni(barre, az, DATI_DAL, FINO, "del 2016-2024")
    minuti, fonte = f.minuti("ricerca", SIMBOLO, cal_df, p068.giorni_di(barre.get(SIMBOLO)), DATI_DAL, FINO)
    minuti = p068b.taglia_ny(minuti, DATI_DAL, FINO)
    controlla_date(p068b.giorni_ny(minuti), DATI_DAL, FINO, "i minuti dello SPY del 2016-2024")
    cd, fraz = _candele(minuti, cal_df, az.get(SIMBOLO))
    del minuti
    if not len(cd):
        raise SystemExit("prova 68c fermata: nessuna barra al minuto dello SPY nel 2016-2024.")
    controlla_date(_giorni_candele(cd), DATI_DAL, FINO, "le candele dello SPY del 2016-2024")
    controlla_completi(cal, barre, _giorni_candele(cd), "nel 2016-2024")
    ops = _operazioni(cd, barre.get(SIMBOLO), DECIDE_DAL)
    giorni = [g for g in cal if g >= DECIDE_DAL]
    for v, (o, _) in ops.items():
        controlla_date(o["giorno"], DECIDE_DAL, FINO, f"le operazioni {v} del 2016-2024")
    return {"cal": cal, "cal_df": cal_df, "giorni": giorni, "info": p068.info_candele(cd), "fonte": fonte, "fraz": fraz, "ops": ops,
            "anni": {v: tabella_anni(o, giorni) for v, (o, _) in ops.items()}}


def stacchi(az: pd.DataFrame | None, dal: date, al: date) -> int:
    x = p068b.taglia_azioni(az, dal, al)
    return 0 if x is None or x.empty else int(x.loc[x["tipo"] == "dividendo", "data"].nunique())


def _prima(cal: Sequence[date], giorni: Sequence[date]) -> date:
    i = list(cal).index(giorni[0])
    if i == 0:
        raise SystemExit(f"prova 68c fermata: nessuna seduta prima del {giorni[0]} nel calendario.")
    return cal[i - 1]


def calcola_video(f: p068b.Fonti) -> dict:
    """Il periodo del video, da leggere: solo dati dal 1° ottobre 2025 all'11 settembre 2026 (la parte aperta, solo per lo SPY)."""
    cal_df = p068b.taglia_calendario(f.calendario(APERTO_DAL, APERTO_AL), APERTO_DAL, APERTO_AL)
    if cal_df.empty or cal_df.index[0] != APERTO_DAL or cal_df.index[-1] != APERTO_AL:
        raise SystemExit(f"prova 68c fermata: il calendario del periodo aperto va dal {cal_df.index[0] if len(cal_df) else '—'} al "
                         f"{cal_df.index[-1] if len(cal_df) else '—'}; deve andare dal {APERTO_DAL} al {APERTO_AL} (vedi AMBIGUITA).")
    cal = list(cal_df.index)
    controlla_date(cal, APERTO_DAL, APERTO_AL, "il calendario del periodo del video")
    barre = p068b._tagliati(f.giorno("video", [SIMBOLO], APERTO_DAL, APERTO_AL), APERTO_DAL, APERTO_AL)
    az = p068b._tagliati(f.azioni("video", [SIMBOLO], APERTO_DAL, APERTO_AL), APERTO_DAL, APERTO_AL, azioni=True)
    controlla_barre_e_azioni(barre, az, APERTO_DAL, APERTO_AL, "del periodo del video")
    minuti, fonte = f.minuti("video", SIMBOLO, cal_df, p068b.giorni_ny(barre.get(SIMBOLO)), APERTO_DAL, APERTO_AL)
    minuti = p068b.taglia_ny(minuti, APERTO_DAL, APERTO_AL)
    controlla_date(p068b.giorni_ny(minuti), APERTO_DAL, APERTO_AL, "i minuti dello SPY del periodo del video")
    if minuti is None or not len(minuti):
        raise SystemExit("prova 68c fermata: nessuna barra al minuto dello SPY nel periodo del video.")
    cd, fraz = _candele(minuti, cal_df, az.get(SIMBOLO))
    del minuti
    controlla_date(_giorni_candele(cd), APERTO_DAL, APERTO_AL, "le candele del periodo del video")
    controlla_completi(cal, barre, _giorni_candele(cd), "nel periodo del video (dal 1° ottobre 2025)")
    ops = _operazioni(cd, barre.get(SIMBOLO), VIDEO_DAL)
    giorni = [g for g in cal if VIDEO_DAL <= g <= VIDEO_AL]
    parte = [g for g in cal if PARTE_DAL <= g <= PARTE_AL]
    prima, prima_p = _prima(cal, giorni), _prima(cal, parte)
    lett = {v: leggi(o, giorni, prima, cd) for v, (o, _) in ops.items()}
    lett_p = {v: leggi(o, parte, prima_p, cd) for v, (o, _) in ops.items()}
    spy = p068.spy_rettificato(barre.get(SIMBOLO), az.get(SIMBOLO))
    tenere = p068b.stat_tenere(sui_giorni(spy, [prima, *giorni])[0], prima)
    tenere_p = p068b.stat_tenere(sui_giorni(spy, [prima_p, *parte])[0], prima_p)
    for x in [*lett.values(), *lett_p.values()]:
        controlla_date(x["ops"]["giorno"], VIDEO_DAL, VIDEO_AL, "le operazioni del periodo del video")
        for k in x["conti"].values():
            controlla_date(k["valori"].index, APERTO_DAL, VIDEO_AL, "i conti del periodo del video")
    for x in (tenere, tenere_p):
        controlla_date(x["r"].index, VIDEO_DAL, VIDEO_AL, "il tenere nel periodo del video")
    return {"cal": cal, "giorni": giorni, "prima": prima, "parte": parte, "prima_p": prima_p, "candele": cd,
            "info": p068.info_candele(p068b.sezione(cd, VIDEO_DAL, VIDEO_AL)), "info_tutto": p068.info_candele(cd), "fonte": fonte,
            "fraz": fraz, "ops": ops, "letture": lett, "letture_p": lett_p, "leva": {v: leva(x["ops"]) for v, x in lett.items()},
            "tenere": tenere, "tenere_p": tenere_p, "stacchi": stacchi(az.get(SIMBOLO), APERTO_DAL, APERTO_AL),
            "anni": {v: riga_anno(x["ops"], len(giorni)) for v, x in lett.items()},
            "anni_p": {v: riga_anno(x["ops"], len(parte)) for v, x in lett_p.items()}}


def calcola_nuovi(f: p068b.Fonti, adesso: datetime) -> dict:
    """I giorni nuovi, da leggere: solo dati dal 1° ottobre 2026 all'ultima seduta chiusa."""
    oggi = pd.Timestamp(adesso).tz_convert(NY).date()
    if oggi < NUOVI_DAL:
        return {"cal": []}
    cal_n = p068b.taglia_calendario(f.calendario(NUOVI_DAL, oggi), NUOVI_DAL, oggi)
    giorni = p068b.sedute_chiuse(cal_n, adesso)
    if not giorni:
        return {"cal": []}
    if giorni[0] != NUOVI_DAL:
        raise SystemExit(f"prova 68c fermata: il calendario dei giorni nuovi comincia il {giorni[0]}; deve cominciare il {NUOVI_DAL} "
                         "(vedi AMBIGUITA).")
    fine = giorni[-1]
    cal_n = cal_n.loc[giorni]
    controlla_date(giorni, NUOVI_DAL, fine, "il calendario dei giorni nuovi")
    barre = p068b._tagliati(f.giorno("nuovi", [SIMBOLO], NUOVI_DAL, fine), NUOVI_DAL, fine)
    az = p068b._tagliati(f.azioni("nuovi", [SIMBOLO], NUOVI_DAL, fine), NUOVI_DAL, fine, azioni=True)
    controlla_barre_e_azioni(barre, az, NUOVI_DAL, fine, "dei giorni nuovi")
    minuti, fonte = f.minuti("nuovi", SIMBOLO, cal_n, p068b.giorni_ny(barre.get(SIMBOLO)), NUOVI_DAL, fine)
    minuti = p068b.taglia_ny(minuti, NUOVI_DAL, fine)
    controlla_date(p068b.giorni_ny(minuti), NUOVI_DAL, fine, "i minuti dello SPY dei giorni nuovi")
    if minuti is None or not len(minuti):
        raise SystemExit("prova 68c fermata: nessuna barra al minuto dello SPY nei giorni nuovi.")
    cd, fraz = _candele(minuti, cal_n, az.get(SIMBOLO))
    del minuti
    controlla_date(_giorni_candele(cd), NUOVI_DAL, fine, "le candele dei giorni nuovi")
    controlla_completi(giorni, barre, _giorni_candele(cd), "nei giorni nuovi")
    ops = _operazioni(cd, barre.get(SIMBOLO), NUOVI_DAL)
    prima = NUOVI_DAL - timedelta(days=1)               # solo una data, per il conto (il 30 settembre è vietato: vedi AMBIGUITA)
    lett = {v: leggi(o, giorni, prima, cd) for v, (o, _) in ops.items()}
    spy = p068.spy_rettificato(barre.get(SIMBOLO), az.get(SIMBOLO))
    tenere = p068b.stat_tenere(p068b.tenere_dall_apertura(barre.get(SIMBOLO), spy, giorni), prima)
    for x in lett.values():
        controlla_date(x["ops"]["giorno"], NUOVI_DAL, fine, "le operazioni dei giorni nuovi")
        for k in x["conti"].values():
            controlla_date([g for g in k["valori"].index if g != prima], NUOVI_DAL, fine, "i conti dei giorni nuovi")
    controlla_date(tenere["r"].index, NUOVI_DAL, fine, "il tenere nei giorni nuovi")
    return {"cal": giorni, "fine": fine, "adesso": adesso, "candele": cd, "info": p068.info_candele(cd), "fonte": fonte, "fraz": fraz,
            "ops": ops, "letture": lett, "tenere": tenere, "anni": {v: riga_anno(x["ops"], len(giorni)) for v, x in lett.items()}}


def calcola_con(f: p068b.Fonti, adesso: datetime) -> dict:
    """Prima il 2016-2024 (che non vede niente del 2025-2026), poi il periodo del video, poi i giorni nuovi."""
    ric = calcola_ricerca(f)
    video = calcola_video(f)
    nuovi = calcola_nuovi(f, adesso)
    return {"ric": ric, "video": video, "nuovi": nuovi}


def calcola(finta: bool = False) -> dict:
    f = fonti_finte() if finta else fonti_vere()
    adesso = ADESSO_FINTO if finta else datetime.now(UTC)
    return {**calcola_con(f, adesso), "adesso": adesso}


# --- i testi -----------------------------------------------------------------------------------------------------------------------------
_pc, _n = p068b._pc, p068b._n


def _d(x: float, segno: bool = True) -> str:
    """Dollari, con il separatore delle migliaia."""
    return _n(x, "+,.0f" if segno else ",.0f")


def _t(r: dict) -> str:
    return f"t per operazione {_n(r['t'])}, raggruppato per giorno {_n(r['t_giorni'])}"


def _pb(r: dict) -> str:
    return f"{_n(r['pb'], '+.2f')} punti base ({_t(r)})"


def tabella_video(lett: Mapping[str, dict], tenere: dict, con_video: bool) -> list[str]:
    """La tabella alla maniera del video di una variante: le quattro versioni dei costi e il tenere lo SPY (e i numeri del video)."""
    vid = VIDEO
    col = (["Il video"] if con_video else []) + list(VERSIONI) + ["Tenere lo SPY"]

    def riga(nome: str, video: str, fn, tn=None) -> str:
        celle = ([video] if con_video else []) + [fn(lett["st"][k]) for k in VERSIONI] + [tn(tenere) if tn else "—"]
        return f"| {nome} | " + " | ".join(celle) + " |"
    return ["| | " + " | ".join(col) + " |", "|---|" + "---|" * len(col),
            riga("Guadagno", _pc(vid["guadagno"]), lambda x: _pc(x["guadagno"]), lambda x: _pc(x["guadagno"])),
            riga("Netto (dollari, conto di 10'000)", _d(vid["netto"]), lambda x: _d(x["netto"]), lambda x: _d(x["netto"])),
            riga("Operazioni", str(vid["operazioni"]), lambda x: str(x["operazioni"])),
            riga("Vincenti (netto sopra zero)", _pc(vid["vincenti"], False), lambda x: _pc(x["vincenti"], False)),
            riga("Sharpe alla TradingView (mesi, tasso 2%, non annuo)", f"{vid['sharpe']:.2f} (non dice come)",
                 lambda x: _n(x["sharpe_tv"]), lambda x: _n(x["sharpe_tv"])),
            riga("Sharpe annuo sui rendimenti di ogni giorno", f"{vid['sharpe']:.2f} (non dice come)", lambda x: _n(x["sharpe"]),
                 lambda x: _n(x["sharpe"])),
            riga("Perdita massima (anche dentro le operazioni; il tenere sulle chiusure)", _pc(vid["perdita"]),
                 lambda x: _pc(x["perdita"]), lambda x: _pc(x["perdita"])),
            riga("Perdita massima sulle operazioni chiuse", "—", lambda x: _pc(x["perdita_chiuse"])),
            riga("Guadagni / perdite", f"{vid['pf']:.2f}", lambda x: _n(x["pf"])),
            riga("Guadagno medio a operazione (dollari)", _d(vid["media"]), lambda x: _d(x["media"])),
            riga("Vincita media / perdita media (dollari)", f"{vid['vincita_media']:.0f} / {vid['perdita_media']:.0f}",
                 lambda x: f"{_d(x['vincita_media'], False)} / {_d(x['perdita_media'], False)}"),
            riga("Vincita media diviso perdita media", f"{vid['rapporto']:.2f}", lambda x: _n(x["rapporto"])),
            riga("Il filo più lungo di vincite / di perdite", f"{vid['fili'][0]} / {vid['fili'][1]}",
                 lambda x: f"{x['fili'][0]} / {x['fili'][1]}"),
            riga("Costi pagati: commissioni / scarto e slittamento (dollari)", f"{vid['commissioni']:.0f} / —",
                 lambda x: f"{_d(x['commissioni'], False)} / {_d(x['scarto'], False)}"),
            riga("Il conto si ferma (a zero o sotto)", "—", lambda x: str(x["chiuso"]) if x["chiuso"] is not None else "no")]


def righe_senza_costi(lett: dict, con_video: bool) -> list[str]:
    """Le letture senza costi di una variante in un periodo (accanto i numeri del video, se `con_video`)."""
    le = lett["letture"]
    r, c, v = le["tutte"], le["comprate"], le["vendute"]
    vid = (lambda s: f" (video: {s})") if con_video else (lambda s: "")
    motivi = " / ".join(str(le["motivi"].get(m, 0)) for m in p068.MOTIVI)
    mesi = ", ".join(f"{m} {_n(x['pb'], '+.2f')} pb ({x['n']}; {_d(x['dollari'])} $)" for m, x in le["mesi"].items()) or "—"
    return [
        (f"* **Operazioni per seduta**: {_n(le['per_seduta'])} su {le['sedute']} sedute{vid('circa 0,83')}; **sedute con almeno "
         f"un'operazione** {_pc(le['quota_sedute'], False)}{vid('circa 37%')}; nelle sedute con operazioni {_n(le['per_seduta_attiva'], '.1f')} "
         f"per seduta{vid('circa 2,2')}."),
        (f"* **Vincita media / perdita media in punti dell'indice** (lo SPY per 10): {_n(r['punti_vinc'])} / {_n(r['punti_perd'])}"
         f"{vid('7,6 / 4,4')}."),
        (f"* **Il guadagno medio a operazione**: **{_pb(r)}**; vincenti {_pc(r['vincenti'], False)} su {r['n']}; mediana "
         f"{_n(r['mediana'], '+.2f')} punti base; un contratto {_d(r['dollari'])} dollari{vid('circa +3 punti base a operazione')}."),
        (f"* **Comprate contro vendute**: comprate {c['n']}, {_pb(c)}, vincenti {_pc(c['vincenti'], False)}; vendute {v['n']}, {_pb(v)}, "
         f"vincenti {_pc(v['vincenti'], False)}."),
        ("* **Per ora del giorno** (all'ingresso): " + "; ".join(
            f"{f} {x['n']}, {_n(x['pb'], '+.2f')} pb (t {_n(x['t'])} / {_n(x['t_giorni'])})" for f, x in le["fasce"].items()) + "."),
        f"* **Per mese** (punti base, operazioni, dollari di un contratto): {mesi}.",
        f"* **Le uscite**: sulla media / all'incrocio contrario / alla chiusura del giorno: {motivi}.",
    ]


def righe_leva(lv: Mapping[str, dict]) -> list[str]:
    out = []
    for v in VARIANTI:
        x = lv[v]
        testa = (f"* **Variante {v}** (senza costi, con la posizione uguale al conto rimessa a ogni operazione: {_pc(x['senza'])}; un "
                 f"contratto all'inizio vale circa {_n(x['iniziale'], '.0f')} volte il conto, nel video circa 38): ")   # intero: un decimale farebbe ricavare il prezzo (revisione)
        if np.isfinite(x["leva"]):
            testa += f"servirebbe una leva di **{x['leva']:.1f}** volte il conto"
        elif np.isfinite(x["senza"]) and x["senza"] <= 0:
            testa += "nessuna leva arriva al +200,1%: senza costi non si guadagna"
        else:
            testa += f"nessuna leva arriva al +200,1%: il massimo è {_pc(x['massimo'])} con una leva di {_n(x['leva_massimo'], '.1f')}"
        if np.isfinite(x["contratti"]):
            testa += (f"; con contratti fissi ne servirebbero {x['contratti']:.1f} per i +20'010 dollari del video (un contratto senza "
                      f"costi {_d(x['netto_contratto'])} dollari).")
        else:
            testa += (f"; con contratti fissi nessun numero di contratti arriva ai +20'010 dollari del video (un contratto senza costi "
                      f"{_d(x['netto_contratto'])} dollari).")
        out.append(testa)
    return out


def _cella_anno(x: dict) -> str:
    return (f"{x['sedute']} | {_n(x['per_seduta'])} | {_pc(x['quota_sedute'], False)} | {x['n']} | {_pc(x['vincenti'], False)} | "
            f"{_n(x['pb'], '+.2f')} ({_n(x['t'])}; {_n(x['t_giorni'])}) | {_d(x['dollari'])} | {_d(x['dollari_es'])}")


def tabella_anni_testo(c: dict, v: str) -> list[str]:
    ric, vid, nuo = c["ric"], c["video"], c["nuovi"]
    righe = [("| Anno | Sedute | Operazioni per seduta | Sedute con operazioni | Operazioni | Vincenti | Punti base medi (t per operazione; "
              "t raggruppato) | Dollari per un contratto, senza costi | Con i costi del future (17 a operazione) |"),
             "|---|---|---|---|---|---|---|---|---|"]
    righe += [f"| {a} | {_cella_anno(x)} |" for a, x in ric["anni"][v].items() if a != "insieme"]
    righe.append(f"| **2016-2024 insieme** | {_cella_anno(ric['anni'][v]['insieme'])} |")
    righe.append(f"| **Il periodo del video** ({VIDEO_DAL} - {VIDEO_AL}) | {_cella_anno(vid['anni'][v])} |")
    righe.append(f"| La parte ({PARTE_DAL} - {PARTE_AL}) | {_cella_anno(vid['anni_p'][v])} |")
    if nuo["cal"]:
        righe.append(f"| I giorni nuovi ({nuo['cal'][0]} - {nuo['cal'][-1]}) | {_cella_anno(nuo['anni'][v])} |")
    return righe


def _dentro(x: float, lim: tuple[float, float]) -> str:
    return "—" if not np.isfinite(x) else ("dentro" if lim[0] <= x <= lim[1] else "fuori")


def tabella_confronto(vid: dict) -> list[str]:
    """In breve: i numeri del video, la previsione scritta prima e la regola mostrata, senza costi e con i costi del future."""
    lv = vid["letture"]

    def cella(fn) -> str:
        return " | ".join(fn(lv[v]) for v in VARIANTI)

    def tutte(x: dict) -> dict:
        return x["letture"]["tutte"]
    es, sc = "costi di un future ES", "senza costi"
    return ["| | Il video | La previsione scritta prima | Variante A | Variante B |", "|---|---|---|---|---|",
            "| Operazioni | 174 | 450-650 | " + cella(lambda x: f"{tutte(x)['n']} ({_dentro(tutte(x)['n'], PREVISIONE['operazioni'])})") + " |",
            ("| Vincenti, senza costi | 55,8% (dopo i costi del video) | 25-35% | "
             + cella(lambda x: f"{_pc(tutte(x)['vincenti'], False)} ({_dentro(tutte(x)['vincenti'], PREVISIONE['vincenti'])})") + " |"),
            ("| Punti base medi a operazione, senza costi | circa +3 | fra −0,5 e +0,5 | "
             + cella(lambda x: f"{_n(tutte(x)['pb'], '+.2f')} ({_dentro(tutte(x)['pb'], PREVISIONE['pb'])}; t {_n(tutte(x)['t'])} / "
                     f"{_n(tutte(x)['t_giorni'])})") + " |"),
            ("| Guadagno con i costi di un future ES (conto da 10'000) | — | perde | "
             + cella(lambda x: f"{_pc(x['st'][es]['guadagno'])} ({'perde' if x['st'][es]['netto'] < 0 else 'non perde'})") + " |"),
            ("| Guadagno senza costi (conto da 10'000) | +200,1% (con i costi del video) | niente vicino al +200% | "
             + cella(lambda x: f"{_pc(x['st'][sc]['guadagno'])} ({'lontano' if x['st'][sc]['guadagno'] < VICINO else 'vicino'})") + " |"),
            ("| Guadagno con i costi del video | +200,1% | — | " + cella(lambda x: _pc(x["st"]["costi del video"]["guadagno"])) + " |"),
            ("| Operazioni per seduta; sedute con un'operazione | circa 0,83; circa 37% | 2-3, tutti i giorni (la prova 68) | "
             + cella(lambda x: f"{_n(x['letture']['per_seduta'])}; {_pc(x['letture']['quota_sedute'], False)}") + " |"),
            ("| Vincita / perdita media in punti dell'indice, senza costi | 7,6 / 4,4 | — | "
             + cella(lambda x: f"{_n(tutte(x)['punti_vinc'])} / {_n(tutte(x)['punti_perd'])}") + " |")]


def righe_dei_dati(c: dict) -> list[str]:
    ric, vid, nuo = c["ric"], c["video"], c["nuovi"]
    cal = ric["cal"]
    anticipate = sum(1 for g in cal if pd.Timestamp(ric["cal_df"].loc[g, "chiusura"]).tz_convert(NY).time() != time(16, 0))

    def fonte(f: Mapping) -> str:
        return "/".join(f"{k} {n} anni" for k, n in Counter(f.values()).items()) or "nessun minuto"

    def fraz(x: Sequence) -> str:
        return ", ".join(f"{d} ({r:g})" for d, r in x) or "nessuno"
    righe = [
        (f"* **Il 2016-2024**: {len(cal)} giorni di borsa dal {cal[0]} al {cal[-1]} ({anticipate} chiusure anticipate), decisioni dal "
         f"{DECIDE_DAL}; lo SPY con candele in {len(ric['info']['giorni'])} giorni ({ric['info']['incompleti']} con blocchi senza minuti), "
         f"{ric['info']['candele']} candele; i minuti: {fonte(ric['fonte'])}; frazionamenti {fraz(ric['fraz'])}."),
        (f"* **Il periodo del video**: {len(vid['giorni'])} sedute dal {vid['giorni'][0]} al {vid['giorni'][-1]} (in contanti alla "
         f"chiusura del {vid['prima']}); la EMA dalle candele del {vid['cal'][0]} ({len(vid['cal'])} sedute aperte in tutto); lo SPY con "
         f"candele in {len(vid['info']['giorni'])} sedute del periodo ({vid['info']['incompleti']} con blocchi senza minuti); "
         f"frazionamenti {fraz(vid['fraz'])}. La parte: {len(vid['parte'])} sedute dal {vid['parte'][0]} al {vid['parte'][-1]} (in "
         f"contanti alla chiusura del {vid['prima_p']})."),
        (f"* **I dividendi dello SPY nel periodo aperto**: {vid['stacchi']} stacchi su {DIVIDENDI_ATTESI} attesi"
         + ("." if vid["stacchi"] >= DIVIDENDI_ATTESI else
            f": **ne mancano {DIVIDENDI_ATTESI - vid['stacchi']}**, il tenere lo SPY è più basso del vero (circa lo 0,3% per stacco).")),
    ]
    if nuo["cal"]:
        righe.append(f"* **I giorni nuovi**: {len(nuo['cal'])} sedute dal {nuo['cal'][0]} al {nuo['cal'][-1]} (l'ultima seduta chiusa "
                     f"prima del calcolo, {pd.Timestamp(nuo['adesso']).tz_convert('UTC'):%Y-%m-%d %H:%M} UTC); lo SPY con candele in "
                     f"{len(nuo['info']['giorni'])} giorni ({nuo['info']['incompleti']} con blocchi senza minuti); la EMA dalla prima "
                     "candela del 1° ottobre.")
    else:
        righe.append("* **I giorni nuovi**: nessuna seduta chiusa dal 1° ottobre 2026 prima del calcolo.")
    righe += [
        (f"* **I costi dello SPY** (metà per lato): scarto {MEZZO_SCARTO[SIMBOLO] / PB:.3f} punti base (le prove 1 e 2), slittamento "
         f"{SLITTAMENTO_SPY / PB:.1f} punti base, commissioni di Interactive Brokers «fisso» su 500 quote."),
        ("* **I tagli controllati**: il 2016-2024 dal 1° gennaio 2016 al 31 dicembre 2024; il periodo del video dal 1° ottobre 2025 (solo "
         "la EMA fino al 7 novembre) all'11 settembre 2026; i giorni nuovi dal 1° ottobre 2026; nessun giorno vietato (dal 1° gennaio al "
         "30 settembre 2025 e dal 12 al 30 settembre 2026) in candele, operazioni, conti e tenere."),
    ]
    return righe


def righe_esito(vid: dict) -> list[str]:
    out = []
    for v in VARIANTI:
        x = vid["letture"][v]
        r = x["letture"]["tutte"]
        numeri = f"media {_n(r['pb'], '+.2f')} punti base su {r['n']} operazioni, {_t(r)}"
        if condizione(x):
            out.append(f"* **Variante {v}**: nel periodo del video guadagna prima dei costi con un t di almeno 2 ({numeri}): **si scrive "
                       "un'idea nuova** («la regola del video funziona nel 2026, non prima»), da provare solo sui giorni in avanti. Il "
                       "periodo del video, già usato, non conferma niente.")
        else:
            out.append(f"* **Variante {v}**: nel periodo del video non guadagna prima dei costi con un t di almeno 2 ({numeri}): **i numeri "
                       "del video non vengono dalle regole mostrate**. Lo strumento, il periodo e le impostazioni ora sono quelli del video.")
    return out


def testo_risultati(c: dict) -> list[str]:
    vid, nuo = c["video"], c["nuovi"]
    blocchi_video, blocchi_parte, blocchi_nuovi, anni = [], [], [], []
    for v in VARIANTI:
        titolo = f"variante {v} ({VARIANTI[v]})"
        blocchi_video += [f"### La {titolo}", "", *tabella_video(vid["letture"][v], vid["tenere"], True), "",
                          "Senza costi (letture della regola, non del conto):", "", *righe_senza_costi(vid["letture"][v], True), ""]
        blocchi_parte += [f"### La {titolo}", "", *tabella_video(vid["letture_p"][v], vid["tenere_p"], False), "",
                          *righe_senza_costi(vid["letture_p"][v], False), ""]
        if nuo["cal"]:
            blocchi_nuovi += [f"### La {titolo}", "", *tabella_video(nuo["letture"][v], nuo["tenere"], False), "",
                              *righe_senza_costi(nuo["letture"][v], False), ""]
        anni += [f"### La {titolo}", "", *tabella_anni_testo(c, v), ""]
    nuovi = (["## I giorni nuovi, da leggere", "",
              (f"Dal {nuo['cal'][0]} al {nuo['cal'][-1]}, un conto da 10'000 dollari a 500 quote; la EMA dalla prima candela del 1° "
               "ottobre; il tenere dall'apertura del 1° ottobre."), "", *blocchi_nuovi]
             if nuo["cal"] else ["## I giorni nuovi, da leggere", "", "Nessuna seduta chiusa dal 1° ottobre 2026.", ""])
    return [
        "# Prova 68c — risultati", "",
        (f"Calcolato da `python -m stock.prove.p068c` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
         "`P068c_video_su_spy_2026.md` (committate prima) e il calcolo delle prove 68 e 68b (`p068.py`, `p068b.py`). Il calendario, le "
         "barre al minuto e al giorno dello SPY (come scambiate, feed «sip») e le azioni societarie da Alpaca. **Il periodo del video è "
         "l'apertura del periodo chiuso solo per lo SPY, dal 1° ottobre 2025 all'11 settembre 2026, decisa dal proprietario il 7 dicembre "
         "2026: si legge e non decide niente. Non c'è un esame, nessuna serie si salva.**"), "",
        "**Le ambiguità chiuse così** (nel programma, prima della prima esecuzione; la lettura più prudente dove le regole non dicono):", "",
        *AMBIGUITA, "",
        ("Quelle della prova 68 (valgono quelle sulla regola e sulle barre al minuto; non quelle sul conto, sui gruppi, sui contanti e "
         "sull'esame):"), "", *p068.AMBIGUITA, "",
        "## In breve: il video, la previsione scritta prima e la regola mostrata (il periodo del video)", "", *tabella_confronto(vid), "",
        "## I dati", "", *righe_dei_dati(c), "",
        f"## Il periodo del video ({VIDEO_DAL} - {VIDEO_AL}), da leggere", "",
        ("Un conto da **10'000 dollari** con **500 quote SPY fisse** a operazione (un contratto ES), le quattro versioni dei costi una "
         "accanto all'altra; i numeri del video dalle sue immagini. Il tenere lo SPY sugli stessi giorni, con i dividendi."), "",
        *blocchi_video,
        "### La leva che servirebbe per il +200,1% del video (solo un conto)", "", *righe_leva(vid["leva"]), "",
        f"## La parte dal {PARTE_DAL} al {PARTE_AL} (le due date leggibili del video), da leggere", "",
        "Un conto nuovo da 10'000 dollari (i numeri del video sono di tutto il suo periodo: qui non si mettono accanto).", "",
        *blocchi_parte,
        *nuovi,
        "## Il 2016-2024 per anno, con un contratto (da leggere: il periodo del video è diverso dal passato?)", "",
        "Senza il conto da 10'000 (in nove anni un conto fisso si sarebbe fermato presto). Sotto, nella stessa forma, i periodi del 2025-2026.",
        "", *anni,
        "## Cosa vuol dire (scritto prima)", "", *righe_esito(vid), "",
        "In nessun caso la prova entra nella miscela o sul demo: non c'è un esame.", "",
        "Nel conto: 3 prove (le varianti A e B sullo SPY con un contratto, più l'apertura del periodo chiuso)."]


def righe_corte(c: dict) -> list[str]:
    vid, nuo, ric = c["video"], c["nuovi"], c["ric"]
    out = []
    for nome, lett in (("video", vid["letture"]), ("parte", vid["letture_p"]), *((("nuovi", nuo["letture"]),) if nuo["cal"] else ())):
        for v in VARIANTI:
            x, r = lett[v], lett[v]["letture"]["tutte"]
            out.append(f"{nome} {v}: {r['n']} operazioni ({_n(x['letture']['per_seduta'])} a seduta, sedute "
                       f"{_pc(x['letture']['quota_sedute'], False)}), senza costi {_n(r['pb'], '+.2f')} pb (t {_n(r['t'])} / "
                       f"{_n(r['t_giorni'])}), vincenti {_pc(r['vincenti'], False)}; guadagno senza / video / ES / SPY "
                       + " / ".join(_pc(x["st"][k]["guadagno"]) for k in VERSIONI)
                       + (" (video: 174, 55.8%, +200.1%)" if nome == "video" else ""))
    if not nuo["cal"]:
        out.append("giorni nuovi: nessuna seduta chiusa")
    for v in VARIANTI:
        x = ric["anni"][v]["insieme"]
        out.append(f"2016-2024 {v}: {x['n']} operazioni ({_n(x['per_seduta'])} a seduta), {_n(x['pb'], '+.2f')} pb (t {_n(x['t'])} / "
                   f"{_n(x['t_giorni'])}), un contratto {_d(x['dollari'])} $, con il future {_d(x['dollari_es'])} $")
    out.append("leva per il +200,1%: " + "; ".join(f"{v} {_n(vid['leva'][v]['leva'], '.1f')} (massimo {_pc(vid['leva'][v]['massimo'])})"
                                                   for v in VARIANTI))
    out.append("esito: " + "; ".join(f"{v} {'idea nuova (t ≥ 2)' if condizione(vid['letture'][v]) else 'non dalle regole mostrate'}"
                                     for v in VARIANTI))
    return out


def _main(finta: bool = False) -> None:
    if not finta:
        p068._INIZIO[:] = [datetime.now(UTC)]
    c = calcola(finta)
    corto = righe_corte(c)
    if finta:
        print("PROVA LOCALE con dati finti, senza rete (Alpaca non interrogato): non è il risultato, nessun file scritto.")
        print("\n".join(corto))
        return
    RISULTATI.write_text("\n".join(testo_risultati(c)) + "\n")
    print("\n".join(corto + [f"risultati in {RISULTATI.name}"]))


def main(finta: bool = False) -> None:
    """Come `_main`; le fermate delle funzioni delle prove 68 e 68b si dicono della prova 68c."""
    try:
        _main(finta)
    except SystemExit as e:
        if isinstance(e.code, str):
            for p in ("prova 68b fermata", "prova 68 fermata"):
                if e.code.startswith(p):
                    raise SystemExit("prova 68c fermata" + e.code[len(p):]) from None
        raise


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)
