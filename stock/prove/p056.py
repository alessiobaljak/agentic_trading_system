"""Prova 56 — le aziende legate dalle notizie nell'S&P 500: comprate le 50 i cui collegati (nominati insieme nelle notizie dei 12 mesi
prima) sono saliti di più nel mese, vendute allo scoperto le 50 i cui collegati sono scesi di più, ogni fine mese (idea I63; Ali e
Hirshleifer 2020, Scherbina e Schlusche 2016).

    python -m stock.prove.p056            # servono le chiavi di Alpaca e l'archivio delle notizie: gira su GitHub (azioni-ricerca)
    python -m stock.prove.p056 --finta    # prova del programma in locale, con il segnale mescolato a caso (non è il risultato)

Regole: `P056_aziende_legate.md` (scritte e committate prima del calcolo). Le notizie: l'archivio di Alpaca (`stock/dati/notizie.py`),
solo la data di creazione e i simboli (il testo non serve e non si stampa); la composizione dell'indice: `dati/P028_membri.csv.gz`. La
forma è quella delle prove 41 e 55. I collegamenti si contano una volta per ogni mese (fra due chiusure di fine mese) e la finestra dei
12 mesi è la somma dei suoi 12 mesi.
"""
from __future__ import annotations

import sys
from collections.abc import Iterable, Mapping
from dataclasses import replace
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
from stock.prove.p031 import (
    LEVA_PER_IL_CAMBIO,
    LIQUIDA_DOPO,
    PRESTITO,
    scegli,
    strategia,
)
from stock.prove.p032 import campionamento, t_di
from stock.prove.p035 import dd, sr, tot
from stock.prove.p055 import arrotondamento, giro, pesi_voluti
from stock.simulatore import asticella
from stock.simulatore.costi import Costi
from stock.simulatore.finestre import finestre
from stock.simulatore.portafoglio import simula_conto

