"""Prova 72 — il prezzo contro il VWAP sulle candele da 5 minuti (Zarattini e Aziz, «Volume Weighted Average Price (VWAP): The Holy Grail
for Day Trading Systems», SSRN 4631351, 2023: la scala più lunga che lo studio stesso propone), su QQQ e sullo SPY
(`P072_vwap_5_minuti.md`, regole scritte e committate prima del calcolo).

    python -m stock.prove.p072            # DTB3 di FRED, calendario e barre di Alpaca: gira su GitHub (azioni-ricerca, prova=p072)
    python -m stock.prove.p072 --finta    # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)

È la prova 71 (`p071.py`) con le candele da 5 minuti al posto di 1: dalla 71 l'ingresso, il giro, l'asta di chiusura, il conto con i
costi e lo scarto misurato, i contanti al tasso, i controlli dei dati completi e del periodo chiuso, la misura «sopra contro sotto» e le
letture; dalla prova 68 (`p068.py`) le candele dai minuti della seduta (qui a blocchi da 5 minuti), l'esame da sola e quello della
miscela, gli archivi delle barre al minuto del 2016-2024 (già scaricati: un lancio dopo la 68 e la 71 non riscarica niente); dalla 68b
(`p068b.py`) il VWAP su (massimo + minimo + chiusura)/3. Tutti i prezzi restano fuori dal repository: nel repository vanno solo i
risultati e i rendimenti di ogni giorno.
"""
from __future__ import annotations

import contextlib
import functools
import sys
from collections import Counter
from collections.abc import Callable, Iterator, Mapping, Sequence
from datetime import UTC, date, datetime, time

import numpy as np
import pandas as pd

from stock.prove import p068, p068b, p071
from stock.prove.p001 import MEZZO_SCARTO, PB, QUI, carica_serie, salva_serie
from stock.prove.p035 import sr, tot
from stock.prove.p059 import esito, sui_giorni
from stock.prove.p063 import correlazione, riga_miscela
from stock.simulatore import confronti

NY = p071.NY
SIMBOLI = p071.SIMBOLI
PREFISSO = "P072_"
MINUTI = 5                                   # le candele da 5 minuti (la prova 71: 1; la prova 68: 3)
DATI_DAL, FINO = p071.DATI_DAL, p071.FINO    # il 2016-2024
DECIDE_DAL = p071.DECIDE_DAL                 # 1° febbraio 2016
CHIUSO_DAL = p071.CHIUSO_DAL                 # il periodo chiuso (2025 - settembre 2026): non si chiede e non si usa
COLONNE_MINUTI = p071.COLONNE_MINUTI
MOTIVI, EVENTI = p071.MOTIVI, p071.EVENTI
CANDELE_GIORNO, CANDELE_ANTICIPATA = 78, 42  # 390 / 5 e 210 / 5
CORRELAZIONE_CON = ("P068_", "P071_")        # vedi AMBIGUITA: le serie delle prove 68 e 71 (senza le miscele; non le P068b_)
RISULTATI = QUI / "P072_risultati.md"

# Gli stessi numeri della prova 71, come sono scritti in `P071_risultati.md` (calcolati il 2026-12-07 alle 03:08 UTC; righe «Le
# operazioni», «Il guadagno di un'operazione prima dei costi» e «Comprate contro vendute» di P071_QQQ e P071_SPY): solo per controllo,
# accanto a quelli ricalcolati qui (vedi AMBIGUITA).
P071_SCRITTI = {
    "QQQ": {"giri_al_giorno": "15.6", "operazioni": "37195", "vincenti": "17%", "pb": "+0.65", "t": "4.72", "t_giorno": "13.06",
            "comprate": "+0.82", "vendute": "+0.48", "minuti": "23"},
    "SPY": {"giri_al_giorno": "16.9", "operazioni": "40156", "vincenti": "16%", "pb": "+0.20", "t": "2.03", "t_giorno": "12.67",
            "comprate": "+0.30", "vendute": "+0.09", "minuti": "22"},
}
FORMATI = {"giri_al_giorno": ".1f", "operazioni": "d", "vincenti": ".0%", "pb": "+.2f", "t": ".2f", "t_giorno": ".2f", "comprate": "+.2f",
           "vendute": "+.2f", "minuti": ".0f"}               # i formati di `P071_risultati.md`
ETICHETTE = {"giri_al_giorno": "Giri al giorno", "operazioni": "Operazioni", "vincenti": "Vincenti (prima dei costi)",
             "pb": "**Prima dei costi, punti base a operazione**", "t": "t per operazione", "t_giorno": "t sulla media di ogni giorno",
             "comprate": "Comprate, punti base a operazione", "vendute": "Vendute, punti base a operazione",
             "minuti": "Durata media (minuti)"}

# La previsione scritta prima nelle regole (stima, non misura): si mette accanto ai numeri, non cambia l'esito.
PREVISIONE = ("su QQQ circa 4-6 giri al giorno; guadagno a operazione prima dei costi fra 0 e 2 punti base; con i costi negativa. "
              "Probabilità di passare l'esame da sola: sotto il 10%")
