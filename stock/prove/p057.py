"""Prova 57 — il rimbalzo solo senza notizie: ogni settimana i 20 titoli dell'S&P 500 scesi di più nelle ultime 5 sedute fra quelli senza
nessuna notizia nelle stesse 5 sedute, comprati a pesi uguali e tenuti fino alla settimana dopo (idea I68; Chan 2003). È la regola della
prova 11 con un solo cambio: il filtro delle notizie.

    python -m stock.prove.p057            # servono le chiavi di Alpaca e l'archivio delle notizie: gira su GitHub (azioni-ricerca)
    python -m stock.prove.p057 --finta    # prova del programma in locale, con i rendimenti mescolati a caso (non è il risultato)

Regole: `P057_rimbalzo_senza_notizie.md` (scritte e committate prima del calcolo). Le notizie: l'archivio di Alpaca
(`stock/dati/notizie.py`), solo la data di creazione e i simboli, caricati come la prova 56 (il testo non serve e non si stampa); la
composizione dell'indice: `dati/P028_membri.csv.gz`; i giorni di borsa e l'ora di chiusura: il calendario di Alpaca, come la prova 11. La
forma è quella delle prove 55 e 56.
"""
from __future__ import annotations

import sys
from collections.abc import Iterable, Mapping
from datetime import UTC, date, datetime
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from stock.prove.p001 import CAPITALE, QUI, carica_serie, comprare_e_tenere, salva_serie
from stock.prove.p003 import prepara_titolo, rendimenti, scarti_misurati
from stock.prove.p011 import costi_per
from stock.prove.p027 import scarica
from stock.prove.p028 import decisioni as fine_mese
from stock.prove.p028 import ritorno
from stock.prove.p030 import membri_al, settimane
from stock.prove.p031 import LIQUIDA_DOPO
from stock.prove.p032 import campionamento, t_di
from stock.prove.p035 import dd, sr, tot
from stock.prove.p056 import carica_notizie, in_marzo_aprile_2020
from stock.simulatore import asticella
from stock.simulatore.costi import Costi
from stock.simulatore.finestre import finestre
from stock.simulatore.portafoglio import StatoConto, Storia, simula_conto, verso_pesi