FINO = date(2024, 12, 31)
PRIMA_DECISIONE = date(2016, 12, 1)       # la prima decisione è la fine di dicembre 2016: si tiene da gennaio 2017
MESI = 12                                 # la finestra dei collegamenti: le notizie dei 12 mesi prima della decisione
SIMBOLI_MASSIMI = 5                       # una notizia con più di 5 simboli è un elenco, non un legame
COLLEGATI_MINIMI = 3                      # il segnale solo per chi ha almeno 3 collegati
NY = ZoneInfo("America/New_York")
INIZIO = datetime(2015, 12, 31, 16, tzinfo=NY)    # la chiusura prima del primo fine mese del file dei membri (gennaio 2016)
TIPI = {"raw": "1Day_allora", "az": "azioni_allora", "asof": "-"}
ESITO_SCARTI = QUI.parent / "dati" / "ESITO_CONTROLLI_UNIVERSO.md"
RISULTATI = QUI / "P056_risultati.md"
AMBIGUITA = [
    ("* **«Nei 12 mesi prima della decisione»**: le notizie create dopo la chiusura (16:00 di New York) dell'ultimo giorno di borsa dello "
    "stesso mese dell'anno prima e fino alla chiusura del giorno della decisione compresa: i 12 tratti fra due chiusure di fine mese, come "
    "i periodi della prova 28 (per la decisione di fine dicembre 2016 il tratto parte dalla chiusura del 31 dicembre 2015, il giorno prima "
    "dell'archivio). Una notizia creata dopo la chiusura della decisione non si guarda mai."),
    ("* **«Al massimo 5 simboli»**: si contano i simboli distinti della notizia, tutti (anche quelli che non sono membri, i fondi, le "
    "valute), prima di tenere solo i membri: una notizia con 6 simboli non collega nessuno anche se due soli sono membri; una notizia con un "
    "solo simbolo non collega nessuno."),
    ("* **«Membri quel giorno»**: i membri dell'indice al giorno della decisione (`P028_membri.csv.gz`), con il simbolo scritto come "
    "nell'archivio delle notizie (lo stesso confronto diretto delle prove 46, 51 e 53). Chi alla decisione non è membro non collega, anche "
    "se lo era quando la notizia è uscita."),
    ("* **«Il peso»**: il numero di notizie della finestra (con al massimo 5 simboli) che nominano tutti e due; i collegati di un membro sono "
    "gli altri membri con peso almeno 1. Il titolo stesso non è mai fra i suoi collegati."),
    ("* **«Il rendimento del mese»** di un collegato: dalla chiusura dell'ultimo giorno di borsa del mese prima a quella del giorno della "
    "decisione, sui prezzi rettificati (la funzione `ritorno` delle prove 28-55). Un collegato senza il prezzo a una delle due chiusure non "
    "ha il rendimento: non entra né nella media né nel conto dei 3 (la media pesata è sempre di almeno 3 rendimenti)."),
    ("* **I membri senza il prezzo** del giorno della decisione restano fuori dalla scelta (non si possono comprare), come nelle prove 39, 41 "
    "e 55, e si contano; per essere scelto un titolo non ha bisogno del proprio rendimento del mese."),
    ("* **«Il 20% più alto, al massimo 50»**: il numero per parte è il 20% dei titoli con il segnale, arrotondato per difetto, al massimo 50 "
    "(la funzione `scegli` delle prove 31, 39 e 41): da 100 a 249 titoli con il segnale, meno di 50 per parte."),
    "* **«Quel mese niente»**: alla decisione si chiude tutto e il mese si passa in contanti, come gli elenchi vuoti delle prove 31-55.",
    ("* **L'esecuzione**: la decisione alla chiusura, gli ordini all'apertura del giorno di borsa dopo (il simulatore delle prove 31-55); "
    "«comprati meno venduti» si misura da chiusura a chiusura, come nelle prove 39, 41 e 55. La serie della strategia comincia dal primo "
    "ordine; i mesi senza posizioni dopo contano come contanti."),
    ("* **La lettura «il momento del titolo»**: gli stessi titoli che hanno il segnale dei collegati, con il proprio rendimento del mese al "
    "posto di quello dei collegati (chi non ha il proprio rendimento resta fuori), e la stessa scelta (20%, al massimo 50, almeno 100)."),
    ("* **I trimestri**: si contano i trimestri di calendario che cominciano dal primo giorno del mese del primo ordine in poi, fino al "
    "dicembre 2024 (come la prova 55: la condizione delle prove prima, inizio del trimestre non prima del primo giorno della serie, avrebbe "
    "tolto il primo trimestre per i giorni senza borsa a inizio mese); se il primo ordine cade a metà di un trimestre, quel trimestre non "
    "conta."),
    ("* **La soglia dello Sharpe corretto** è 0,80, con i gruppi che perdono di sicuro fuori dalla varianza (`METODO.md`, sezione 1); "
    "accanto il valore con tutti i gruppi nella varianza."),
]


# --- i collegamenti, il segnale e la scelta (senza rete) ----------------------------------------------------------------------------
def chiusura(g: date) -> datetime:
    """L'istante della decisione: la chiusura delle 16:00 di New York del giorno `g`."""
    return datetime(g.year, g.month, g.day, 16, tzinfo=NY)


def confini_di(fini: list[date], inizio: datetime = INIZIO) -> list[datetime]:
    """Gli istanti che separano i tratti mensili: `inizio` e poi la chiusura di ogni fine mese. Il tratto `j` va dalla chiusura prima
    (esclusa) alla chiusura di `fini[j]` (compresa)."""
    return [inizio] + [chiusura(g) for g in fini]


def tratti(creata: pd.Series, confini: list[datetime]) -> np.ndarray:
    """Il tratto di ogni notizia: `j` se creata in (confini[j], confini[j + 1]], −1 se prima del primo confine o dopo l'ultimo."""
    c = pd.DatetimeIndex([pd.Timestamp(x).tz_convert("UTC") for x in confini]).as_unit("ns").asi8
    t = pd.DatetimeIndex(creata).tz_convert("UTC").as_unit("ns").asi8
    j = np.searchsorted(c, t, side="left") - 1
    j[(j < 0) | (j >= len(c) - 1)] = -1
    return j