PREVISTI_GIRI = (4.0, 6.0)
PREVISTI_PB = (0.0, 2.0)

AMBIGUITA = [
    ("* **Valgono le ambiguità chiuse della prova 71** (`p071.AMBIGUITA`, scritte per intero in `P071_risultati.md`): le barre al minuto "
     "(gli archivi della prova 68, feed «sip», come scambiate, fino al 31 dicembre 2024), sopra, sotto e uguale con la tolleranza di un "
     "miliardesimo del prezzo, il giro con due ordini allo stesso prezzo, l'asta di chiusura, il conto con i costi e i costi doppi, i "
     "contanti al tasso, l'esame e il periodo chiuso; con «candela da 5 minuti» al posto di «candela da 1 minuto» e «la candela dopo» al "
     "posto di «il minuto dopo». Qui solo quello che cambia o che le regole della prova 72 lasciano aperto."),
    ("* **Le candele da 5 minuti** sono quelle della prova 68 (`p068.candele_da_minuti`) a blocchi fissi da 5 minuti dall'apertura della "
     "seduta del calendario di Alpaca (9:30-9:35, 9:35-9:40, ...: un minuto sta nel blocco (t − apertura) // 5 minuti; solo i minuti con "
     "apertura ≤ t < chiusura): 78 candele nei giorni interi, 42 nelle chiusure alle 13:00 (l'ultima 12:55-13:00). Apertura del primo "
     "minuto presente, chiusura dell'ultimo, massimo e minimo i più estremi, volume la somma (un volume mancante conta zero); i minuti "
     "doppi tengono l'ultimo, quelli con un prezzo mancante o non positivo non contano; un blocco senza minuti non fa candela e nessun "
     "giorno si toglie per i blocchi mancanti. `p068.MINUTI` vale 5 solo durante la chiamata (la prova 68 resta con 3, la 71 con 1)."),
    ("* **Il VWAP** è `p068b.vwap_hlc3` sulle candele da 5 minuti: (massimo + minimo + chiusura)/3 **della candela da 5 minuti** per il "
     "suo volume, sommati dalla prima candela della seduta a quella compresa, diviso la somma dei volumi; non il VWAP dei minuti letto "
     "ogni 5 minuti (le regole: «sulle candele da 5 minuti»). Se il volume fino lì è zero il VWAP non c'è e la candela non è né sopra né "
     "sotto."),
    ("* **L'esecuzione** è all'apertura del primo minuto della seduta dopo la candela, cioè l'apertura della candela dopo (il suo primo "
     "minuto presente); se il blocco subito dopo non ha minuti, quella della prima candela dopo che c'è. L'ingresso di norma alle 9:35 "
     "dalla chiusura della candela 9:30-9:35 contro il VWAP calcolato su di lei; se quella manca, è senza volume o chiude uguale al VWAP, "
     "alla prima candela dopo che chiude sopra o sotto (come la 71; si conta). **Una candela senza un minuto dopo nella seduta** (la "
     "15:55-16:00, la 12:55-13:00 nelle chiusure anticipate, o una prima se mancano gli ultimi blocchi) non fa né ingressi né giri (le "
     "regole: «un giro segnato dall'ultima candela prima della chiusura non si fa»; si conta)."),
    ("* **I dati completi** sono lo stesso controllo della prova 71, **sui minuti** (le candele da 1 minuto: un giorno con candele per "
     "meno del 95% dei minuti della seduta è incompleto, servono 371 dei 390, 200 dei 210; più di 2 giorni per tipo fermano la prova "
     "senza scrivere niente), non sulle candele da 5 minuti: le regole dicono «come la prova 71», e una candela da 5 minuti c'è anche con "
     "un solo minuto dei suoi 5. Gli stessi giorni fermano o passano come nella 71."),
    ("* **Gli stessi numeri della prova 71, accanto** (giri al giorno, operazioni, vincenti, punti base a operazione prima dei costi, il t "
     "per operazione e sulla media di ogni giorno, comprate e vendute, durata; in tutto e per anno): **ricalcolati qui** dagli stessi "
     "minuti con le funzioni della 71 (`p071.candele_da_minuti`, `p071.operazioni`), perché le candele da 1 minuto servono già al "
     "controllo dei dati completi e costano solo un passaggio in più sui minuti già in memoria; così sono sugli stessi giorni e sugli "
     "stessi dati della 72, anche per anno. Accanto, per controllo, i numeri scritti in `P071_risultati.md` (calcolati il 2026-12-07 alle "
     "03:08 UTC; costanti `P071_SCRITTI`, confrontate con lo stesso formato): se il ricalcolo non li rifà lo si dice (gli archivi sono "
     "cambiati). Della 71 si ricalcolano solo queste letture: il suo esame non si rifà e le sue serie non si riscrivono."),
    ("* **La misura «sopra contro sotto»** è `p071.sopra_sotto` sulle candele da 5 minuti: la quota delle candele da 5 minuti che "
     "chiudono sopra il VWAP; la variazione della **candela dopo** è la chiusura della candela da 5 minuti dopo nella stessa seduta meno "
     "la chiusura della candela, in dollari per azione (prezzi come scambiati) e in punti base (il rapporto − 1); l'ultima candela di ogni "
     "seduta non ha variazione (niente notte); le variazioni si sommano per lato. Per anno dal 1° febbraio 2016 e in tutto; accanto la "
     "riga «in tutto» della stessa misura sulle candele da 1 minuto (ricalcolata). Niente periodo dello studio: lo studio non dà numeri "
     "per i 5 minuti."),
    ("* **La correlazione con le prove 68 e 71**: sui rendimenti con i costi e i contanti, nei giorni in comune, con le serie salvate "
     "`P068_` (le quattro della prova 68, senza le miscele e senza le `P068b_`, come la 71) e `P071_QQQ`, `P071_SPY` (senza le miscele)."),
    ("* **L'asticella** conta le serie salvate prima del lancio (senza le `P072_` di un lancio di prima, quindi con le `P071_`) più le 4 "
     "della prova; la soglia dello Sharpe corretto è 0,80."),
    ("* **La previsione scritta prima** si mette accanto ai numeri, da leggere (non cambia l'esito): «circa 4-6 giri al giorno» e «fra 0 "
     "e 2 punti base» sono di QQQ e si dicono «dentro» se il numero misurato, arrotondato come è scritto (un decimale; due), sta fra 4,0 e "
     "6,0 e fra +0,00 e +2,00; «con i costi negativa» si legge sul guadagno a operazione prima dei costi meno due lati dei costi medi "
     "pagati (i punti base per lato della riga «I costi pagati»), con accanto lo Sharpe oltre i contanti con i costi e il guadagno "
     "totale."),
    ("* **Le letture della 71 che restano uguali**: l'asta per le posizioni aperte negli ultimi 5 minuti (sulle candele da 5 minuti sono "
     "le posizioni aperte alle 15:55 da un giro segnato dalla candela 15:50-15:55; alle 12:55 nelle chiusure alle 13:00), la fascia "
     "oraria, le uscite, gli eventi, i costi pagati, il 2020 e il 2022. Il controllo dello studio (QQQ 2018 - settembre 2023 con i suoi "
     "costi) non si rifà: lo studio non dà numeri per i 5 minuti (le regole)."),
]


