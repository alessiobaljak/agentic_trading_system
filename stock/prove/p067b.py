"""Prova 67b — lo sconto dei fondi chiusi con la copertura che toglie davvero il mercato: i 20 fondi chiusi della prova 67 comprati per metà
del conto, venduti allo scoperto lo SPY e PCEF nelle quote che la regressione del passato dice (`P067b_sconto_coperto_davvero.md`, regole
scritte dopo il risultato della prova 67 e prima di qualsiasi calcolo di questa variante, committate prima del programma).

    python -m stock.prove.p067b           # i dati della prova 67 (Nasdaq, Yahoo, FRED, Alpaca), già fuori dal repository (`<cartella
                                          # dati>/p067/`): gira su GitHub (azioni-ricerca, prova=p067b)
    python -m stock.prove.p067b --finta   # prova locale con i dati finti della prova 67, senza rete (non è il risultato: non scrive niente)

Tutto quello che non è la copertura viene dalla prova 67, importato e non copiato (`p067.calcola_con`: l'elenco, il valore netto, i prezzi,
lo sconto, lo z, i filtri, la scelta dei 20 fondi, lo scarto misurato, i contanti, le fonti e la cartella dei dati; `p067.esami` e
`p067.tabella`). Qui solo: la regressione di ogni decisione (`coperture`), il conto con due vendite (`conto`, che con b_SPY = 0 e b_PCEF = 1
dà esattamente il conto della prova 67) e le letture chieste dalle regole della variante. Nessuno sguardo nel futuro: la regressione di T usa
i rendimenti fino a T−1. Nel conto: 2 prove (la strategia e la miscela; 163 in tutto).
"""
from __future__ import annotations

import sys
from collections.abc import Mapping, Sequence
from datetime import UTC, date, datetime

import numpy as np
import pandas as pd

from stock.prove import p067
from stock.prove.p001 import CAPITALE, IB_FISSO, PB, QUI, carica_serie, salva_serie
from stock.prove.p035 import dd, sr, tot
from stock.prove.p059 import esito, per_anno
from stock.prove.p063 import correlazione, negli_anni, riga_miscela
from stock.prove.p066 import costo
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import confronti
from stock.simulatore.costi import Costi