def coppie_per_tratto(notizie: pd.DataFrame, confini: list[datetime], universo: Iterable[str] | None = None,
                      massimo: int = SIMBOLI_MASSIMI) -> tuple[pd.DataFrame, dict[str, int]]:
    """Per ogni tratto mensile e ogni coppia di simboli (a < b), quante notizie del tratto con al massimo `massimo` simboli distinti
    (contati tutti, anche quelli che non sono membri) li nominano insieme. Con `universo` le coppie si tengono solo fra i suoi simboli
    (i membri del giorno si guardano dopo, alla decisione: l'universo deve contenerli tutti). Colonne: tratto, a, b, n. Restituisce
    anche i conteggi delle notizie."""
    simboli = notizie["simboli"].map(lambda x: tuple(sorted(set(x))))
    quanti = simboli.map(len).to_numpy()
    tr = tratti(notizie["creata"], confini)
    dentro = tr >= 0
    conta = {"nei tratti": int(dentro.sum()), "con 0 o 1 simbolo": int((dentro & (quanti < 2)).sum()),
             f"con 2-{massimo} simboli": int((dentro & (quanti >= 2) & (quanti <= massimo)).sum()),
             f"con più di {massimo} simboli": int((dentro & (quanti > massimo)).sum())}
    tieni = dentro & (quanti >= 2) & (quanti <= massimo)
    df = pd.DataFrame({"id": np.flatnonzero(tieni), "tratto": tr[tieni], "s": simboli[tieni].to_numpy()}).explode("s")
    if universo is not None:
        df = df[df["s"].isin(set(universo))]
    df = df.astype({"s": str})
    m = df.merge(df, on=["id", "tratto"], suffixes=("_a", "_b"))
    m = m[m["s_a"] < m["s_b"]]
    conta["con almeno 2 simboli dell'universo"] = int(m["id"].nunique())
    out = (m.groupby(["tratto", "s_a", "s_b"]).size().rename("n").reset_index()
           .rename(columns={"s_a": "a", "s_b": "b"}).astype({"tratto": int, "n": int}))
    return out, conta


def collegamenti(coppie: pd.DataFrame, k: int, membri: Iterable[str], mesi: int = MESI) -> dict[str, dict[str, int]]:
    """I collegamenti alla decisione del fine mese `k` (indice in `fini`): le coppie dei tratti da `k − mesi + 1` a `k` (le notizie
    create dopo la chiusura di 12 fine mese prima e fino alla chiusura della decisione compresa), sommate, solo fra i `membri` di quel
    giorno. Simbolo → {collegato: notizie in comune}, simmetrico."""
    m = set(membri)
    x = coppie[(coppie["tratto"] > k - mesi) & (coppie["tratto"] <= k)]
    x = x[x["a"].isin(m) & x["b"].isin(m) & (x["a"] != x["b"])]
    w = x.groupby(["a", "b"])["n"].sum()
    out: dict[str, dict[str, int]] = {}
    for (a, b), n in w.items():
        if n > 0:
            out.setdefault(a, {})[b] = int(n)
            out.setdefault(b, {})[a] = int(n)
    return out


def segnale(collegati: Mapping[str, Mapping[str, int]], rendimenti_mese: Mapping[str, float], titoli: Iterable[str],
            minimo: int = COLLEGATI_MINIMI) -> tuple[dict[str, float], dict[str, int]]:
    """Per ogni titolo con almeno `minimo` collegati che hanno il rendimento del mese, la media del rendimento dei collegati pesata con
    le notizie in comune; il rendimento del titolo stesso non entra. Restituisce anche, per ogni titolo, quanti collegati con il
    rendimento ha (anche 0)."""
    valori, quanti = {}, {}
    for s in sorted(set(titoli)):
        c = sorted((j, w) for j, w in collegati.get(s, {}).items() if j != s and w > 0 and j in rendimenti_mese
                   and np.isfinite(rendimenti_mese[j]))
        quanti[s] = len(c)
        if len(c) >= minimo:
            valori[s] = float(sum(w * rendimenti_mese[j] for j, w in c) / sum(w for _, w in c))
    return valori, quanti