# --- le fermate si dicono della prova 72 -------------------------------------------------------------------------------------------------
VECCHIE_FERMATE = ("prova 71 fermata", "prova 68b fermata", "prova 68 fermata")


@contextlib.contextmanager
def fermate_della_72() -> Iterator[None]:
    """Le fermate delle funzioni delle prove 71, 68b e 68 si dicono della prova 72 (lo stesso testo dopo)."""
    try:
        yield
    except SystemExit as e:
        if isinstance(e.code, str):
            for vecchio in VECCHIE_FERMATE:
                if e.code.startswith(vecchio):
                    raise SystemExit("prova 72 fermata" + e.code[len(vecchio):]) from None
        raise


def _della_72(f: Callable) -> Callable:
    @functools.wraps(f)
    def g(*a, **k):
        with fermate_della_72():
            return f(*a, **k)
    return g


controlla_periodo = _della_72(p071.controlla_periodo)     # il 2016-2024: il periodo chiuso non si usa
controlla_date = _della_72(p071.controlla_date)           # un giorno fuori, e soprattutto del periodo chiuso, ferma la prova
controlla_completi = _della_72(p071.controlla_completi)   # più di 2 giorni senza dati per tipo fermano la prova

# le funzioni della prova 71 che valgono uguali sulle candele da 5 minuti
lati = p071.lati
operazioni = p071.operazioni
con_lordo = p071.con_lordo
conto_tre = p071.conto_tre
sopra_sotto = p071.sopra_sotto
Fonti = p071.Fonti


# --- le candele da 5 minuti e il VWAP (senza rete) ---------------------------------------------------------------------------------------
@contextlib.contextmanager
def _blocchi_da_cinque_minuti() -> Iterator[None]:
    """Le funzioni delle candele della prova 68 con blocchi da 5 minuti (`p068.MINUTI` vale 3), solo per la durata della chiamata."""
    prima = p068.MINUTI
    p068.MINUTI = MINUTI
    try:
        yield
    finally:
        p068.MINUTI = prima


def candele_da_minuti(minuti: pd.DataFrame | None, cal: pd.DataFrame) -> p068.Candele:
    """Le candele da 5 minuti della seduta (`p068.candele_da_minuti` a blocchi da 5 minuti dall'apertura), con il VWAP su (H+L+C)/3 delle
    candele da 5 minuti dalla prima candela della seduta (`p068b.vwap_hlc3`)."""
    with _blocchi_da_cinque_minuti():
        cd = p068.candele_da_minuti(minuti, cal)
    cd.vwap = p068b.vwap_hlc3(cd)
    return cd