INDICE, CORTO = p067.INDICE, p067.CORTO                  # "SPY", "PCEF"
CORTI = (CORTO, INDICE)                                  # le due vendite, in quest'ordine a ogni decisione
QUOTA = p067.QUOTA                                       # il lato comprato: metà del conto
FINESTRA, MINIMO_GIORNI = 252, 200                       # le 252 sedute che finiscono a T−1, almeno 200 giorni con tutti e tre
SENZA_REGRESSIONE = {INDICE: 0.0, CORTO: 1.0}            # se la regressione non si può fare: la copertura della prova 67
MEZZO_SCARTO_SPY, SLITTAMENTO_SPY = 1 * PB, 2 * PB       # lo SPY: metà scarto di 1 punto base e 2 di slittamento per lato
PRESTITO_SPY = 0.005                                     # il prestito dello SPY venduto, l'anno (come l'IWM della prova 63)
GIORNI_PRESTITO = p067.GIORNI_PRESTITO                   # per giorno di calendario diviso 360, come PCEF
SERIE, SERIE_MISCELA = "P067b_sconto_coperto", "P067b_miscela"
RISULTATI = QUI / "P067b_risultati.md"
PARTI = ("fondi", *CORTI)
AMBIGUITA = [
    ("* **Tutto ciò che non è la copertura** è la prova 67 con le sue ambiguità chiuse (`P067_sconto_dei_fondi_chiusi.md`, la costante "
     "AMBIGUITA di `p067.py`, ripetuta in `P067_risultati.md`): le stesse funzioni (`p067.calcola_con`) sugli stessi file fuori dal "
     "repository, quindi gli stessi fondi scelti a ogni decisione, gli stessi costi dei fondi e di PCEF, gli stessi contanti."),
    ("* **Il rendimento di un giorno** (dei fondi, dello SPY e di PCEF): la chiusura rettificata di Yahoo del giorno diviso quella della "
     "seduta prima del calendario dello SPY, meno 1; servono le righe di tutti e due i giorni (un rendimento non si allunga sopra un giorno "
     "senza riga). **Il paniere** di un giorno: la media semplice dei rendimenti che ci sono quel giorno fra i fondi scelti a T (la lista "
     "dei 20 della prova 67, anche un fondo scelto che resta un posto vuoto perché senza la chiusura di T); se nessuno ha il rendimento, "
     "il giorno non c'è."),
    ("* **Le 252 sedute che finiscono a T−1** sono le righe del calendario dello SPY da T−252 a T−1 comprese (il rendimento della prima "
     "usa la chiusura della seduta prima); i giorni buoni sono quelli con il paniere, lo SPY e PCEF; con almeno 200 giorni buoni i minimi "
     "quadrati con l'intercetta (`numpy.linalg.lstsq` su 1, SPY, PCEF). La regressione «non si può fare» anche quando la matrice non ha "
     "rango 3 o un coefficiente non è un numero finito: allora b_SPY = 0 e b_PCEF = 1, si conta."),
    ("* **Un coefficiente sotto zero vale zero** senza rifare la regressione con l'altro da solo (la regola alla lettera); i due si "
     "contano a parte. Nessun tetto: b_SPY + b_PCEF può superare 1 (le vendite più grandi del lato comprato)."),
    ("* **Il lato comprato** è la metà del valore del conto alla chiusura di T, prima dei costi (come nella prova 67, dove PCEF era "
     "venduto per metà conto anche con un posto vuoto): lo SPY venduto per b_SPY × metà conto, PCEF per b_PCEF × metà conto; senza nessun "
     "fondo scelto niente vendite. A ogni decisione le compravendite nell'ordine fondi, PCEF, SPY, tutte alla stessa chiusura; alla "
     "chiusura del 31 dicembre 2024 si chiude tutto, le due vendite comprese, pagando i costi d'uscita (come la prova 67)."),
    ("* **I costi dello SPY**: «metà scarto di 1 punto base» letto come la prova 63 (1 punto base per lato, la lettura prudente) e 2 punti "
     "base di slittamento per lato; Interactive Brokers «fisso» sulle azioni = dollari diviso la chiusura come scambiata dello SPY di "
     "Yahoo, arrotondate per eccesso; il prestito, 0,5% l'anno, sul valore venduto alla chiusura prima, per giorno di calendario diviso "
     "360 (come PCEF). Lo scarto dello SPY non si misura: le regole lo fissano. Costi doppi: tutto raddoppiato (`Costi.raddoppiati`: il "
     "prestito dello SPY all'1%, di PCEF al 2%); senza costi: niente."),
    ("* **Le letture**: b_SPY e b_PCEF di ogni anno sono quelli usati (dopo lo zero e dopo la regola senza regressione), con la media, il "
     "minimo e il massimo delle decisioni dell'anno, e l'R² della regressione accanto (da leggere). «Contro quelle della prova 67»: la "
     "prova 67 ricalcolata nello stesso lancio con le sue funzioni (stessi dati, stesse decisioni), con accanto la differenza dalla serie "
     "salvata `P067_sconto_fondi_chiusi`; le correlazioni sui rendimenti con i costi, nei giorni in comune (con la miscela della prova 25 "
     "come nell'esame). Le letture della prova 67 che le regole della variante non chiedono (la scala, la regola semplice, il prestito di "
     "PCEF al 3%, lo scarto, il ricambio dei fondi) non si rifanno: la copertura non le cambia (sono in `P067_risultati.md`)."),
    ("* **L'asticella** usa le serie salvate prima del lancio (le due della prova 67 comprese, senza le `P067b_` di un lancio di prima) "
     "più le 2 della variante; soglia 0,80. Le serie salvate: `P067b_sconto_coperto` (con i costi e i contanti al tasso) e "
     "`P067b_miscela` (tre quarti la miscela della prova 25, un quarto la variante, sui giorni in comune)."),
]


# --- la regressione (senza rete) -----------------------------------------------------------------------------------------------------
def rendimenti(x: pd.DataFrame | pd.Series) -> pd.DataFrame | pd.Series:
    """Il rendimento di ogni riga sulla riga prima; vuoto se manca una delle due chiusure."""
    return x / x.shift(1) - 1


def paniere(m: np.ndarray) -> np.ndarray:
    """La media semplice di ogni riga (giorni × fondi) fra i valori che ci sono; NaN se non ce n'è nessuno."""
    ok = np.isfinite(m)
    n = ok.sum(axis=1)
    somma = np.where(ok, m, 0.0).sum(axis=1)
    return np.where(n > 0, somma / np.maximum(n, 1), np.nan)