FINO = date(2024, 12, 31)
SEDUTE = 5                                # il rendimento delle ultime 5 sedute (prova 11): servono 6 chiusure
QUANTI = 20                               # i 20 scesi di più (prova 11)
MINIMO = 40                               # meno di 40 membri senza notizie: quella settimana niente (il doppio dei 20, fissato prima)
NY = ZoneInfo("America/New_York")
TIPI = {"raw": "1Day_allora", "az": "azioni_allora", "asof": "-"}
ESITO_SCARTI = QUI.parent / "dati" / "ESITO_CONTROLLI_UNIVERSO.md"
RISULTATI = QUI / "P057_risultati.md"
AMBIGUITA = [
    ("* **I membri di ogni settimana**: `P028_membri.csv.gz` ha una riga per fine mese; per una decisione vale l'ultimo fine mese prima "
     "del giorno della decisione o uguale a lui (come la prova 30: «per una decisione a metà mese vale l'ultimo fine mese prima»). Il primo "
     "fine mese del file è il 29 gennaio 2016: le settimane di gennaio prima non hanno la composizione (servirebbe quella di fine mese, "
     "cioè il futuro) e non si contano. La prima decisione è venerdì 29 gennaio 2016 (in gennaio 2016 e con 6 chiusure, come chiedono le "
     "regole); l'archivio delle notizie parte dal 1° gennaio 2016 e la prima finestra (dopo la chiusura del 22 gennaio) è tutta dentro."),
    ("* **I giorni di borsa e la settimana**: il calendario di Alpaca, come la prova 11; la settimana va dal lunedì alla domenica e la "
     "decisione è il suo ultimo giorno di borsa. La settimana del 30-31 dicembre 2024 finisce nel 2025 (2 e 3 gennaio): lì nessuna "
     "decisione; l'ultima è il 27 dicembre 2024 e si tiene fino al 31 dicembre, come la prova 11."),
    ("* **Il rendimento della settimana**: come la prova 11, l'ultima chiusura rettificata (`prepara_titolo`, simbolo di allora) diviso la "
     "sesta chiusura del titolo contata all'indietro dal giorno della decisione compreso, meno 1; servono la barra del giorno della "
     "decisione e 6 chiusure. Chi non le ha resta fuori dalla scelta e dal conto dei 40, e si conta."),
    ("* **«Dopo la chiusura della sesta seduta prima»**: la seduta della sesta chiusura usata nel rendimento (le stesse 5 sedute; per un "
     "titolo senza buchi nei prezzi è la sesta seduta della borsa contando il giorno della decisione, i casi diversi si contano). La "
     "finestra va dall'istante della chiusura di quella seduta (escluso) all'istante della chiusura della decisione (compreso), confrontati "
     "al nanosecondo con l'istante di creazione della notizia (in UTC nell'archivio). «La chiusura» è l'ora di chiusura del calendario di "
     "Alpaca, a New York con la sua ora legale: le 16:00, le 13:00 nelle chiusure anticipate (il venerdì dopo il Ringraziamento è ogni anno "
     "un giorno di decisione)."),
    ("* **«Il simbolo del titolo fra i suoi simboli»**: il simbolo del membro (di allora, `P028_membri.csv.gz`) confrontato così com'è con "
     "i simboli dell'archivio, come le prove 46, 51, 53 e 56; conta ogni notizia, con qualsiasi numero di simboli e anche se gli altri "
     "simboli non sono membri. Una notizia su un titolo che non è membro quella settimana non conta per nessuno."),
    ("* **«Fra i membri senza notizie», i 40**: si contano i membri con il rendimento (la barra del giorno e 6 chiusure) e senza notizie "
     "nella loro finestra; i membri senza il rendimento non si possono scegliere e restano fuori anche dal conto (come i membri senza il "
     "prezzo nelle prove 39, 41, 55 e 56). A pari rendimento vale l'ordine alfabetico, come la prova 11."),
    ("* **«Quella settimana niente»**: alla decisione si vende tutto (all'apertura dopo) e la settimana si passa in contanti, come gli "
     "elenchi vuoti delle prove 31-56."),
    ("* **L'esecuzione**: come la prova 11, con il simulatore delle prove 31-56: a ogni decisione i 20 si riportano a un ventesimo del 98% "
     "del conto (anche quelli che restano), azioni intere, a mercato all'apertura del giorno di borsa dopo, prima le vendite; un titolo in "
     "mano che resta 5 giorni di borsa senza prezzi si chiude all'ultima chiusura e si conta (come le prove 31-56: la prova 11 non lo "
     "faceva e teneva in mano 3 titoli usciti dal listino). I costi sono quelli delle prove 31-56 (`costi_per`), senza il prestito: niente "
     "vendite allo scoperto."),
    ("* **«Il rendimento della settimana dopo»** (da leggere): dalla chiusura della decisione alla chiusura della decisione dopo (per "
     "l'ultima, il 31 dicembre 2024), la media dei 20 (la funzione `ritorno` delle prove 28-56, che si ferma all'ultimo prezzo se il titolo "
     "sparisce) meno lo SPY sulle stesse chiusure, prima dei costi; le settimane senza scelta non entrano."),
    ("* **«La stessa regola con le notizie»** (da leggere): i 20 scesi di più fra i membri con il rendimento e con almeno una notizia nella "
     "finestra, con lo stesso minimo di 40 (con notizie), simulati come la strategia (con i costi e senza); non si salvano come serie e "
     "non entrano nel conto delle prove."),
    ("* **I trimestri**: quelli delle finestre di `METODO.md` (sezione 4) dal primo giorno del mese del primo ordine in poi, come gli esami "
     "delle prove 30-56: i 32 trimestri dal gennaio 2017 al dicembre 2024, gli stessi della prova 11."),
    ("* **La soglia dello Sharpe corretto** è 0,80, con i gruppi che perdono di sicuro fuori dalla varianza (`METODO.md`, sezione 1); "
     "accanto il valore con tutti i gruppi nella varianza."),
]


# --- la finestra delle notizie, il rendimento e la scelta (senza rete) ----------------------------------------------------------------
def chiusura(g: date, chiusure: Mapping[date, datetime] | None = None) -> datetime:
    """L'istante della chiusura della seduta del giorno `g`: l'ora del calendario di borsa se c'è (13:00 nelle chiusure anticipate),
    altrimenti le 16:00 di New York."""
    if chiusure and g in chiusure:
        return chiusure[g]
    return datetime(g.year, g.month, g.day, 16, tzinfo=NY)


def _ns(t: datetime) -> int:
    """Nanosecondi UTC di un istante con il fuso orario (un istante senza fuso è un errore, non si indovina)."""
    x = pd.Timestamp(t)
    if x.tzinfo is None:
        raise ValueError(f"{t}: un istante senza fuso orario")
    return int(x.tz_convert("UTC").value)