def info_candele(cd: p068.Candele) -> dict:
    """I giorni con candele, quanti con meno candele dei blocchi della seduta (78, 42 nelle chiusure alle 13:00), le candele."""
    with _blocchi_da_cinque_minuti():
        return p068.info_candele(cd)


# --- le letture accanto alla prova 71 (senza rete) ---------------------------------------------------------------------------------------
def _uno(o: pd.DataFrame, nd: int) -> dict:
    nan = float("nan")
    v = o["lordo"].to_numpy(float) if len(o) else np.array([], dtype=float)
    m = o.groupby("giorno")["lordo"].mean().to_numpy(float) if len(o) else np.array([], dtype=float)
    giri = int((o["motivo"] == MOTIVI[0]).sum()) if len(o) else 0

    def pb(z: pd.DataFrame) -> float:
        return float(z["lordo"].mean()) / PB if len(z) else nan
    return {"giorni": nd, "operazioni": len(o), "giri": giri, "giri_al_giorno": giri / nd if nd else nan,
            "vincenti": float((v > 0).mean()) if len(v) else nan, "pb": float(v.mean()) / PB if len(v) else nan,
            "t": float(p068.t_di(v)), "t_giorno": float(p068.t_di(m)),
            "comprate": pb(o[o["verso"] > 0]) if len(o) else nan, "vendute": pb(o[o["verso"] < 0]) if len(o) else nan,
            "minuti": float(o["minuti"].astype(float).mean()) if len(o) else nan}


def riassunto(ops: pd.DataFrame, giorni: Sequence[date]) -> dict:
    """Giri al giorno (le operazioni chiuse da un giro diviso i giorni di borsa), operazioni, vincenti, guadagno medio a operazione prima
    dei costi in punti base, il t per operazione e sulla media di ogni giorno, comprate e vendute, durata media; in tutto e per anno dei
    `giorni` (le stesse formule delle letture della prova 71)."""
    anni = Counter(g.year for g in giorni)
    o = ops.assign(anno=[g.year for g in ops["giorno"]]) if len(ops) else ops.assign(anno=pd.Series(dtype=int))
    return {"tutto": _uno(ops, len(giorni)), "anni": {y: _uno(o[o["anno"] == y], n) for y, n in sorted(anni.items())}}


def scritti(r: Mapping[str, float]) -> dict[str, str]:
    """I numeri di un riassunto nel formato di `P071_risultati.md`."""
    return {k: p068b._n(r[k], f) for k, f in FORMATI.items()}


def costi_per_lato(p: dict) -> float:
    """I costi medi pagati per lato (con i costi), in punti base del valore scambiato."""
    s = p["out"]["costi"]["soldi"]
    return (s["commissioni"] + s["scarto e slittamento"]) / max(s["scambiato"], 1) / PB


def dentro(x: float, campo: tuple[float, float], cifre: int) -> bool:
    return bool(np.isfinite(x)) and campo[0] <= round(x, cifre) <= campo[1]


# --- le fonti dei dati -------------------------------------------------------------------------------------------------------------------
def fonti_vere() -> Fonti:
    """Le fonti della prova 71 (cioè della 68, con i suoi archivi fuori dal repository: si chiede solo il 2016-2024)."""
    return p071.fonti_vere()


def fonti_finte(seme: int = 72, fine: date = FINO, effetto: float = 0.08) -> Fonti:
    """Solo per la prova locale e i test, senza rete (nessun prezzo vero): le fonti finte della prova 71, che danno anche 3 giorni del
    periodo chiuso (gennaio 2025) che i tagli devono togliere."""
    return p071.fonti_finte(seme, fine, effetto)


# --- il calcolo --------------------------------------------------------------------------------------------------------------------------
def nome_serie(simbolo: str) -> str:
    return f"{PREFISSO}{simbolo}"


def calcola_con(f: Fonti, tassi: pd.Series) -> dict:
    """Il 2016-2024 di QQQ e dello SPY: le candele da 5 minuti, le operazioni, la misura, i conti; accanto le letture della prova 71
    ricalcolate dagli stessi minuti (solo dati tagliati al 2016-2024 e controllati)."""
    with fermate_della_72():
        return _calcola_con(f, tassi)