def coefficienti(y: np.ndarray, x_spy: np.ndarray, x_pcef: np.ndarray, minimo: int = MINIMO_GIORNI) -> dict:
    """I minimi quadrati con l'intercetta di `y` su SPY e PCEF nei giorni con tutti e tre; i coefficienti sotto zero valgono zero; senza
    `minimo` giorni, o con la matrice senza rango pieno, b_SPY = 0 e b_PCEF = 1."""
    ok = np.isfinite(y) & np.isfinite(x_spy) & np.isfinite(x_pcef)
    n = int(ok.sum())
    mancata = {"b_spy": SENZA_REGRESSIONE[INDICE], "b_pcef": SENZA_REGRESSIONE[CORTO], "grezzi": None, "r2": float("nan"), "giorni": n,
               "mancata": True, "zero_spy": False, "zero_pcef": False}
    if n < minimo:
        return mancata
    X = np.column_stack([np.ones(n), x_spy[ok], x_pcef[ok]])
    coef, _, rango, _ = np.linalg.lstsq(X, y[ok], rcond=None)
    if rango < 3 or not np.isfinite(coef).all():
        return mancata
    a, b_spy, b_pcef = (float(v) for v in coef)
    resto = y[ok] - X @ coef
    totale = float(((y[ok] - y[ok].mean()) ** 2).sum())
    return {"b_spy": max(b_spy, 0.0), "b_pcef": max(b_pcef, 0.0), "grezzi": (a, b_spy, b_pcef),
            "r2": 1 - float((resto ** 2).sum()) / totale if totale > 0 else float("nan"), "giorni": n, "mancata": False,
            "zero_spy": b_spy < 0, "zero_pcef": b_pcef < 0}


def coperture(cal: Sequence[date], dec: Mapping[date, dict], R: pd.DataFrame, spy: pd.Series, pcef: pd.Series,
              finestra: int = FINESTRA) -> dict[date, dict]:
    """A ogni decisione T: la regressione del paniere dei fondi scelti a T sullo SPY e su PCEF nelle `finestra` sedute che finiscono a T−1
    (`R`, `spy`, `pcef`: le chiusure rettificate, vuote nei giorni senza riga). Solo le righe prima di T entrano."""
    cal = list(cal)
    rf = rendimenti(R.reindex(cal)).to_numpy(float)
    rs = rendimenti(spy.reindex(cal)).to_numpy(float)
    rp = rendimenti(pcef.reindex(cal)).to_numpy(float)
    col = {s: j for j, s in enumerate(R.columns)}
    riga = {g: k for k, g in enumerate(cal)}
    out = {}
    for T in sorted(dec):
        k = riga[T]
        da = max(0, k - finestra)
        y = paniere(rf[da:k][:, [col[s] for s in dec[T]["scelti"]]])
        out[T] = coefficienti(y, rs[da:k], rp[da:k])
    return out


# --- il conto (senza rete) -----------------------------------------------------------------------------------------------------------
def spesa(dollari: float, prezzo: float, costi: Costi, reg: dict, parte: str) -> float:
    """`p066.costo` con i conti anche per parte (i fondi, PCEF, lo SPY)."""
    x = {"commissioni": 0.0, "scarto": 0.0}
    out = costo(dollari, prezzo, costi, x)
    for k, v in x.items():
        reg[k] += v
        reg["parti"][parte][k] += v
    return out