def indice_notizie(notizie: pd.DataFrame, universo: Iterable[str] | None = None) -> dict[str, np.ndarray]:
    """Simbolo → gli istanti di creazione (nanosecondi UTC, in ordine) delle notizie che lo hanno fra i simboli, qualunque sia il numero
    dei simboli della notizia. Con `universo` si tengono solo i suoi simboli (meno memoria)."""
    t = pd.DatetimeIndex(notizie["creata"]).tz_convert("UTC").as_unit("ns").asi8
    df = pd.DataFrame({"t": t, "s": notizie["simboli"].to_numpy()}).explode("s").dropna(subset=["s"])
    if universo is not None:
        df = df[df["s"].isin(set(universo))]
    return {str(s): np.sort(x.to_numpy(dtype=np.int64)) for s, x in df.groupby("s")["t"]}


def con_notizie(tempi: Mapping[str, np.ndarray], simboli: Iterable[str], inizio: datetime | Mapping[str, datetime],
                fine: datetime) -> set[str]:
    """I `simboli` con almeno una notizia creata dopo `inizio` (escluso) e fino a `fine` (compreso), al nanosecondo. `inizio` può essere
    uno per titolo (la chiusura della sua sesta seduta prima); i simboli che non sono in `simboli` (i non membri) non si guardano."""
    f = _ns(fine)
    out = set()
    for s in set(simboli):
        t = tempi.get(s)
        if t is None or len(t) == 0:
            continue
        a = _ns(inizio[s] if isinstance(inizio, Mapping) else inizio)
        if np.searchsorted(t, f, side="right") > np.searchsorted(t, a, side="right"):
            out.add(s)
    return out


def rendimento_della_settimana(rett: pd.Series, g: date, sedute: int = SEDUTE) -> tuple[float, date] | None:
    """Il rendimento delle ultime `sedute` sedute alla chiusura di `g` (chiusure rettificate in ordine, come la prova 11: servono la barra
    di `g` e `sedute` + 1 chiusure) e il giorno della prima di quelle chiusure (la «sesta seduta prima»); None se manca qualcosa."""
    if g not in rett.index:
        return None
    i = rett.index.get_loc(g)
    if isinstance(i, slice):                          # un giorno ripetuto nei prezzi (non dovrebbe esserci): vale l'ultima barra
        i = i.stop - 1
    elif not isinstance(i, (int, np.integer)):
        i = int(np.flatnonzero(i)[-1])
    if i < sedute:
        return None
    a, b = float(rett.iloc[i - sedute]), float(rett.iloc[i])
    if not (np.isfinite(a) and np.isfinite(b)) or a <= 0:
        return None
    return b / a - 1, rett.index[i - sedute]


def piu_scesi(rendimenti_sett: Mapping[str, float], ammessi: Iterable[str], quanti: int = QUANTI, minimo: int = MINIMO) -> list[str]:
    """Fra gli `ammessi` che hanno il rendimento, i `quanti` con il rendimento più basso (a pari rendimento in ordine alfabetico, come la
    prova 11); con meno di `minimo` ammessi con il rendimento, niente. In ordine alfabetico."""
    c = [s for s in set(ammessi) if s in rendimenti_sett and np.isfinite(rendimenti_sett[s])]
    if len(c) < minimo:
        return []
    return sorted(sorted(c, key=lambda s: (rendimenti_sett[s], s))[:quanti])


def scelta_senza_notizie(rendimenti_sett: Mapping[str, float], membri: Iterable[str], con: Iterable[str]) -> list[str]:
    """La scelta della prova: fra i membri con il rendimento e senza notizie nella finestra, i 20 scesi di più; meno di 40: niente."""
    return piu_scesi(rendimenti_sett, set(membri) - set(con))


def scelta_con_notizie(rendimenti_sett: Mapping[str, float], membri: Iterable[str], con: Iterable[str]) -> list[str]:
    """Da leggere accanto: la stessa scelta fra i membri con almeno una notizia nella finestra (stesso minimo di 40)."""
    return piu_scesi(rendimenti_sett, set(membri) & set(con))


def decisioni_settimanali(giorni: list[date], dal: date, fino: date = FINO) -> list[date]:
    """L'ultimo giorno di borsa di ogni settimana (dal lunedì alla domenica) che ha una settimana dopo nel calendario, dal `dal` al `fino`."""
    return [g for g, _, _ in settimane(sorted(giorni)) if dal <= g <= fino]