def _calcola_con(f: Fonti, tassi: pd.Series) -> dict:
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
        raise SystemExit(f"prova 72 fermata: nessun giorno di decisione dal {DECIDE_DAL} con un giorno di borsa prima.")
    prima = cal[cal.index(giorni[0]) - 1]
    dentro_ = set(giorni)
    mancano = {s: {"senza la barra al giorno (l'asta)": p071.mancanti(giorni, p068.chiusure(barre.get(s)))} for s in SIMBOLI}
    for s in SIMBOLI:                                    # prima dei minuti: le barre al giorno incomplete fermano subito
        controlla_completi(mancano[s], len(giorni), f"di {s} dal {giorni[0]} al {giorni[-1]}")
    spy = p068.spy_rettificato(barre.get("SPY"), az.get("SPY"))
    costi = p068.costi_di({s: MEZZO_SCARTO[s] for s in SIMBOLI})
    titoli, parti = {}, {}
    for s in SIMBOLI:
        minuti, fonte = f.minuti(s, cal_df, p068.giorni_di(barre.get(s)))
        minuti = p068b.taglia_ny(minuti, DATI_DAL, FINO)
        controlla_date(p068b.giorni_ny(minuti), DATI_DAL, FINO, f"i minuti di {s}")
        minuti = minuti[COLONNE_MINUTI] if minuti is not None and len(minuti) else None
        asta = p068.chiusure(barre.get(s))
        # le candele da 1 minuto della prova 71: il controllo dei dati completi (come la 71) e le sue letture accanto
        uno = p071.candele_da_minuti(minuti, cal_df)
        if not len(uno):
            raise SystemExit(f"prova 72 fermata: nessuna barra al minuto di {s} nel 2016-2024: l'esame non si può fare.")
        controlla_date(np.unique(uno.giorno).astype(object), DATI_DAL, FINO, f"le candele da 1 minuto di {s}")
        mancano[s]["senza candele"] = p071.mancanti(giorni, p071.info_candele(uno)["giorni"])
        mancano[s][f"con candele per meno del {p071.QUOTA_MINUTI:.0%} dei minuti della seduta"] = [
            g for g in p071.giorni_parziali(uno) if g in dentro_]
        controlla_completi(mancano[s], len(giorni), f"di {s} dal {giorni[0]} al {giorni[-1]}")
        op1 = con_lordo(operazioni(uno, asta, DECIDE_DAL)[0], s)
        controlla_date(op1["giorno"], DECIDE_DAL, FINO, f"le operazioni da 1 minuto di {s}")
        della_71 = {"riassunto": riassunto(op1, giorni), "misura": sopra_sotto(uno, DECIDE_DAL, FINO).loc["tutto"], "candele": len(uno)}
        del uno, op1
        # le candele da 5 minuti: la prova
        cd = candele_da_minuti(minuti, cal_df)
        del minuti
        controlla_date(np.unique(cd.giorno).astype(object), DATI_DAL, FINO, f"le candele di {s}")
        info = info_candele(cd)
        op, ev = operazioni(cd, asta, DECIDE_DAL)
        op = con_lordo(op, s)
        controlla_date(op["giorno"], DECIDE_DAL, FINO, f"le operazioni di {s}")
        titoli[s] = {"fonte": fonte, "frazionamenti": p068.frazionamenti(az.get(s)), **info, "mancano": mancano[s],
                     "misura": sopra_sotto(cd, DECIDE_DAL, FINO), "p071": della_71}
        tardi = p071.asta_tardi(op, p071.ultimi_minuti(cd))
        del cd
        k3 = conto_tre(op, giorni, prima, costi[s], tassi, s)
        for nome, x in k3["g"].items():
            controlla_date(x.index, DECIDE_DAL, FINO, f"i rendimenti di {s} ({nome})")
        parti[nome_serie(s)] = {"simbolo": s, "giorni": giorni, "prima": prima, **k3, "spy": sui_giorni(spy, [prima, *giorni])[0],
                                "ops": op, "eventi": Counter(ev["evento"]), "senza_candele": mancano[s]["senza candele"],
                                "asta_tardi": tardi, "riassunto": riassunto(op, giorni), "p071": della_71["riassunto"]}
    return {"cal": cal, "cal_df": cal_df, "titoli": titoli, "parti": parti, "costi": costi}


def calcola(finta: bool = False) -> dict:
    tassi, fonte_tassi = p068.tassi_dei_buoni(finta)     # prima di Alpaca: senza FRED ci si ferma subito
    f = fonti_finte() if finta else fonti_vere()
    return {**calcola_con(f, tassi), "tassi": tassi, "fonte_tassi": fonte_tassi}


def correlazioni(parti: Mapping[str, dict], serie: Mapping[str, pd.Series]) -> dict[str, dict[str, float]]:
    """La correlazione dei rendimenti con i costi di ogni parte con le serie salvate delle prove 68 e 71 (senza le miscele)."""
    altre = {k: v for k, v in serie.items() if k.startswith(CORRELAZIONE_CON) and not k.endswith("_miscela")}
    return {n: {k: correlazione(p["g"]["costi"], v) for k, v in sorted(altre.items())} for n, p in parti.items()}


# --- i testi -----------------------------------------------------------------------------------------------------------------------------
_pc, _n = p068b._pc, p068b._n


def titolo_parte(p: dict) -> str:
    return f"{p['simbolo']}, il prezzo contro il VWAP sulle candele da 5 minuti"