def conto(giorni: Sequence[date], px: p067.Prezzi, scelte: Mapping[date, Sequence[str]], quote: Mapping[date, Mapping[str, float]],
          costi_fondi: Mapping[str, Costi], costi_corti: Mapping[str, Costi], cassa: pd.Series) -> dict:
    """Il conto della prova 67 (`p067.conto`) con due vendite: alla chiusura dei giorni di `scelte` i fondi scelti tornano a metà del conto
    a pesi uguali, PCEF venduto per `quote[T]["PCEF"]` × metà del conto e lo SPY per `quote[T]["SPY"]` × metà del conto; fra due decisioni
    le vendite seguono la rettificata, il prestito di ciascuna si paga sul venduto della chiusura prima; all'ultimo giorno si chiude
    tutto. `px` ha le colonne dei fondi, di PCEF e dello SPY. I rendimenti da `giorni[1]`."""
    c, lunghi, base = CAPITALE, {}, CAPITALE
    corti = {s: 0.0 for s in CORTI}
    reg = {"commissioni": 0.0, "scarto": 0.0, "prestito": 0.0, "interessi": 0.0, "ribilanciamenti": [], "spariti": [], "prezzi_vecchi": [],
           "posti_vuoti": [], "lungo": {}, "scambiato": {s: 0.0 for s in PARTI},
           "parti": {s: {"commissioni": 0.0, "scarto": 0.0, "prestito": 0.0} for s in PARTI}}
    rendimenti_, valori = {}, {}
    fine = giorni[-1]
    for k, g in enumerate(giorni):
        if k > 0:
            p = giorni[k - 1]
            interesse = c * float(cassa.loc[g])
            prestiti = {s: corti[s] * costi_corti[s].prestito_annuo / GIORNI_PRESTITO * (g - p).days for s in CORTI}
            prima = sum(lunghi.values())
            for s in lunghi:
                lunghi[s] *= px.r(s, g) / px.r(s, p)
            if prima > 0:
                reg["lungo"][g] = sum(lunghi.values()) / prima - 1
            for s in CORTI:
                corti[s] *= px.r(s, g) / px.r(s, p)
            c += interesse - sum(prestiti.values())
            reg["interessi"] += interesse
            reg["prestito"] += sum(prestiti.values())
            for s, v in prestiti.items():
                reg["parti"][s]["prestito"] += v
        for s in sorted(lunghi):
            if px.ultimo[s] < g:                                   # sparito dai dati: si vende all'ultima chiusura che c'è
                v = lunghi.pop(s)
                c += v - spesa(v, px.s(s, px.ultimo[s]), costi_fondi[s], reg, "fondi")
                reg["spariti"].append((g, s))
        if g in scelte or g == fine:
            v = c + sum(lunghi.values()) - sum(corti.values())
            sc = list(scelte.get(g, [])) if g != fine else []
            obiettivi = {}
            for s in sc:
                if s in lunghi or px.c_e(s, g):
                    obiettivi[s] = QUOTA * v / len(sc)
                else:
                    reg["posti_vuoti"].append((g, s))
            comprato = venduto = 0.0
            for s in sorted(set(lunghi) | set(obiettivi)):
                d = obiettivi.get(s, 0.0) - lunghi.get(s, 0.0)
                if d == 0:
                    continue
                if not px.c_e(s, g):
                    reg["prezzi_vecchi"].append((g, s))
                c -= d + spesa(abs(d), px.s(s, g), costi_fondi[s], reg, "fondi")
                reg["scambiato"]["fondi"] += abs(d)
                comprato, venduto = comprato + max(d, 0.0), venduto + max(-d, 0.0)
                if s in obiettivi:
                    lunghi[s] = obiettivi[s]
                else:
                    del lunghi[s]
            q = quote[g] if sc else {}
            fatti = {}
            for s in CORTI:
                obiettivo = q.get(s, 0.0) * (QUOTA * v)
                d = obiettivo - corti[s]
                if d != 0:
                    c += d - spesa(abs(d), px.s(s, g), costi_corti[s], reg, s)
                    reg["scambiato"][s] += abs(d)
                corti[s] = obiettivo
                fatti[s] = abs(d)
            reg["ribilanciamenti"].append({"giorno": g, "valore": v, "comprato": comprato, "venduto": venduto, "pcef": fatti[CORTO],
                                           "spy": fatti[INDICE], "fondi": len(obiettivi), "b_spy": q.get(INDICE, 0.0),
                                           "b_pcef": q.get(CORTO, 0.0)})
        valore = c + sum(lunghi.values()) - sum(corti.values())
        if k > 0:
            rendimenti_[g] = valore / base - 1
        base = CAPITALE if k == 0 else valore                  # il costo d'ingresso sta nel rendimento del primo giorno
        valori[g] = valore
    return {"rendimenti": pd.Series(rendimenti_, dtype=float), "registro": reg, "valori": pd.Series(valori, dtype=float)}