def strategia(elenchi: Mapping[date, list[str]], quanti: int = QUANTI):
    """A ogni decisione un ventesimo del 98% del conto in ciascuno dei 20 (`verso_pesi`: azioni intere, all'apertura dopo, prima le
    vendite); un elenco vuoto vende tutto. Niente vendite allo scoperto, niente leva."""
    def decidi(giorno: date, storia: Storia, stato: StatoConto) -> list:
        scelti = elenchi.get(giorno)
        if scelti is None:
            return []
        pesi = {s: 1 / quanti for s in scelti}
        prezzi = {}
        for s in set(pesi) | set(stato.azioni):
            h = storia(s)
            if h is not None and not h.empty:
                prezzi[s] = float(h["close"].iloc[-1])
        return verso_pesi(stato, pesi, prezzi, etichetta="settimana")
    return decidi


# --- i dati --------------------------------------------------------------------------------------------------------------------------
def giorni_di_borsa(finta: bool, rett_spy: pd.Series | None = None) -> tuple[list[date], dict[date, datetime], str]:
    """I giorni di borsa fino al 31 dicembre 2024 e l'istante di chiusura di ognuno: il calendario di Alpaca, come la prova 11 (con le
    chiusure anticipate); con `finta` (senza le chiavi), i giorni dello SPY con la chiusura alle 16:00."""
    if finta:
        return sorted(d for d in rett_spy.index if d <= FINO), {}, "i giorni dello SPY, chiusure alle 16:00 (prova locale)"
    from stock.dati import alpaca
    cal = alpaca.calendario("2015-11-01", FINO.isoformat())
    giorni = sorted(d for d in cal.index if d <= FINO)
    return giorni, {d: cal.loc[d, "chiusura"] for d in giorni}, "il calendario di Alpaca"