def righe_dei_dati(c: dict) -> list[str]:
    """Il calendario e le candele da 5 minuti; il resto (dati completi, frazionamenti, scarto, periodo chiuso, conti a zero) come la 71."""
    cal, cal_df, titoli = c["cal"], c["cal_df"], c["titoli"]
    anticipate = sum(1 for g in cal if pd.Timestamp(cal_df.loc[g, "chiusura"]).tz_convert(NY).time() != time(16, 0))

    def fonte(f: Mapping) -> str:
        return "/".join(f"{k} {n} anni" for k, n in Counter(f.values()).items()) or "nessun minuto"
    return [
        (f"* **Il calendario di Alpaca**: {len(cal)} giorni di borsa dal {cal[0]} al {cal[-1]}, di cui {anticipate} chiusure anticipate "
         f"({CANDELE_ANTICIPATA} candele da 5 minuti, l'ultima 12:55-13:00; {CANDELE_GIORNO} nei giorni interi)."),
        ("* **Le candele da 5 minuti** (giorni con candele; giorni con meno candele dei blocchi della seduta; candele da 5 minuti; le "
         "candele da 1 minuto da cui vengono; la fonte dei minuti): "
         + "; ".join(f"{s} {len(titoli[s]['giorni'])}, {titoli[s]['incompleti']}, {titoli[s]['candele']:,}, "
                     f"{titoli[s]['p071']['candele']:,}, {fonte(titoli[s]['fonte'])}" for s in SIMBOLI) + "."),
        *p071.righe_dei_dati(c)[2:],
    ]


def righe_misura(titoli: Mapping[str, dict]) -> list[str]:
    out = []
    for s in SIMBOLI:
        m = titoli[s]["misura"]
        out += [f"#### {s}", "",
                ("| | Candele | Chiudono sopra il VWAP | Sotto | Uguali o senza VWAP | La candela dopo una chiusura sopra: dollari per "
                 "azione / punti base | Dopo una chiusura sotto | Dopo una uguale |"), "|---|---|---|---|---|---|---|---|",
                *(p071._riga_misura(a if a != "tutto" else f"**{DECIDE_DAL} → {FINO}**", r) for a, r in m.iterrows()),
                p071._riga_misura(f"Le candele da 1 minuto (prova 71, ricalcolata), {DECIDE_DAL} → {FINO}: il minuto dopo",
                                  titoli[s]["p071"]["misura"]), ""]
    return out


def tabella_accanto(c: dict) -> list[str]:
    """Per QQQ e lo SPY: i numeri delle candele da 5 minuti accanto a quelli della prova 71 ricalcolati qui e a quelli scritti in
    `P071_risultati.md`."""
    out = []
    for s in SIMBOLI:
        p = c["parti"][nome_serie(s)]
        col = [scritti(p["riassunto"]["tutto"]), scritti(p["p071"]["tutto"]), P071_SCRITTI[s]]
        diversi = [ETICHETTE[k].strip("*") for k in FORMATI if col[1][k] != col[2][k]]
        out += [f"#### {s}", "",
                "| | 5 minuti (prova 72) | 1 minuto (prova 71, ricalcolata qui) | 1 minuto (scritto in `P071_risultati.md`) |",
                "|---|---|---|---|",
                *(f"| {ETICHETTE[k]} | " + " | ".join(x[k] for x in col) + " |" for k in FORMATI), "",
                ("La prova 71 ricalcolata qui rifà i numeri scritti in `P071_risultati.md`." if not diversi else
                 "**La prova 71 ricalcolata qui non rifà i numeri scritti** in `P071_risultati.md` (" + ", ".join(diversi)
                 + "): gli archivi o le fonti sono cambiati dal lancio della 71; il confronto vale con i numeri ricalcolati, sugli stessi "
                 "dati della 72."), ""]
    return out


def tabella_anni_accanto(p: dict) -> list[str]:
    """Per anno: giri al giorno, punti base a operazione prima dei costi con il t per operazione, vincenti; 5 minuti accanto a 1 minuto."""
    a5, a1 = p["riassunto"]["anni"], p["p071"]["anni"]
    righe = [("| Anno | Giri al giorno: 5 minuti / 1 minuto | Prima dei costi, punti base a operazione (t per operazione): 5 minuti | "
              "1 minuto | Vincenti: 5 minuti / 1 minuto |"), "|---|---|---|---|---|"]
    for y in sorted(a5):
        x, z = a5[y], a1.get(y, _uno(p["ops"].iloc[:0], 0))
        righe.append(f"| {y} | {_n(x['giri_al_giorno'], '.1f')} / {_n(z['giri_al_giorno'], '.1f')} | {_n(x['pb'], '+.2f')} "
                     f"({_n(x['t'])}) | {_n(z['pb'], '+.2f')} ({_n(z['t'])}) | {_pc(x['vincenti'], False)} / {_pc(z['vincenti'], False)} |")
    return righe


def righe_letture(p: dict, tassi: pd.Series, corr: Mapping[str, float]) -> list[str]:
    """Le letture della prova 71 (`p071.righe_letture`), con la correlazione con le prove 68 e 71."""
    righe = p071.righe_letture(p, tassi, {})
    riga = ("* **La correlazione con le prove 68 e 71** (rendimenti con i costi e i contanti, giorni in comune, senza le miscele): "
            + (", ".join(f"{k} {v:.2f}" for k, v in corr.items()) if corr else "nessuna serie `P068_` o `P071_` salvata") + ".")
    i = next((i for i, r in enumerate(righe) if r.startswith("* **La correlazione con la prova 68**")), None)
    if i is None:
        righe.append(riga)
    else:
        righe[i] = riga
    return righe