def costi_varianti(mai: Sequence[str], mezzi: Mapping[str, float]) -> dict[str, tuple[dict[str, Costi], dict[str, Costi]]]:
    """I costi dei fondi e di PCEF come la prova 67 (lo scarto misurato, 2 punti base, IB fisso, il prestito di PCEF all'1%), lo SPY con
    1 punto base di metà scarto, 2 di slittamento, IB fisso e il prestito allo 0,5%; i costi doppi e senza costi."""
    cf = {s: Costi(mezzo_scarto=mezzi[s], slittamento=p067.SLITTAMENTO, **IB_FISSO) for s in mai}
    cc = {CORTO: Costi(mezzo_scarto=mezzi[CORTO], slittamento=p067.SLITTAMENTO, prestito_annuo=p067.PRESTITO, **IB_FISSO),
          INDICE: Costi(mezzo_scarto=MEZZO_SCARTO_SPY, slittamento=SLITTAMENTO_SPY, prestito_annuo=PRESTITO_SPY, **IB_FISSO)}
    return {"costi": (cf, cc),
            "costi doppi": ({s: x.raddoppiati() for s, x in cf.items()}, {s: x.raddoppiati() for s, x in cc.items()}),
            "senza costi": ({s: Costi() for s in cf}, {s: Costi() for s in cc})}


def prezzi_con_lo_spy(d: Mapping, spy: pd.DataFrame) -> p067.Prezzi:
    """I prezzi del conto della prova 67 (i fondi e PCEF) con lo SPY: la rettificata per i rendimenti, la scambiata per le azioni."""
    cal = d["cal"]
    pc = d["pcef"]
    return p067.Prezzi(cal, pd.concat([d["R"], pc["rettificata"].reindex(cal).rename(CORTO), spy["rettificata"].reindex(cal).rename(INDICE)],
                                      axis=1),
                       pd.concat([d["S"], pc["scambiata"].reindex(cal).rename(CORTO), spy["scambiata"].reindex(cal).rename(INDICE)], axis=1))


# --- il calcolo ------------------------------------------------------------------------------------------------------------------------
def calcola(finta: bool = False) -> dict:
    tassi, fonte_tassi = p067.tassi_dei_buoni(finta)     # prima FRED: senza ci si ferma prima del Nasdaq
    f = p067.fonti_finte() if finta else p067.fonti_vere()
    return {**calcola_con(f, tassi), "tassi": tassi, "fonte_tassi": fonte_tassi}


def calcola_con(f: p067.Fonti, tassi: pd.Series) -> dict:
    """La prova 67 intera (`p067.calcola_con`: dati, decisioni, scarti, il suo conto), poi la regressione di ogni decisione e il conto con
    le due vendite nelle tre versioni dei costi."""
    base = p067.calcola_con(f, tassi)
    d = base["dati"]
    cal = d["cal"]
    spy = p067.controlla_indice(f.yahoo(INDICE), INDICE)
    px = prezzi_con_lo_spy(d, spy)
    cop = coperture(cal, base["dec"], d["R"], spy["rettificata"], d["pcef"]["rettificata"])
    quote = {T: {INDICE: x["b_spy"], CORTO: x["b_pcef"]} for T, x in cop.items()}
    scelte = {T: x["scelti"] for T, x in base["dec"].items()}
    varianti = costi_varianti(base["mai"], base["mezzi"])
    out = {k: conto(base["giorni"], px, scelte, quote, a, b, base["cassa"]) for k, (a, b) in varianti.items()}
    return {"base": base, "px": px, "cop": cop, "quote": quote, "scelte": scelte, "varianti": varianti, "out": out,
            "g": {k: v["rendimenti"] for k, v in out.items()}, "spy": base["spy"], "giorni": base["giorni"], "cassa": base["cassa"]}


# --- i risultati -------------------------------------------------------------------------------------------------------------------------
def intervallo(x: Sequence[float]) -> str:
    x = [v for v in x if np.isfinite(v)]
    return f"{np.mean(x):.2f} ({min(x):.2f}–{max(x):.2f})" if x else "—"