def scelta(valori: Mapping[str, float]) -> tuple[list[str], list[str]]:
    """Il 20% con il segnale più alto (comprati) e il 20% più basso (venduti), al massimo 50 ciascuno, a pari valore in ordine
    alfabetico; con meno di 100 titoli con il segnale, niente (la funzione `scegli` delle prove 31, 39 e 41)."""
    return scegli(dict(valori))


# --- i dati --------------------------------------------------------------------------------------------------------------------------
def carica_notizie(finta: bool = False, fini: list[date] | None = None, membri: Mapping[date, set[str]] | None = None) -> pd.DataFrame:
    """Le notizie dell'archivio 2016-2024, solo la data di creazione (UTC) e i simboli (meno memoria che con il testo). Con `finta` e
    senza l'archivio, notizie inventate fra i membri."""
    from stock.dati import notizie
    if notizie.mancanti(2016, 2024):
        if finta:
            return notizie_finte(fini or [], membri or {})
        raise SystemExit(f"mancano {len(notizie.mancanti(2016, 2024))} mesi di notizie: prima `python -m stock.prove.p028b`")
    pezzi = []
    for a, m in notizie.mesi(2016, 2024):
        df = pd.read_csv(notizie._file(a, m), usecols=["creata", "simboli"], dtype=str, keep_default_na=False)
        pezzi.append(pd.DataFrame({"creata": pd.to_datetime(df["creata"], utc=True, format="ISO8601"),
                                   "simboli": df["simboli"].str.split()}))
    return pd.concat(pezzi, ignore_index=True)


def notizie_finte(fini: list[date], membri: Mapping[date, set[str]]) -> pd.DataFrame:
    """Solo per la prova locale: ogni mese 400 notizie da 1 a 7 simboli presi a caso fra i membri."""
    rng = np.random.default_rng(56)
    righe = []
    for g in fini:
        m = sorted(membri[g])
        for _ in range(400):
            righe.append((datetime(g.year, g.month, int(rng.integers(1, 26)), 15, tzinfo=UTC),
                          [str(x) for x in rng.choice(m, size=int(rng.integers(1, 8)), replace=False)]))
    return pd.DataFrame(righe, columns=["creata", "simboli"]).assign(creata=lambda d: pd.to_datetime(d["creata"], utc=True))


def rendimento_del_mese(rett: pd.Series, g0: date, g1: date) -> float | None:
    """Da chiusura a chiusura (`ritorno` delle prove 28-55), solo se ci sono le due chiusure."""
    if g0 not in rett.index or g1 not in rett.index:
        return None
    return ritorno(rett, g0, g1)