def numeri_previsione(p: dict) -> dict:
    """I numeri da mettere accanto alla previsione scritta prima."""
    r = p["riassunto"]["tutto"]
    lato = costi_per_lato(p)
    return {"giri": r["giri_al_giorno"], "pb": r["pb"], "t_giorno": r["t_giorno"], "per_lato": lato, "netto": r["pb"] - 2 * lato,
            "sharpe": sr(p["e"]["go"]["costi"]), "guadagno": tot(p["g"]["costi"]), "passa": p["e"]["passa"]}


def righe_previsione(c: dict) -> list[str]:
    q = numeri_previsione(c["parti"][nome_serie("QQQ")])
    s = numeri_previsione(c["parti"][nome_serie("SPY")])

    def segno(ok: bool) -> str:
        return "dentro" if ok else "fuori"
    return [
        f"Scritta prima nelle regole (`P072_vwap_5_minuti.md`; stima, non misura): «{PREVISIONE}».", "",
        "| | La previsione (per QQQ) | QQQ | SPY |", "|---|---|---|---|",
        (f"| Giri al giorno | circa 4-6 | {_n(q['giri'], '.1f')} ({segno(dentro(q['giri'], PREVISTI_GIRI, 1))}) | "
         f"{_n(s['giri'], '.1f')} |"),
        (f"| Prima dei costi, punti base a operazione (t sulla media di ogni giorno) | fra 0 e 2 | {_n(q['pb'], '+.2f')} "
         f"({segno(dentro(q['pb'], PREVISTI_PB, 2))}; t {_n(q['t_giorno'])}) | {_n(s['pb'], '+.2f')} (t {_n(s['t_giorno'])}) |"),
        (f"| Con i costi, punti base a operazione (prima dei costi meno due lati dei costi medi pagati) | negativa | "
         f"{_n(q['netto'], '+.2f')} ({segno(bool(q['netto'] < 0))}; {_n(q['per_lato'])} per lato) | {_n(s['netto'], '+.2f')} "
         f"({_n(s['per_lato'])} per lato) |"),
        (f"| Con i costi: Sharpe oltre i contanti; guadagno totale | — | {_n(q['sharpe'])}; {_pc(q['guadagno'])} | {_n(s['sharpe'])}; "
         f"{_pc(s['guadagno'])} |"),
        f"| Esito da sola | passa con probabilità sotto il 10% | {esito(q['passa'])} | {esito(s['passa'])} |",
    ]


def testo_risultati(c: dict, tutte: Mapping[str, pd.Series]) -> list[str]:
    parti, tassi = c["parti"], c["tassi"]
    blocchi, letture = [], []
    for nome, p in parti.items():
        blocchi += [f"### {nome} — {titolo_parte(p)}", "", *p068.tabella(p), "", *confronti.righe(p["e"]["go"]["costi"], p["e"]["spy_o"]),
                    "", riga_miscela(p["mi"]), ""]
        letture += [f"### {nome} — {titolo_parte(p)}", "", *righe_letture(p, tassi, c["corr"][nome]), "", "Per anno:", "",
                    *p071.tabella_anni(p), "", "Per anno, accanto alla prova 71 (le candele da 1 minuto, ricalcolata sugli stessi dati):", "",
                    *tabella_anni_accanto(p), ""]
    q, s = (parti[nome_serie(x)]["g"]["costi"] for x in SIMBOLI)
    passa = [n for n, p in parti.items() if p["e"]["passa"] or p["mi"]["entra"]]
    return [
        "# Prova 72 — risultati", "",
        (f"Calcolato da `python -m stock.prove.p072` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di `P072_vwap_5_minuti.md` "
         "(committate prima) e le funzioni delle prove 71, 68 e 68b. Il calendario, le barre al minuto e al giorno (come scambiate, feed "
         f"«sip») e le azioni societarie da Alpaca (gli archivi della prova 68); {c['fonte_tassi']} (i contanti al tasso nelle ore senza "
         "posizione, il valore del giorno prima /360 per giorno di calendario). **Ogni Sharpe dell'esame, il t, i trimestri e l'asticella "
         f"sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto dell'asticella: {len(tutte)} serie, tutte oltre i contanti (le serie "
         "salvate prima del lancio più le 4 della prova). Il periodo chiuso (dal 1° gennaio 2025) non si è chiesto né usato."), "",
        "**Le ambiguità chiuse così** (nel programma, prima della prima esecuzione; la lettura più prudente dove le regole non dicono):", "",
        *AMBIGUITA, "",
        "## I dati", "", *righe_dei_dati(c), "",
        "## In breve", "",
        ("| Serie | Sharpe oltre i contanti, con i costi | SPY | Sharpe corretto | Costi doppi | Trimestri | Da sola | Miscela: corr / t / "
         "campionamenti | Miscela |"), "|---|---|---|---|---|---|---|---|---|",
        *(p068.riga_sintesi(n, p) for n, p in parti.items()), "",
        "## La previsione scritta prima, accanto ai numeri (da leggere)", "", *righe_previsione(c), "",
        "## L'esame da sola e quello della miscela (il 2016-2024, decide)", "", *blocchi,
        "## Accanto alla prova 71: le stesse operazioni sulle candele da 1 minuto (da leggere)", "", *tabella_accanto(c),
        "## Da leggere accanto (non cambiano l'esito)", "",
        "### La misura dello studio sulle candele da 5 minuti: sopra contro sotto il VWAP, e la candela dopo", "", *righe_misura(c["titoli"]),
        *letture,
        f"La correlazione fra QQQ e lo SPY della prova (rendimenti con i costi): {correlazione(q, s):.2f}.", "",
        "## Esito", "",
        *(f"* **{n}** ({titolo_parte(p)}): da sola {esito(p['e']['passa'])}; miscela "
          f"{'entra (prima il revisore)' if p['mi']['entra'] else 'non entra'}." for n, p in parti.items()), "",
        (f"Passano un esame: {', '.join(passa)}. Prima il revisore separato senza il risultato atteso (con la lettura dell'asta per le "
         "posizioni aperte negli ultimi 5 minuti: per QQQ gli ordini per l'asta non si mandano più dopo le 15:55), poi i giorni in avanti "
         "(per QQQ il periodo chiuso si apre una volta; per lo SPY la famiglia della prova 68 l'ha già aperto nel periodo del video, prova "
         "68c)." if passa else "Nessuna delle due serie passa un esame."), "",
        ("Nel conto: 4 prove (QQQ e lo SPY, ciascuno da solo e per la miscela); è la seconda scala della famiglia «prezzo contro VWAP» "
         "dopo la prova 71 (la terza con la 68).")]