def righe_coperture(c: dict) -> list[str]:
    cop = c["cop"]
    anni: dict[int, list[dict]] = {}
    for T, x in sorted(cop.items()):
        anni.setdefault(T.year, []).append(x)
    parti = []
    for y, xs in sorted(anni.items()):
        r2 = [x["r2"] for x in xs if np.isfinite(x["r2"])]
        parti.append(f"{y}: b_SPY {intervallo([x['b_spy'] for x in xs])}, b_PCEF {intervallo([x['b_pcef'] for x in xs])}, R² "
                     f"{np.mean(r2) if r2 else float('nan'):.2f}")
    tutti = list(cop.values())
    grezzi = [x["grezzi"] for x in tutti if x["grezzi"] is not None]
    somma = [x["b_spy"] + x["b_pcef"] for x in tutti]
    return [("* **Le quote delle vendite** (b_SPY e b_PCEF usati a ogni decisione: la media dell'anno e, fra parentesi, il minimo e il "
             "massimo; l'R² medio della regressione): " + "; ".join(parti) + "."),
            (f"* **Su tutte le {len(tutti)} decisioni**: b_SPY {intervallo([x['b_spy'] for x in tutti])}, b_PCEF "
             f"{intervallo([x['b_pcef'] for x in tutti])}, le due vendite insieme {intervallo(somma)} volte il lato comprato; **b_SPY "
             f"messo a zero {sum(x['zero_spy'] for x in tutti)} volte, b_PCEF {sum(x['zero_pcef'] for x in tutti)} volte; regressione "
             f"che non si è potuta fare {sum(x['mancata'] for x in tutti)} volte** (b_SPY = 0, b_PCEF = 1); giorni buoni nella regressione "
             f"da {min(x['giorni'] for x in tutti)} a {max(x['giorni'] for x in tutti)}; il coefficiente più basso prima dello zero: SPY "
             f"{min((x[1] for x in grezzi), default=float('nan')):+.2f}, PCEF {min((x[2] for x in grezzi), default=float('nan')):+.2f}.")]


def righe_contro_la_67(c: dict, mi: dict, tutte: Mapping[str, pd.Series], tassi: pd.Series) -> list[str]:
    g67, gc, sp = c["base"]["g"], c["g"]["costi"], c["spy"]
    misc = tutte["P025_miscela"]
    spy_o = oltre_i_contanti(sp, tassi)
    righe_ = []
    for nome, g in (("La 67b (questa prova)", c["g"]), ("La prova 67 (ricalcolata)", g67)):
        x = g["costi"]
        xo = oltre_i_contanti(x, tassi)
        righe_.append(f"| {nome} | {tot(x):+.1%} | {sr(xo):.2f} | {sr(oltre_i_contanti(g['costi doppi'], tassi)):.2f} | "
                      f"{x.std(ddof=1) * np.sqrt(252):.1%} | {dd(x):.1%} | {correlazione(x, sp):.2f} | {correlazione(x, misc):.2f} | "
                      f"{confronti.alfa_beta(xo, spy_o)['beta']:.2f} |")
    salvata = tutte.get(p067.SERIE)
    if salvata is None:
        controllo = "la serie della prova 67 non è salvata"
    else:
        comuni = salvata.index.intersection(g67["costi"].index)
        diff = float((salvata.loc[comuni] - g67["costi"].loc[comuni]).abs().max()) if len(comuni) else float("nan")
        controllo = (f"la prova 67 ricalcolata in questo lancio contro la serie salvata `{p067.SERIE}`: {len(comuni)} giorni in comune "
                     f"su {len(g67['costi'])}, differenza massima di un giorno {diff:.2e}")
    return [("| | Guadagno totale con i costi | Sharpe oltre i contanti con i costi | Con i costi doppi | Volatilità annua | Perdita "
             "massima | Correlazione con lo SPY | Correlazione con la miscela della prova 25 | Beta contro lo SPY |"),
            "|---|---|---|---|---|---|---|---|---|", *righe_, "",
            (f"Le correlazioni sono sui rendimenti con i costi, nei giorni in comune; quella con la miscela è la stessa dell'esame "
             f"({mi['corr']:.2f} per la 67b, soglia 0,3). La correlazione fra la 67b e la 67: {correlazione(gc, g67['costi']):.2f}. "
             f"Controllo: {controllo}.")]


def righe_anni(c: dict, tassi: pd.Series) -> list[str]:
    gc, g67, sp = c["g"]["costi"], c["base"]["g"]["costi"], c["spy"]
    out = [("* **Anno per anno, la prova 67 ricalcolata** (con i costi): " + " ".join(f"{y}: {v:+.1%}" for y, v in per_anno(g67).items())
            + ".")]
    for nome, anni in (("2020", {2020}), ("2022", {2022})):
        x, x67, s = negli_anni(gc, anni), negli_anni(g67, anni), negli_anni(sp, anni)
        out.append(f"* **{nome}**: la 67b {tot(x):+.1%} (Sharpe oltre i contanti {sr(oltre_i_contanti(x, tassi)):.2f}, perdita massima "
                   f"{dd(x):.1%}); la 67 {tot(x67):+.1%} ({sr(oltre_i_contanti(x67, tassi)):.2f}, {dd(x67):.1%}); lo SPY {tot(s):+.1%} "
                   f"({sr(oltre_i_contanti(s, tassi)):.2f}).")
    return out