def calcola(finta: bool = False) -> dict:
    fini, membri = fine_mese()
    rett_spy = None
    if finta:
        TIPI.update(raw="1Day_raw", az="azioni", asof=None)
        _, rett_spy, _ = prepara_titolo("SPY", FINO, TIPI["raw"], TIPI["az"])
    else:
        scarica(["SPY", "QQQ"])
    giorni, chiusure, fonte = giorni_di_borsa(finta, rett_spy)
    dec = decisioni_settimanali(giorni, fini[0])
    membri_di = {g: membri_al(g, fini, membri) for g in dec}
    simboli = sorted(set().union(*membri_di.values()))
    if not finta:
        scarica(simboli + ["SPY"], TIPI["raw"], TIPI["az"], TIPI["asof"])
        _, rett_spy, _ = prepara_titolo("SPY", FINO, TIPI["raw"], TIPI["az"])
    spy_giorni = {d for d in rett_spy.index if giorni[0] <= d <= FINO}
    calendario = {"fonte": fonte, "giorni": len(giorni), "senza lo SPY": len(set(giorni) - spy_giorni),
                  "SPY fuori dal calendario": len(spy_giorni - set(giorni)),
                  "chiusure anticipate": sum(1 for d in giorni if chiusura(d, chiusure).hour != 16)}
    barre, rett, senza = {}, {}, []
    for s in simboli:
        try:
            barre[s], rett[s], _ = prepara_titolo(s, FINO, TIPI["raw"], TIPI["az"])
        except Exception as e:  # noqa: BLE001 — titolo senza prezzi: si conta
            senza.append(f"{s} ({type(e).__name__})")
    n = carica_notizie(finta, fini, membri)
    tempi = indice_notizie(n, simboli)
    conta = {"nell'archivio": len(n), "menzioni di membri": sum(len(x) for x in tempi.values())}
    mai = sorted(set(simboli) - set(tempi))
    del n
    print(f"decisioni {len(dec)}, membri {len(simboli)}, senza prezzi {len(senza)}; notizie {conta}; {calendario}", flush=True)

    pos = {d: i for i, d in enumerate(giorni)}
    rng = np.random.default_rng(57)
    elenchi_s, elenchi_c, sett_s, sett_c, conteggi, cambi_s, cambi_c = {}, {}, [], [], [], [], []
    prima_s, prima_c = set(), set()
    senza_rendimento = senza_prezzi = buchi = 0
    for k, g in enumerate(dec):
        g_dopo = dec[k + 1] if k + 1 < len(dec) else giorni[-1]
        m = membri_di[g]
        sesta = giorni[pos[g] - SEDUTE] if pos[g] >= SEDUTE else None
        r, inizi = {}, {}
        for s in sorted(m):
            if s not in rett:
                senza_prezzi += 1
                continue
            x = rendimento_della_settimana(rett[s], g)
            if x is None:
                senza_rendimento += 1
                continue
            r[s], d0 = x
            inizi[s] = chiusura(d0, chiusure)
            buchi += d0 != sesta
        con = con_notizie(tempi, r, inizi, chiusura(g, chiusure))
        if finta and r:
            r = dict(zip(r, (float(v) for v in rng.permutation(list(r.values())))))
        ls, lc = scelta_senza_notizie(r, m, con), scelta_con_notizie(r, m, con)
        elenchi_s[g], elenchi_c[g] = ls, lc
        conteggi.append((g.year, len(m), len(r), len(r) - len(con), len(con)))
        spy_w = ritorno(rett_spy, g, g_dopo)
        for lista, serie, cambi, prima in ((ls, sett_s, cambi_s, prima_s), (lc, sett_c, cambi_c, prima_c)):
            if not lista:
                continue
            serie.append((g, float(np.mean([ritorno(rett[s], g, g_dopo) for s in lista]) - spy_w)))
            if prima:
                cambi.append(len(set(lista) - prima) / len(lista))
        prima_s, prima_c = set(ls), set(lc)               # dopo una settimana in contanti si ricompra tutto: non si conta
    base_dati = {"decisioni": dec, "simboli": len(simboli), "senza": senza, "senza_prezzi": senza_prezzi,
                 "senza_rendimento": senza_rendimento, "buchi": buchi, "calendario": calendario, "notizie": conta, "mai": mai,
                 "conteggi": conteggi, "sett_s": sett_s, "sett_c": sett_c, "cambi_s": cambi_s, "cambi_c": cambi_c,
                 "saltate_s": [g for g in dec if not elenchi_s[g]], "saltate_c": [g for g in dec if not elenchi_c[g]],
                 "elenchi_s": elenchi_s, "elenchi_c": elenchi_c}
    usati = set().union(*[set(x) for x in elenchi_s.values()])
    if not usati:
        return {**base_dati, "g": None}
    scarti = scarti_misurati(ESITO_SCARTI)

    def simula(elenchi: Mapping[date, list[str]], varianti) -> dict:
        b = {s: barre[s] for s in set().union(*[set(x) for x in elenchi.values()])}
        base = costi_per(sorted(b), scarti, 1)
        return {nome: simula_conto(b, strategia(elenchi), {s: f(base[s]) for s in b}, capitale=CAPITALE, liquida_dopo=LIQUIDA_DOPO)
                for nome, f in varianti}

    def giornalieri(out: dict) -> dict:
        primo = out["costi"].esecuzioni["giorno"].min()
        return {kk: rendimenti(vv.valore[vv.valore.index >= primo]) for kk, vv in out.items()}

    tutte_e_tre = (("costi", lambda x: x), ("costi doppi", lambda x: x.raddoppiati()), ("senza costi", lambda x: Costi()))
    out = simula(elenchi_s, tutte_e_tre)
    accanto = None
    if any(elenchi_c.values()):
        out_c = simula(elenchi_c, (tutte_e_tre[0], tutte_e_tre[2]))
        accanto = {"g": giornalieri(out_c), "out": out_c}
    return {**base_dati, "g": giornalieri(out), "out": out, "accanto": accanto}


# --- i risultati ---------------------------------------------------------------------------------------------------------------------
def media_t(x: np.ndarray) -> str:
    """«media a settimana (t …), settimane positive …» di una serie settimanale, o «nessuna settimana»."""
    if len(x) == 0:
        return "nessuna settimana"
    return f"{x.mean():+.2%} a settimana (t {t_di(x):.2f}), settimane positive {(x > 0).mean():.0%} su {len(x)}"


def per_periodo(serie: list[tuple[date, float]]) -> str:
    """La media e il t prima del 2020 e dal 2020, e la media per anno."""
    x = np.array([v for _, v in serie])
    if len(x) == 0:
        return "nessuna settimana"
    prima20 = np.array([v for d, v in serie if d.year < 2020])
    dopo20 = np.array([v for d, v in serie if d.year >= 2020])
    anni = pd.Series(x, index=[d.year for d, _ in serie]).groupby(level=0).mean()
    return (f"{media_t(x)}; prima del 2020 {media_t(prima20)}, dal 2020 {media_t(dopo20)}. Per anno (media a settimana): "
            + " ".join(f"{y}: {v:+.2%}" for y, v in anni.items()))