def righe_corte(c: dict) -> list[str]:
    out = []
    for n, p in c["parti"].items():
        a, b = p["riassunto"]["tutto"], p["p071"]["tutto"]
        out.append(f"{n}: Sharpe {sr(p['e']['go']['costi']):.2f} (SPY {sr(p['e']['spy_o']):.2f}), corretto "
                   f"{p['e']['ast']['sharpe_corretto']:.2f}, doppi {sr(p['e']['go']['costi doppi']):.2f}, senza costi "
                   f"{sr(p['e']['go']['senza costi']):.2f}, trimestri {p['e']['quota']:.0%} → {esito(p['e']['passa'])}; miscela corr "
                   f"{p['mi']['corr']:.2f}, t {p['mi']['t_parte']:.2f}, {p['mi']['vinte']:.0%} → {esito(p['mi']['entra'])}; "
                   f"{_n(a['giri_al_giorno'], '.1f')} giri al giorno (71: {_n(b['giri_al_giorno'], '.1f')}), prima dei costi "
                   f"{_n(a['pb'], '+.2f')} pb a operazione, t {_n(a['t'])} (71: {_n(b['pb'], '+.2f')}, t {_n(b['t'])}); costi "
                   f"{costi_per_lato(p):.2f} pb per lato"
                   + "".join(f"; a zero con {k} il {d}" for k, d in p068b.azzerati(p["out"]).items()))
    for s in SIMBOLI:
        r, u = c["titoli"][s]["misura"].loc["tutto"], c["titoli"][s]["p071"]["misura"]
        out.append(f"misura {s} {DECIDE_DAL} → {FINO}, 5 minuti: sopra {r['sopra'] / max(int(r['candele']), 1):.1%}, la candela dopo "
                   f"una sopra {r['dollari_sopra']:+,.1f} $ ({r['pb_sopra']:+,.0f} pb), dopo una sotto {r['dollari_sotto']:+,.1f} $ "
                   f"({r['pb_sotto']:+,.0f} pb); 1 minuto: sopra {u['sopra'] / max(int(u['candele']), 1):.1%}, "
                   f"{u['dollari_sopra']:+,.1f} $, {u['dollari_sotto']:+,.1f} $")
    uguali = {s: scritti(c["parti"][nome_serie(s)]["p071"]["tutto"]) == P071_SCRITTI[s] for s in SIMBOLI}
    out.append("la prova 71 ricalcolata rifà P071_risultati.md: " + ", ".join(f"{s} {'sì' if v else 'no'}" for s, v in uguali.items()))
    q = numeri_previsione(c["parti"][nome_serie("QQQ")])
    out.append(f"previsione QQQ: 4-6 giri al giorno, 0-2 pb prima dei costi, con i costi negativa, passa sotto il 10% → "
               f"{_n(q['giri'], '.1f')}, {_n(q['pb'], '+.2f')}, {_n(q['netto'], '+.2f')}, {esito(q['passa'])}")
    out.append("correlazione con le prove 68 e 71: " + "; ".join(
        f"{n} " + ", ".join(f"{k} {v:.2f}" for k, v in x.items()) for n, x in c["corr"].items()))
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
    c["corr"] = correlazioni(c["parti"], prima)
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
    """Come `_main`; le fermate delle funzioni delle prove 71, 68b e 68 si dicono della prova 72."""
    with fermate_della_72():
        _main(finta)


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)