def righe_costi(c: dict) -> list[str]:
    reg = c["out"]["costi"]["registro"]
    pa, sc = reg["parti"], reg["scambiato"]
    g, g67 = c["g"], c["base"]["g"]
    anno = (g["senza costi"].mean() - g["costi"].mean()) * 252
    anno67 = (g67["senza costi"].mean() - g67["costi"].mean()) * 252
    nomi = {"fondi": "i fondi", CORTO: "PCEF", INDICE: "lo SPY"}
    parti = [f"{nomi[s]}: commissioni {pa[s]['commissioni']:,.0f}, scarto e slittamento {pa[s]['scarto']:,.0f}"
             + (f", prestito {pa[s]['prestito']:,.0f}" if s != "fondi" else "") + f" (scambiato {sc[s]:,.0f})" for s in PARTI]
    doppi = c["out"]["costi doppi"]["registro"]
    return [(f"* **I costi pagati** (dollari, capitale {CAPITALE:,.0f}): " + "; ".join(parti) + f"; in tutto commissioni "
             f"{reg['commissioni']:,.0f}, scarto e slittamento {reg['scarto']:,.0f}, prestiti {reg['prestito']:,.0f}; interessi dei "
             f"contanti {reg['interessi']:,.0f}. **In rendimento {anno:.2%} l'anno** (la prova 67: {anno67:.2%}); con i costi doppi "
             f"prestiti {doppi['prestito']:,.0f}, commissioni {doppi['commissioni']:,.0f}, scarto e slittamento {doppi['scarto']:,.0f}.")]


def righe_dei_dati(c: dict) -> list[str]:
    b = c["base"]
    reg = c["out"]["costi"]["registro"]
    return [(f"* **I dati della prova 67** ({b['elenco']['fonte']}; {c['fonte_tassi']}): {len(b['dati']['fondi'])} fondi nella prova, "
             f"{len(b['mai'])} ammessi almeno una volta, {len(b['dec'])} decisioni dal {min(b['dec'])} al {max(b['dec'])}; i dettagli in "
             "`P067_risultati.md`. Lo SPY di Yahoo: la rettificata per i rendimenti e la regressione, la chiusura come scambiata per le "
             "azioni delle commissioni."),
            (f"* **Il conto**: posti vuoti {len(reg['posti_vuoti'])}; fondi spariti in mano {len(reg['spariti'])}; compravendite "
             f"all'ultima chiusura che c'era {len(reg['prezzi_vecchi'])}; contanti circa {c['cassa'].mean() * 252:.2%} l'anno.")]


def testo_risultati(c: dict, e: dict, mi: dict, tutte: Mapping[str, pd.Series]) -> list[str]:
    gc = c["g"]["costi"]
    tassi = c["tassi"]
    passa = e["passa"] or mi["entra"]
    return [
        "# Prova 67b — risultati", "",
        (f"Calcolato da `python -m stock.prove.p067b` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
         f"`P067b_sconto_coperto_davvero.md` (committate prima; per il resto quelle della prova 67). Dal {gc.index.min()} al "
         f"{gc.index.max()}. **Ogni Sharpe, il t, i trimestri e l'asticella sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto "
         f"dell'asticella: {len(tutte)} serie, tutte oltre i contanti (le serie salvate prima del lancio più le 2 della variante)."), "",
        "**Le ambiguità chiuse così** (nel programma, prima della prima esecuzione; la lettura più prudente dove le regole non dicono):", "",
        *AMBIGUITA, "",
        "## I dati", "", *righe_dei_dati(c), "",
        "## L'esame da sola (2016-2024)", "", *p067.tabella(c, e), "", *confronti.righe(e["go"]["costi"], e["spy_o"]), "",
        "## Per entrare nella miscela", "", riga_miscela(mi), "",
        "## Da leggere accanto (non cambiano l'esito)", "", *righe_coperture(c), "",
        "**La 67b contro la prova 67** (2016-2024):", "", *righe_contro_la_67(c, mi, tutte, tassi), "",
        *righe_anni(c, tassi), *righe_costi(c), "",
        "## Esito", "",
        f"* **Da sola: {esito(e['passa'])}.**",
        f"* **Per entrare nella miscela: {'entra (prima il revisore)' if mi['entra'] else 'non entra'}.**", "",
        ("Passa un esame: prima il revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) una volta, con la "
         "regola della 67b: è la prima apertura della famiglia «prezzo contro valore netto dei fondi chiusi»." if passa
         else "Nessuno dei due esami passa: il periodo chiuso non si apre."), "",
        "Nel conto: 2 prove (la strategia da sola e la miscela con lei), 163 in tutto."]