def elenco_date(giorni: list[date], massimo: int = 12) -> str:
    if not giorni:
        return ""
    return f" ({', '.join(f'{d}' for d in giorni[:massimo])}{'…' if len(giorni) > massimo else ''})"


def righe_dei_dati(c: dict) -> list[str]:
    """Le righe sui dati, che si scrivono anche se nessuna settimana ha le posizioni."""
    cont = pd.DataFrame(c["conteggi"], columns=["anno", "membri", "con_rendimento", "senza_notizie", "con_notizie"])
    per_anno = cont.groupby("anno").agg(r=("con_rendimento", "mean"), s=("senza_notizie", "mean"), s_min=("senza_notizie", "min"),
                                        n=("con_notizie", "mean"), n_min=("con_notizie", "min"))
    dec, cal, nt = c["decisioni"], c["calendario"], c["notizie"]
    return [
        (f"* Decisioni {len(dec)} ({dec[0]} → {dec[-1]}); membri dell'indice nelle decisioni {c['simboli']}, senza prezzi "
         f"{len(c['senza'])}" + (f" ({', '.join(c['senza'][:10])}{'…' if len(c['senza']) > 10 else ''})" if c["senza"] else "")
         + f"; membri senza prezzi sommati sulle settimane {c['senza_prezzi']}, membri senza il rendimento (senza la barra del giorno o "
         f"con meno di 6 chiusure) sommati sulle settimane {c['senza_rendimento']}; rendimenti con la sesta chiusura diversa dalla sesta "
         f"seduta della borsa (buchi nei prezzi) {c['buchi']}."),
        (f"* **I giorni di borsa**: {cal['fonte']}, {cal['giorni']} giorni, chiusure anticipate {cal['chiusure anticipate']}; giorni "
         f"senza lo SPY {cal['senza lo SPY']}, giorni dello SPY fuori dal calendario {cal['SPY fuori dal calendario']}."),
        ("* **Le notizie**: " + "; ".join(f"{k} {v:,}" for k, v in nt.items())
         + f"; membri mai nominati nell'archivio {len(c['mai'])}"
         + (f" ({', '.join(c['mai'][:15])}{'…' if len(c['mai']) > 15 else ''})" if c["mai"] else "") + "."),
        ("* **Quanti membri senza notizie ogni settimana** (per anno della decisione: media e, fra parentesi, il minimo; poi quelli con "
         "notizie; su quanti membri con il rendimento): "
         + "; ".join(f"{y}: {x.s:.0f} ({x.s_min:.0f}) senza, {x.n:.0f} ({x.n_min:.0f}) con, su {x.r:.0f}" for y, x in per_anno.iterrows())
         + "."),
        (f"* **Settimane senza posizioni** (meno di {MINIMO} membri senza notizie): {len(c['saltate_s'])} su {len(dec)}"
         + elenco_date(c["saltate_s"]) + f"; nella lettura con le notizie (meno di {MINIMO} con notizie): {len(c['saltate_c'])}"
         + elenco_date(c["saltate_c"]) + "."),
    ]