def calcola(finta: bool = False) -> dict:
    fini, membri = fine_mese()
    decisioni = [k for k, g in enumerate(fini) if PRIMA_DECISIONE <= g and 0 < k and k + 1 < len(fini)]
    simboli = sorted(set().union(*[membri[fini[k]] for k in decisioni]))
    n = carica_notizie(finta, fini, membri)
    coppie, conta = coppie_per_tratto(n, confini_di(fini), simboli)
    conta = {"nell'archivio": len(n), **conta}
    del n
    print(f"notizie {conta}; coppie (tratto, a, b) {len(coppie)}", flush=True)
    if finta:
        TIPI.update(raw="1Day_raw", az="azioni", asof=None)
    else:
        scarica(["SPY", "QQQ"])
        scarica(simboli + ["SPY"], TIPI["raw"], TIPI["az"], TIPI["asof"])
    barre, rett, senza = {}, {}, []
    for s in simboli:
        try:
            barre[s], rett[s], _ = prepara_titolo(s, FINO, TIPI["raw"], TIPI["az"])
        except Exception as e:  # noqa: BLE001 — titolo senza prezzi: si conta
            senza.append(f"{s} ({type(e).__name__})")
    rng = np.random.default_rng(56)
    elenchi, mesi, mesi_propri, cambi, giri, conteggi, saltati = {}, [], [], [], [], [], []
    prima, pesi_prima = (set(), set()), {}
    senza_prezzo = 0
    for k in decisioni:
        g, g_prima, g_dopo = fini[k], fini[k - 1], fini[k + 1]
        con_prezzo = [s for s in sorted(membri[g]) if s in rett and g in rett[s].index]
        senza_prezzo += len(membri[g]) - len(con_prezzo)
        r_mese = {s: x for s in con_prezzo if (x := rendimento_del_mese(rett[s], g_prima, g)) is not None}
        legami = collegamenti(coppie, k, membri[g])
        valori, quanti = segnale(legami, r_mese, con_prezzo)
        propri = {s: r_mese[s] for s in valori if s in r_mese}
        if finta and valori:
            chiavi = list(valori)
            valori = dict(zip(chiavi, (float(x) for x in rng.permutation(list(valori.values())))))
        q = list(quanti.values())
        conteggi.append((g.year, len(con_prezzo), len(valori), float(np.median(q)) if q else float("nan"),
                         float(np.median([quanti[s] for s in valori])) if valori else float("nan"),
                         sum(1 for x in q if x > 0)))
        alti, bassi = scelta(valori)
        elenchi[g] = (alti, bassi)
        pesi = pesi_voluti(alti, bassi)
        giri.append((g_dopo, giro(pesi_prima, pesi)))
        pesi_prima = pesi
        pa, pb = scelta(propri)
        if pa:
            mesi_propri.append((g_dopo, float(np.mean([ritorno(rett[s], g, g_dopo) for s in pa])
                                              - np.mean([ritorno(rett[s], g, g_dopo) for s in pb]))))
        if not alti:
            saltati.append(g_dopo)
            continue
        ra = [ritorno(rett[s], g, g_dopo) for s in alti]
        rb = [ritorno(rett[s], g, g_dopo) for s in bassi]
        mesi.append((g_dopo, float(np.mean(ra) - np.mean(rb))))
        if prima[0]:
            cambi.append((len(set(alti) - prima[0]) / len(alti), len(set(bassi) - prima[1]) / len(bassi)))
        prima = (set(alti), set(bassi))
    base_dati = {"mesi": mesi, "mesi_propri": mesi_propri, "cambi": cambi, "giri": giri, "conteggi": conteggi, "saltati": saltati,
                 "senza_prezzo": senza_prezzo, "senza": senza, "simboli": len(simboli), "decisioni": len(decisioni), "notizie": conta}
    usati = set().union(*[set(a) | set(b) for a, b in elenchi.values()])
    if not usati:
        return {**base_dati, "g": None}
    b = {s: barre[s] for s in usati}
    base = costi_per(sorted(b), scarti_misurati(ESITO_SCARTI), 1)
    base = {s: replace(cc, prestito_annuo=PRESTITO) for s, cc in base.items()}
    varianti = (("costi", lambda x: x), ("costi doppi", lambda x: x.raddoppiati()), ("senza costi", lambda x: Costi()))
    out = {nome: simula_conto(b, strategia(elenchi), {s: f(base[s]) for s in b}, capitale=CAPITALE, liquida_dopo=LIQUIDA_DOPO,
                              leva_massima=LEVA_PER_IL_CAMBIO) for nome, f in varianti}
    primo = out["costi"].esecuzioni["giorno"].min()
    gg = {kk: rendimenti(vv.valore[vv.valore.index >= primo]) for kk, vv in out.items()}
    return {**base_dati, "g": gg, "out": out, "arrotondamento": arrotondamento(elenchi, b, out["costi"].valore)}


# --- i risultati ---------------------------------------------------------------------------------------------------------------------
def media_t(x: np.ndarray) -> str:
    """«media al mese (t …), mesi positivi …» di una serie mensile, o «nessun mese»."""
    if len(x) == 0:
        return "nessun mese"
    return f"{x.mean():+.2%} al mese (t {t_di(x):.2f}), mesi positivi {(x > 0).mean():.0%} su {len(x)}"


def mediana(x: pd.Series) -> str:
    """La mediana dei valori che ci sono, senza decimali, o «—» se non ce n'è nessuno."""
    x = x.dropna()
    return f"{x.median():.0f}" if len(x) else "—"


def in_marzo_aprile_2020(d: date) -> bool:
    return d.year == 2020 and d.month in (3, 4)