def main(finta: bool = False):
    if not finta:
        p067._INIZIO[:] = [datetime.now(UTC)]
    try:
        c = calcola(finta)
    except SystemExit as e:                                  # le fermate delle funzioni della prova 67, con il nome di questa
        raise SystemExit(str(e.code).replace("prova 67 fermata", "prova 67b fermata", 1)) from e
    tassi, gc = c["tassi"], c["g"]["costi"]
    prima = {k: v for k, v in carica_serie().items() if not k.startswith("P067b_")}
    if not finta:                                              # gli stessi dati della 67 (revisione del programma, punto medio 1)
        g67, s67 = c["base"]["g"]["costi"], prima.get(p067.SERIE)
        if s67 is None or not g67.index.equals(s67.index) or float((g67 - s67).abs().max()) > 1e-10:
            raise SystemExit("prova 67b fermata: la prova 67 ricalcolata non è uguale alla serie salvata "
                             f"`{p067.SERIE}`: i dati non sono quelli della 67 (cache di GitHub?). L'esame non si fa con dati diversi.")
    miscela = prima["P025_miscela"]
    comuni = miscela.index.intersection(gc.index)
    nuove = {SERIE: gc, SERIE_MISCELA: 0.75 * miscela.loc[comuni] + 0.25 * gc.loc[comuni]}
    if finta:                                                  # nella prova locale niente si scrive: le due serie in memoria
        tutte = {**prima, **nuove}
    else:
        for k, v in nuove.items():
            salva_serie(k, v)
        salvate = carica_serie()
        tutte = {k: salvate[k] for k in [*prima, *nuove]}
    e, mi = p067.esami(c, tutte, tassi)
    cop = list(c["cop"].values())
    g67 = c["base"]["g"]["costi"]
    corto = [
        (f"Sharpe oltre i contanti con i costi {sr(e['go']['costi']):.2f} contro {sr(e['spy_o']):.2f} dello SPY; corretto "
         f"{e['ast']['sharpe_corretto']:.2f}; costi doppi {sr(e['go']['costi doppi']):.2f}; trimestri {e['quota']:.0%} → "
         f"{esito(e['passa'])}"),
        (f"miscela: corr {mi['corr']:.2f} (la 67 {correlazione(g67, miscela):.2f}), nuova {mi['sr_nuova']:.2f} contro "
         f"{mi['sr_miscela']:.2f}, t {mi['t_parte']:.2f}/{mi['t_senza']:.2f}, campionamenti {mi['vinte']:.0%} → "
         f"{'entra' if mi['entra'] else 'non entra'}"),
        (f"correlazione con lo SPY {correlazione(gc, c['spy']):.2f} (la 67 {correlazione(g67, c['spy']):.2f}); b_SPY "
         f"{intervallo([x['b_spy'] for x in cop])}, b_PCEF {intervallo([x['b_pcef'] for x in cop])}; a zero "
         f"{sum(x['zero_spy'] for x in cop)}/{sum(x['zero_pcef'] for x in cop)}, regressione mancata {sum(x['mancata'] for x in cop)} "
         f"su {len(cop)}")]
    if finta:
        print(f"PROVA LOCALE con dati finti, senza rete (Nasdaq, Yahoo, FRED e Alpaca non interrogati; {c['fonte_tassi']}): non è il "
              "risultato, nessun file scritto.")
        print("\n".join(corto))
        return
    RISULTATI.write_text("\n".join(testo_risultati(c, e, mi, tutte)) + "\n")
    print("\n".join(corto + [f"risultati in {RISULTATI.name}"]))


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)