def main(finta: bool = False):
    c = calcola(finta)
    if c["g"] is None:
        testo = ["# Prova 57 — risultati", "",
                 (f"Calcolato da `python -m stock.prove.p057` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
                  f"`P057_rimbalzo_senza_notizie.md` (committate prima). **Nessuna settimana con almeno {MINIMO} membri senza notizie: "
                  "niente da esaminare** (da controllare i simboli dell'archivio delle notizie contro quelli dei membri)."), "",
                 "**Le ambiguità chiuse così**:", "", *AMBIGUITA, "", *righe_dei_dati(c)]
        if not finta:
            RISULTATI.write_text("\n".join(testo) + "\n")
        print("\n".join(testo[-5:]))
        return
    g, r = c["g"], c["out"]["costi"]
    gc = g["costi"]
    a, b = gc.index.min(), gc.index.max()
    xs = np.array([x for _, x in c["sett_s"]])
    if finta:
        cont = pd.DataFrame(c["conteggi"]).iloc[:, 3]
        print(f"PROVA LOCALE con i rendimenti mescolati (non è il risultato): Sharpe {sr(gc):.2f}, senza costi {sr(g['senza costi']):.2f}, "
              f"ordini {len(r.esecuzioni)}, rifiutati {r.rifiutati}, liquidati {len(r.liquidati)}, commissioni {r.commissioni:,.0f}; "
              f"settimane {len(xs)}, saltate {len(c['saltate_s'])} (con le notizie {len(c['saltate_c'])}); senza notizie mediana "
              f"{cont.median():.0f}; senza prezzi {len(c['senza'])}; {c['calendario']['fonte']}")
        return
    spy = comprare_e_tenere("SPY", a, b)
    miscela = carica_serie()["P025_miscela"]
    salva_serie("P057_rimbalzo_senza_notizie", gc)
    comuni = miscela.index.intersection(gc.index)
    salva_serie("P057_miscela", 0.75 * miscela.loc[comuni] + 0.25 * gc.loc[comuni])
    tutte = carica_serie()
    nuova = tutte["P057_miscela"]
    ast = asticella.sharpe_corretto(gc, tutte)
    dal_trimestre = date(a.year, a.month, 1)
    q = [float((1 + gc[(gc.index >= x) & (gc.index < y)]).prod() - 1)
         for x, y in (f["prova"] for f in finestre(date(2016, 1, 1), date(2025, 1, 1), chiuso_dal=date(2025, 1, 1))) if x >= dal_trimestre]
    quota = sum(x > 0 for x in q) / len(q)
    sr_c, sr_2 = sr(gc), sr(g["costi doppi"])
    da_sola = sr_c > sr(spy) and ast["sharpe_corretto"] >= asticella.SOGLIA and sr_2 > 0 and quota >= 0.6
    corr = float(np.corrcoef(miscela.loc[comuni], gc.loc[comuni])[0, 1])
    spy_c = comprare_e_tenere("SPY", comuni.min(), comuni.max())
    t_parte = t_di(gc.to_numpy())
    t_senza = t_di(gc[[not (x.year == 2020 and x.month == 3) for x in gc.index]].to_numpy())
    vinte = campionamento(miscela.loc[comuni], gc.loc[comuni])
    entra = (sr(gc.loc[comuni]) > 0 and sr(g["costi doppi"].reindex(comuni).dropna()) > 0 and corr < 0.3
             and sr(nuova) > sr(miscela.loc[comuni]) and sr(nuova) > sr(spy_c) and t_parte >= 1.3 and t_senza >= 1.3 and vinte >= 0.8)
    anni = (1 + gc).groupby(pd.Index([x.year for x in gc.index])).prod() - 1
    ds, dc = dict(c["sett_s"]), dict(c["sett_c"])
    insieme = sorted(set(ds) & set(dc))
    diff = np.array([ds[d] - dc[d] for d in insieme])
    ma = gc[[in_marzo_aprile_2020(x) for x in gc.index]]
    senza_ma = gc[[not in_marzo_aprile_2020(x) for x in gc.index]]
    ws_ma = np.array([x for d, x in c["sett_s"] if in_marzo_aprile_2020(d)])
    wc_ma = np.array([x for d, x in c["sett_c"] if in_marzo_aprile_2020(d)])
    costo_tutto = float(c["out"]["senza costi"].valore.iloc[-1] - c["out"]["costi"].valore.iloc[-1])
    acc = c["accanto"]
    if acc is not None:
        gac = acc["g"]["costi"]
        riga_accanto = (f"* **La stessa regola con le notizie** (simulata, da leggere): Sharpe con i costi {sr(gac):.2f}, senza costi "
                        f"{sr(acc['g']['senza costi']):.2f}; guadagno totale con i costi {tot(gac):+.1%}, senza costi "
                        f"{tot(acc['g']['senza costi']):+.1%}; perdita massima {dd(gac):.1%}; dal {gac.index.min()} al {gac.index.max()}.")
    else:
        riga_accanto = f"* **La stessa regola con le notizie**: nessuna settimana con almeno {MINIMO} membri con notizie."
    cs, cc = np.array(c["cambi_s"]), np.array(c["cambi_c"])
    testo = ["# Prova 57 — risultati", "",
             (f"Calcolato da `python -m stock.prove.p057` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
              f"`P057_rimbalzo_senza_notizie.md` (committate prima). Dal {a} al {b}. Nel conto dell'asticella: {len(tutte)} serie."), "",
             "**Le ambiguità chiuse così** (la lettura più letterale delle regole, scritta prima di vedere il risultato):", "",
             *AMBIGUITA, "",
             *righe_dei_dati(c),
             f"* **I 20 senza notizie, la settimana dopo, meno lo SPY, prima dei costi: {per_periodo(c['sett_s'])}**.",
             (f"* **I 20 con notizie, la settimana dopo, meno lo SPY, prima dei costi** (lo studio dice: continuano a scendere): "
              f"{per_periodo(c['sett_c'])}."),
             f"* **Senza notizie meno con notizie**, nelle settimane con le due scelte: {media_t(diff)}.",
             riga_accanto,
             (f"* **Quanto cambia il portafoglio**: ogni settimana cambia in media il {(cs.mean() if len(cs) else float('nan')):.0%} dei 20 "
              f"senza notizie (con le notizie il {(cc.mean() if len(cc) else float('nan')):.0%})."),
             (f"* **I costi pagati**: ordini {len(r.esecuzioni)}, senza barra {r.senza_barra}, liquidati {len(r.liquidati)}, rifiutati "
              f"{r.rifiutati}; commissioni {r.commissioni:,.0f} dollari, scarto e slittamento {r.costo_scarto:,.0f}; in tutto il conto "
              f"finisce {costo_tutto:,.0f} dollari sotto quello senza costi (capitale {CAPITALE:,.0f})."),
             (f"* **Marzo-aprile 2020 a parte**: la strategia con i costi {tot(ma):+.1%} in quei due mesi; la settimana dopo meno lo SPY "
              f"senza notizie {media_t(ws_ma)}, con notizie {media_t(wc_ma)}; lo Sharpe con i costi senza quei due mesi "
              f"{sr(senza_ma):.2f}."), "",
             "| | La strategia | Tenere lo SPY |", "|---|---|---|",
             (f"| Guadagno totale senza costi / con i costi / costi doppi | {tot(g['senza costi']):+.1%} / {tot(gc):+.1%} / "
              f"{tot(g['costi doppi']):+.1%} | {tot(spy):+.1%} |"),
             f"| **1.** Sharpe annuo con i costi | **{sr_c:.2f}** (senza costi {sr(g['senza costi']):.2f}) | {sr(spy):.2f} |",
             (f"| **2.** Sharpe corretto (soglia {asticella.SOGLIA:.2f}) | {ast['sharpe_corretto']:.2f} (lo Sharpe annuo del migliore fra "
              f"prove senza vantaggio {ast['soglia_giornaliera'] * np.sqrt(252):.2f}; gruppi {ast['gruppi']}, di cui "
              f"{ast['gruppi_perdenti']} perdenti fuori dalla varianza; con tutti i gruppi nella varianza {ast['sharpe_corretto_tutti']:.2f}; "
              f"t dello Sharpe {ast['t_sharpe']:.2f}) | — |"),
             f"| **3.** Sharpe con i costi doppi (> 0) | {sr_2:.2f} | — |",
             f"| **4.** Trimestri in guadagno (60%) | {sum(x > 0 for x in q)} su {len(q)} ({quota:.0%}) | — |",
             f"| Perdita massima dal picco | {dd(gc):.1%} | {dd(spy):.1%} |",
             f"| Anno per anno | {' '.join(f'{y}: {x:+.1%}' for y, x in anni.items())} | — |",
             f"| **Esito da sola** | **{'passa la ricerca' if da_sola else 'bocciata'}** | |", "",
             (f"**Per entrare nella miscela** (giorni in comune dal {comuni.min()} al {comuni.max()}): Sharpe della parte "
              f"{sr(gc.loc[comuni]):.2f}, con i costi doppi {sr(g['costi doppi'].reindex(comuni).dropna()):.2f}; correlazione con la "
              f"miscela {corr:.2f} (soglia 0,3); miscela nuova {sr(nuova):.2f} contro {sr(miscela.loc[comuni]):.2f} della miscela e "
              f"{sr(spy_c):.2f} del tenere lo SPY; **t dello Sharpe della parte {t_parte:.2f}, senza marzo 2020 {t_senza:.2f} (soglia 1,3 "
              f"tutti e due)**; **miscela nuova più alta nel {vinte:.0%} dei campionamenti (soglia 80%)**. **Esito: "
              f"{'entra nella miscela (prima il revisore)' if entra else 'non entra'}**"), "",
             ("Se passa uno dei due esami: revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) una volta: la "
              "famiglia «rimbalzo» (prove 3 e 11) non l'ha mai usato. Nel conto: 2 prove (la strategia e la miscela).")]
    RISULTATI.write_text("\n".join(testo) + "\n")
    print("\n".join(testo[-14:]))


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)