def righe_dei_dati(c: dict) -> list[str]:
    """Le righe sui dati, che si scrivono anche se nessun mese ha le posizioni."""
    cont = pd.DataFrame(c["conteggi"], columns=["anno", "con_prezzo", "con_segnale", "coll_tutti", "coll_segnale", "con_un_collegato"])
    per_anno = cont.groupby("anno")[["con_prezzo", "con_segnale", "con_un_collegato"]].mean()
    nt = c["notizie"]
    return [
        f"* Decisioni {c['decisioni']} (fine dicembre 2016 → fine novembre 2024); membri dell'indice nelle decisioni {c['simboli']}, "
        f"senza prezzi {len(c['senza'])}; membri senza il prezzo del giorno, sommati sui mesi, {c['senza_prezzo']}. Mesi senza "
        f"posizioni (meno di 100 titoli con il segnale): {len(c['saltati'])}"
        + (f" ({', '.join(f'{d:%Y-%m}' for d in c['saltati'][:24])}{'…' if len(c['saltati']) > 24 else ''})" if c["saltati"] else "")
        + ".",
        "* **Le notizie**: " + "; ".join(f"{k} {v:,}" for k, v in nt.items()) + ".",
        "* **Quanti membri hanno almeno 3 collegati** (media per anno della decisione, sui membri con il prezzo; fra parentesi quanti ne hanno "
        "almeno uno): " + "; ".join(f"{y}: {x.con_segnale:.0f} su {x.con_prezzo:.0f} ({x.con_un_collegato:.0f})"
                                    for y, x in per_anno.iterrows()) + ".",
        (f"* **Il numero mediano di collegati** (con il rendimento del mese): {mediana(cont['coll_tutti'])} fra tutti i membri con il "
         f"prezzo, {mediana(cont['coll_segnale'])} fra quelli con il segnale (mediana delle mediane mensili)."),
    ]


def main(finta: bool = False):
    c = calcola(finta)
    if c["g"] is None:
        testo = ["# Prova 56 — risultati", "",
                 (f"Calcolato da `python -m stock.prove.p056` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
                 "`P056_aziende_legate.md` (committate prima). **Nessun mese con almeno 100 titoli con il segnale: niente da esaminare** "
                 "(da controllare i simboli dell'archivio delle notizie contro quelli dei membri)."), "",
                 "**Le ambiguità chiuse così**:", "", *AMBIGUITA, "", *righe_dei_dati(c)]
        if not finta:
            RISULTATI.write_text("\n".join(testo) + "\n")
        print("\n".join(testo[-6:]))
        return
    g, r = c["g"], c["out"]["costi"]
    gc = g["costi"]
    a, b = gc.index.min(), gc.index.max()
    ls = np.array([x for _, x in c["mesi"]])
    lp = np.array([x for _, x in c["mesi_propri"]])
    cambi = np.array(c["cambi"]) if c["cambi"] else np.full((1, 2), np.nan)
    arr = c["arrotondamento"]
    if finta:
        cont = pd.DataFrame(c["conteggi"]).iloc[:, 2]
        print(f"PROVA LOCALE con il segnale mescolato (non è il risultato): Sharpe {sr(gc):.2f}, senza costi {sr(g['senza costi']):.2f}, "
              f"ordini {len(r.esecuzioni)}, rifiutati {r.rifiutati}, liquidati {len(r.liquidati)}, commissioni {r.commissioni:,.0f}; "
              f"mesi {len(ls)}, saltati {len(c['saltati'])}; con il segnale mediana {cont.median():.0f}; senza prezzi {len(c['senza'])}")
        return
    spy = comprare_e_tenere("SPY", a, b)
    miscela = carica_serie()["P025_miscela"]
    salva_serie("P056_aziende_legate", gc)
    comuni = miscela.index.intersection(gc.index)
    salva_serie("P056_miscela", 0.75 * miscela.loc[comuni] + 0.25 * gc.loc[comuni])
    tutte = carica_serie()
    nuova = tutte["P056_miscela"]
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
    ls_anni = pd.Series(ls, index=[d.year for d, _ in c["mesi"]]).groupby(level=0).mean()
    prima20 = np.array([x for d, x in c["mesi"] if d.year < 2020])
    dopo20 = np.array([x for d, x in c["mesi"] if d.year >= 2020])
    comuni_ls = sorted({d for d, _ in c["mesi"]} & {d for d, _ in c["mesi_propri"]})
    corr_ls = (float(np.corrcoef([dict(c["mesi"])[d] for d in comuni_ls], [dict(c["mesi_propri"])[d] for d in comuni_ls])[0, 1])
               if len(comuni_ls) > 2 else float("nan"))
    ma = gc[[in_marzo_aprile_2020(x) for x in gc.index]]
    senza_ma = gc[[not in_marzo_aprile_2020(x) for x in gc.index]]
    ls_ma = [(d, x) for d, x in c["mesi"] if in_marzo_aprile_2020(d)]
    giri = np.array([x for _, x in c["giri"]])
    costo_tutto = float(c["out"]["senza costi"].valore.iloc[-1] - c["out"]["costi"].valore.iloc[-1])
    testo = ["# Prova 56 — risultati", "",
             (f"Calcolato da `python -m stock.prove.p056` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
             f"`P056_aziende_legate.md` (committate prima). Dal {a} al {b}. Nel conto dell'asticella: {len(tutte)} serie."), "",
             "**Le ambiguità chiuse così** (la lettura più letterale delle regole, scritta prima di vedere il risultato):", "",
             *AMBIGUITA, "",
             *righe_dei_dati(c),
             f"* **Comprati meno venduti, il mese dopo, prima dei costi: {media_t(ls)}**; prima del 2020 {media_t(prima20)}, dal 2020 "
             f"{media_t(dopo20)}. Per anno (media al mese): " + " ".join(f"{y}: {x:+.2%}" for y, x in ls_anni.items()) + ".",
             (f"* **Lo stesso con il rendimento del titolo stesso** nel mese prima al posto di quello dei collegati (il momento del titolo): "
             f"{media_t(lp)}; correlazione fra le due serie mensili {corr_ls:.2f}."),
             (f"* **Quanto cambia il portafoglio**: ogni mese cambia il {np.nanmean(cambi[:, 0]):.0%} dei comprati e il "
             f"{np.nanmean(cambi[:, 1]):.0%} dei venduti; la parte del conto che passa di mano (somma dei cambi di peso) "
             f"{giri.mean():.0%} al mese in media."),
             (f"* **I costi pagati**: ordini {len(r.esecuzioni)}, liquidati {len(r.liquidati)}, rifiutati {r.rifiutati}; commissioni "
             f"{r.commissioni:,.0f} dollari, scarto e slittamento {r.costo_scarto:,.0f}; in tutto, con il prestito dei venduti, il conto "
             f"finisce {costo_tutto:,.0f} dollari sotto quello senza costi (capitale {CAPITALE:,.0f})."),
             (f"* **Le azioni intere** (da leggere): ogni mese restano a zero azioni in mediana {np.nanmedian(arr[:, 0]):.0f} comprati e "
             f"{np.nanmedian(arr[:, 2]):.0f} venduti (al massimo {np.nanmax(arr[:, 0]):.0f} e {np.nanmax(arr[:, 2]):.0f}); il peso vero "
             f"mediano è {np.nanmedian(arr[:, 1]):.1%} nei comprati e {np.nanmedian(arr[:, 3]):.1%} nei venduti (voluto 49%)."),
             f"* **Marzo-aprile 2020 a parte**: la strategia con i costi {tot(ma):+.1%} in quei due mesi; comprati meno venduti "
             + (", ".join(f"{d:%Y-%m} {x:+.2%}" for d, x in ls_ma) if ls_ma else "nessun mese con le posizioni")
             + f"; lo Sharpe con i costi senza quei due mesi {sr(senza_ma):.2f}.", "",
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
             ("Se passa uno dei due esami: revisore separato, poi la misura a tavolino sui giorni in avanti dal 1° ottobre 2026 (il periodo "
              "chiuso la famiglia «notizie» l'ha già usato, prova 29). Nel conto: 2 prove (la strategia e la miscela).")]
    RISULTATI.write_text("\n".join(testo) + "\n")
    print("\n".join(testo[-14:]))


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)
