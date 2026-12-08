"""Il banco di prova, lotto 0: la **TARATURA** del banco con la prova 15 sullo SPY («T15»). **Non è un'idea nuova e non entra nel
conto delle prove**: è un controllo del programma comune (`banco.py`, regole `BANCO.md`), chiesto l'8 dicembre 2026 dopo che 18 idee
su 18 erano state bocciate dal banco («il banco è rotto?»). Si rifà con il banco una prova già calcolata con il suo programma: la prova
15 («più investiti quando il mercato è calmo, meno quando è agitato», `P015_calma_e_agitazione.md`, `p015.py`, `P015_risultati.md`),
che sullo SPY dava uno Sharpe con i costi di 0,95 contro 0,93 del tenere lo SPY. Cosa ci si aspetta, scritto prima del calcolo:
`banco/TARATURA_T15.md`.

    python -m stock.prove.banco --idea T15 --finta    # prova locale del banco con i suoi dati finti, senza rete (non scrive niente)
    python -m stock.prove.p015t --finta               # la taratura intera con dati finti più agitati, senza rete (non scrive niente)
    python -m stock.prove.p015t                       # il calcolo vero: gira su GitHub (azioni-ricerca, prova=p015t)

**Il segnale (`calma`) è quello della prova 15, senza cambiamenti** (`stock/strategie/tendenza.strategia_calma`): alla chiusura
dell'ultimo giorno di borsa di ogni settimana (ISO), la deviazione standard annua dei rendimenti giornalieri delle ultime 21 sedute
(chiusure rettificate dello SPY, 22 chiusure); quota = 16% / agitazione, tagliata a 1,5; la posizione voluta è quota × 98% del conto, con
gli ordini all'apertura del giorno di borsa dopo, solo se il cambio supera il 10% del conto. Nel banco: forma B, fondo SPY, quota
«variabile» (il segnale dà quota × 0,98), soglia 0,10, passo «settimana».

**Quello che il banco non permette di rifare uguale** (la stima di quanto pesa, in `banco/TARATURA_T15.md`): (1) la leva: il banco
taglia la quota al 98% del conto (la prova 15 arrivava a 1,5 × 98% = 147%, in media 114%) e conta i tagli («ridotte»); (2) i contanti
al tasso dei buoni del Tesoro (nella prova 15 a zero) e niente interesse sul prestito (nella prova 15 il 6%, ma senza leva non c'è
prestito); (3) i costi dello SPY: il banco usa quelli dei titoli non misurati, 5 punti base di metà scarto più 2 di slittamento a ordine
(`p011.costi_per` legge solo `ESITO_CONTROLLI_UNIVERSO.md`, dove lo SPY non c'è), la prova 15 lo scarto misurato, 0,185 più 0,5;
(4) il periodo: il banco ha i prezzi dal novembre 2015 e comincia alla prima settimana del 2016 (prima esecuzione l'11 gennaio 2016), la
prova 15 li aveva dal 2016 e cominciava l'8 febbraio 2016; (5) la soglia: il banco confronta le quote (in mano e voluta, «strettamente
di più» di 10 punti), la prova 15 il valore delle azioni intere da scambiare (almeno il 10% del conto): cambia solo entro il valore di
un'azione; (6) senza il segnale il banco vende tutto, la prova 15 non faceva niente (con i prezzi veri non succede: la storia basta);
(7) la chiusura del 31 dicembre 2024 con i costi d'uscita; (8) l'esame oltre i contanti e il conto dell'asticella di oggi.

**I ponti** (`taratura`, solo con `python -m stock.prove.p015t`): per separare il banco dalle differenze volute, lo stesso lavoro di GitHub
rifà la prova 15 con il **suo** codice (`strategia_calma`) sugli stessi prezzi: A com'era (leva 1,5, interesse 6%, prezzi e calendario
dal 2016, i suoi costi), C come A senza leva, B il suo codice senza leva con il calendario, i prezzi, i costi e la chiusura finale del
banco. Il banco fa i conti giusti se A ritrova i numeri pubblicati e se T15 a contanti zero ritrova B (stessi ordini). Le serie di T15
**non si salvano** in `serie/` (restano in memoria per l'esame, come la prova locale del banco): niente entra nel conto delle prove.
Il risultato va in `banco/T15_risultati.md`.
"""
from __future__ import annotations

import argparse
import sys
from collections.abc import Mapping, Sequence
from datetime import date
from typing import Any

import numpy as np
import pandas as pd

from stock.dati import controlli
from stock.prove import banco
from stock.prove.banco import SPY, Vista, registra
from stock.prove.p001 import CAPITALE, IB_FISSO, MEZZO_SCARTO, PB, carica_serie
from stock.prove.p003 import rendimenti
from stock.prove.p035 import sr, tot
from stock.simulatore.costi import Costi
from stock.simulatore.portafoglio import simula_conto
from stock.strategie.tendenza import strategia_calma

CODICE = "T15"
FAMIGLIA = "taratura (non è un'idea: non entra nel conto delle prove)"
SCHEDA = "banco/TARATURA_T15.md"
# I due numeri della prova 15 e i suoi parametri (`P015_calma_e_agitazione.md`, gli stessi di `strategia_calma`)
SEDUTE = 21                     # l'agitazione: le ultime 21 sedute (22 chiusure)
OBIETTIVO = 0.16                # quota = 16% / agitazione
MASSIMO = 1.5                   # tagliata a 1,5 (la leva massima della prova 15)
INVESTITA = 0.98                # la posizione è quota × 98% del conto
SOGLIA = 0.10                   # niente ordini sotto il 10% del conto
INTERESSE_P015 = 0.06           # l'interesse sul prestito della prova 15
DAL_P015 = date(2016, 1, 1)     # la prova 15 aveva il calendario e i prezzi dal primo giorno di borsa del 2016
# I numeri pubblicati della prova 15 sullo SPY (`P015_risultati.md`, 24 ottobre 2026; tre decimali da `REVISIONE_P015.md`)
P015 = {"dal": date(2016, 2, 8), "al": date(2024, 12, 31), "sr": 0.95, "sr3": 0.947, "sr2": 0.85, "spy": 0.93, "spy3": 0.928,
        "ordini": 126, "vendite": 59, "tot0": 2.829, "tot": 2.363, "tot2": 1.949, "dd": -0.242, "esposizione": 1.14}

dd = lambda x: float(((1 + x).cumprod() / (1 + x).cumprod().cummax() - 1).min())  # noqa: E731 — la perdita massima, come la prova 15


# --- il segnale -------------------------------------------------------------------------------------------------------------------------
def agitazione(chiusure: pd.Series, sedute: int = SEDUTE) -> float:
    """La deviazione standard annua dei rendimenti giornalieri delle ultime `sedute` sedute: la stessa riga di `strategia_calma`."""
    return float(chiusure.iloc[-sedute - 1:].pct_change().dropna().std(ddof=1) * np.sqrt(252))


def calma(vista: Vista, giorno: date, p: Mapping[str, Any]) -> float | None:
    """T15, il segnale della prova 15 (`strategia_calma`): la quota del conto voluta nello SPY, quota × 98% con quota = 16% / agitazione
    tagliata a 1,5 (il banco taglia poi al 98% e lo conta); None senza la chiusura del giorno o con meno di 22 chiusure (nella prova 15:
    nessun ordine; nel banco: fuori)."""
    x = vista.chiusura(SPY)
    n = int(p["sedute"])
    if x.empty or x.index[-1] != giorno or len(x) < n + 1:
        return None
    a = agitazione(x, n)
    quota = min(p["massimo"], p["obiettivo"] / a) if a > 0 else p["massimo"]
    return quota * INVESTITA                  # lo stesso prodotto di `strategia_calma` (quota * 0.98 * v / prezzo)


registra(CODICE, "B", calma, {"passo": "settimana", "fondo": SPY, "quota": banco.VARIABILE, "soglia": SOGLIA, "sedute": SEDUTE,
                              "obiettivo": OBIETTIVO, "massimo": MASSIMO, "famiglia": FAMIGLIA, "scheda": SCHEDA})
REGISTRATE = (CODICE,)


# --- le righe nei risultati del banco (`banco.righe_dei_lotti`) -----------------------------------------------------------------------
AMBIGUITA = [
    ("* **T15 è una taratura, non un'idea** (`banco/TARATURA_T15.md`): rifà la prova 15 sullo SPY con il banco per controllare il banco. "
     "Non entra nel conto delle prove: le sue serie non si salvano in `serie/` e l'esito qui sotto non conta; la riga «Nel conto: 2 "
     "prove» del testo comune qui non vale."),
    ("* **Il segnale di T15** è quello della prova 15 (`strategia_calma`), con gli stessi numeri: 21 sedute, 16% / agitazione tagliata a "
     "1,5, la posizione quota × 98% del conto, la decisione alla chiusura dell'ultimo giorno di borsa della settimana, l'ordine "
     "all'apertura dopo, la soglia del 10%."),
    ("* **Le differenze dalla prova 15 che il banco non permette di togliere** (quanto pesano: `banco/TARATURA_T15.md`): la quota "
     "tagliata al 98% (niente leva: la prova 15 arrivava al 147%); i contanti al tasso dei buoni e niente interesse sul prestito; i costi "
     "dello SPY dei titoli non misurati (5 + 2 punti base a ordine invece di 0,185 + 0,5); i prezzi e il calendario dal novembre 2015 (la "
     "prima esecuzione a gennaio 2016 invece dell'8 febbraio 2016); la soglia sulle quote invece che sulle azioni intere; senza il "
     "segnale fuori invece di fermi; la chiusura del 31 dicembre 2024; l'esame oltre i contanti con il conto di oggi."),
]


def ambiguita_di(codice: str) -> list[str]:
    return list(AMBIGUITA) if codice == CODICE else []


def righe_accanto(codice: str, c: dict, e: dict) -> list[str]:
    """T15, da leggere: i numeri da mettere accanto a quelli della prova 15 (rendimenti grezzi con i contanti a zero, come allora)."""
    if codice != CODICE or c.get("g") is None:
        return []
    z, sp = c["zero"]["costi"], c["spy"]
    z2, sp2 = z[z.index >= P015["dal"]], sp[sp.index > P015["dal"]]
    ex = c["out"]["costi"].esecuzioni
    cassa = pd.Series(c["out"]["costi"].cassa, dtype=float).reindex(c["g"]["costi"].index)
    k = c["base"][SPY]
    return [(f"* **La taratura con la prova 15** (da leggere, `banco/TARATURA_T15.md`): Sharpe sui rendimenti grezzi con i costi e i "
             f"contanti a zero (il conto della prova 15) **{sr(z):.2f}** contro {sr(sp):.2f} del tenere lo SPY dal {z.index.min()}; sui "
             f"giorni della prova 15 (dal {P015['dal']}) **{sr(z2):.2f}** contro {sr(sp2):.2f} (la prova 15: {P015['sr']:.2f} contro "
             f"{P015['spy']:.2f}, con la leva). Ordini {len(ex)} (vendite {int((ex['quantita'] < 0).sum())}; la prova 15 "
             f"{P015['ordini']} e {P015['vendite']}); investito in media il {1 - cassa.mean():.0%} del conto (la prova 15 il "
             f"{P015['esposizione']:.0%}); quote oltre il 98% ridotte {c['piano']['ridotte']} su {len(c['decisioni'])} decisioni; costi "
             f"dello SPY {k.mezzo_scarto / PB:.2f} + {k.slittamento / PB:.2f} punti base a ordine (la prova 15 "
             f"{MEZZO_SCARTO[SPY] / PB:.3f} + 0.5).")]


def righe_esito(codice: str, c: dict, e: dict) -> list[str]:
    if codice != CODICE:
        return []
    return ["* **T15 è una taratura**: l'esito qui sopra non conta e non entra nel conto delle prove; si legge solo il confronto con la "
            "prova 15 (`banco/TARATURA_T15.md`)."]


# --- i dati finti più agitati (solo per i test e la prova locale) ------------------------------------------------------------------------
def spy_agitato(calendario: Sequence[date], seme: int = 15, prezzo: float = 200.0) -> tuple[pd.DataFrame, pd.Series]:
    """Uno SPY finto con l'agitazione che cambia a blocchi di 20-90 giorni (deviazione al giorno dallo 0,4% al 3%): la quota della prova
    15 passa da circa 0,33 al taglio di 1,5. Barre con l'indice di tempo di Alpaca e chiusure (senza dividendi: rettificate = chiusure)."""
    rng = np.random.default_rng(seme)
    livelli = (0.004, 0.006, 0.009, 0.013, 0.02, 0.03)
    sd, i = np.empty(len(calendario)), 0
    while i < len(calendario):
        n = int(rng.integers(20, 90))
        sd[i:i + n] = rng.choice(livelli)
        i += n
    close = prezzo * np.exp(np.cumsum(rng.normal(0.0004, sd)))
    apertura = np.concatenate([[close[0]], close[:-1]]) * (1 + rng.normal(0, 0.002, len(calendario)))
    t = pd.DatetimeIndex([pd.Timestamp(d) + pd.Timedelta(hours=5) for d in calendario]).tz_localize("UTC")
    barre = pd.DataFrame({"open": apertura, "high": np.maximum(apertura, close) * 1.003, "low": np.minimum(apertura, close) * 0.997,
                          "close": close, "dividendo": 0.0, "frazionamento": 1.0}, index=t)
    return barre, pd.Series(close, index=pd.Index(list(calendario), dtype=object))


def fonti_agitate(seme: int = 15, prezzo: float = 200.0) -> banco.Fonti:
    """Le fonti finte del banco (calendario dal novembre 2015 al marzo 2025) con lo SPY di `spy_agitato`."""
    base = banco.fonti_finte(titoli=5)
    b, r = spy_agitato(base.giorni(), seme, prezzo)

    def prezzi(simboli: list[str]) -> tuple[dict, dict, list[str]]:
        barre, rett, senza = base.prezzi([s for s in simboli if s != SPY])
        if SPY in simboli:
            barre[SPY], rett[SPY] = b, r
        return barre, rett, senza

    def spy(a: date, z: date) -> pd.Series:
        return r[(r.index >= a) & (r.index <= min(z, banco.FINO))].pct_change().dropna()
    return banco.Fonti(base.fini, base.membri, prezzi, base.giorni, spy)


# --- la taratura: T15 nel banco e i ponti con il codice della prova 15 --------------------------------------------------------------------
def numeri(runs: Mapping[str, Any], spy_di) -> dict:
    """I numeri della tabella della prova 15 per un conto (le tre varianti di costo): dalla prima esecuzione, rendimenti grezzi."""
    primo = runs["costi"].esecuzioni["giorno"].min()
    g = {k: rendimenti(v.valore[v.valore.index >= primo]) for k, v in runs.items()}
    gc, ex = g["costi"], runs["costi"].esecuzioni
    spy = spy_di(gc.index.min(), gc.index.max())
    z2, s2 = gc[gc.index >= P015["dal"]], spy[spy.index > P015["dal"]]
    return {"dal": primo, "al": gc.index.max(), "sr": sr(gc), "sr2": sr(g["costi doppi"]), "sr0": sr(g["senza costi"]), "spy": sr(spy),
            "sr_p015": sr(z2), "spy_p015": sr(s2), "ordini": len(ex), "vendite": int((ex["quantita"] < 0).sum()), "tot": tot(gc),
            "tot0": tot(g["senza costi"]), "tot2": tot(g["costi doppi"]), "dd": dd(gc), "esecuzioni": ex}


def ponti(f: banco.Fonti, calendario: Sequence[date]) -> dict:
    """A, C e B: la prova 15 rifatta con il suo codice (`strategia_calma`) sugli stessi prezzi del banco."""
    barre, rett, *_ = banco.carica_prezzi(f, [SPY], calendario)
    if SPY not in barre:
        raise SystemExit("taratura fermata: mancano le barre dello SPY")
    b, r = barre[SPY], rett[SPY]
    giorni_b = np.array(list(controlli.date_ny(b.index)))
    b_a, r_a = b[giorni_b >= DAL_P015], r[[d >= DAL_P015 for d in r.index]]
    cal_a = [d for d in calendario if d >= DAL_P015]
    costi = Costi(mezzo_scarto=MEZZO_SCARTO[SPY], slittamento=0.5 * PB, interesse_debito_annuo=INTERESSE_P015, **IB_FISSO)
    out = {}
    for nome, massimo in (("A", MASSIMO), ("C", 1.0)):               # come `p005.esegui` per la prova 15
        runs = {k: simula_conto({SPY: b_a}, strategia_calma(SPY, cal_a, r_a, massimo=massimo), x, capitale=CAPITALE,
                                leva_massima=MASSIMO)
                for k, x in (("costi", costi), ("costi doppi", costi.raddoppiati()), ("senza costi", Costi()))}
        out[nome] = numeri(runs, f.spy)
    cal_b = [d for d in calendario if d >= banco.DECISIONI_DAL]       # le decisioni dal 2016 come il banco, la storia da prima
    cc = banco.conti({SPY: b}, lambda: (strategia_calma(SPY, cal_b, r, massimo=1.0), {}), banco.costi_base([SPY]))
    out["B"] = numeri(cc["out"], f.spy)
    out["chiusure"] = pd.Series(b["close"].to_numpy(float), index=pd.Index(list(giorni_b), dtype=object))
    return out


def ordini_uguali(a: pd.DataFrame, b: pd.DataFrame) -> tuple[int, int, int, date | None]:
    """(ordini uguali per giorno e quantità, quanti in a, quanti in b, il primo giorno in cui le due liste si separano)."""
    x, y = list(zip(a["giorno"], a["quantita"])), list(zip(b["giorno"], b["quantita"]))
    primo = next((min(p[0], q[0]) for p, q in zip(x, y) if p != q), None)
    if primo is None and len(x) != len(y):
        primo = (x if len(x) > len(y) else y)[min(len(x), len(y))][0]
    return len(set(x) & set(y)), len(x), len(y), primo


def al_bordo(c: dict, chiusure: pd.Series, giorno: date) -> tuple[float, float] | None:
    """Il primo giorno d'esecuzione in cui il codice della prova 15 e il banco si separano: alla decisione del giorno di borsa prima (gli
    ordini fino a lì sono uguali), (la distanza fra la quota voluta e quella in mano, il valore di un'azione), in frazione del conto. Le
    due soglie (la prova 15: il valore delle azioni intere da scambiare almeno il 10% del conto; il banco: le quote strettamente più di
    10 punti lontane) possono dire cose diverse solo se la distanza è a meno di un'azione dal 10%."""
    prima = {d1: d0 for d0, d1 in c["decisioni"]}
    g = prima.get(giorno)
    r = c["out"]["costi"]
    if g is None or g not in chiusure.index or g not in r.valore.index:
        return None
    ex = r.esecuzioni
    n = float(ex.loc[ex["giorno"] <= g, "quantita"].sum())
    v, p = float(r.valore.loc[g]), float(chiusure.loc[g])
    return abs(c["piano"]["quote"][g] - n * p / v), p / v


def _r(nome: str, n: Mapping[str, Any]) -> str:
    return (f"| {nome} | {n['dal']} | **{n['sr']:.2f}** ({n['sr2']:.2f}; {n['sr0']:.2f}) | {n['spy']:.2f} | "
            f"{n['sr_p015']:.2f} / {n['spy_p015']:.2f} | {n['ordini']} ({n['vendite']}) | {n['tot0']:+.1%} / {n['tot']:+.1%} / "
            f"{n['tot2']:+.1%} | {n['dd']:.1%} |")


def righe_taratura(c: dict, e: dict, pt: Mapping[str, dict]) -> list[str]:
    """La tabella della taratura: la prova 15 pubblicata, i ponti A, C, B e T15 nel banco (contanti a zero, al tasso, oltre i contanti)."""
    z = {k: c["out"][k] for k in ("costi", "costi doppi", "senza costi")}
    t0 = numeri(z, lambda a, b: c["spy"][(c["spy"].index > a) & (c["spy"].index <= b)])
    g, go = c["g"], e["go"]
    uguali, na, nb, primo = ordini_uguali(pt["B"]["esecuzioni"], t0["esecuzioni"])
    bordo = al_bordo(c, pt["chiusure"], primo) if primo else None
    if primo is None:
        separati = "nessun giorno diverso"
    elif bordo is None:
        separati = f"il primo giorno diverso {primo} (la distanza dalla soglia non si calcola: da capire)"
    else:
        dist, azione = bordo
        sul = abs(dist - SOGLIA) <= azione + 1e-12
        separati = (f"il primo giorno diverso {primo}: alla decisione prima la quota in mano era a {dist:.2%} del conto da quella voluta "
                    f"(la soglia {SOGLIA:.0%}) e un'azione valeva il {azione:.2%} del conto → "
                    + ("**al bordo della soglia**, come atteso (le due soglie differiscono solo lì)" if sul else
                       "**NON al bordo della soglia: una differenza vera fra il banco e il codice della prova 15, da capire**"))
    p = P015
    pubblicata = (f"| Prova 15 pubblicata (`P015_risultati.md`) | {p['dal']} | **{p['sr']:.2f}** ({p['sr2']:.2f}; —) | {p['spy']:.2f} | "
                  f"{p['sr']:.2f} / {p['spy']:.2f} | {p['ordini']} ({p['vendite']}) | {p['tot0']:+.1%} / {p['tot']:+.1%} / {p['tot2']:+.1%} | "
                  f"{p['dd']:.1%} |")
    return [
        "Rendimenti grezzi (lo Sharpe della prova 15: media su deviazione dei rendimenti giornalieri × √252) dalla prima esecuzione al "
        "31 dicembre 2024; «giorni della prova 15»: dall'8 febbraio 2016. Le attese, scritte prima del calcolo: `banco/TARATURA_T15.md`.",
        "",
        "| | Dal | Sharpe con i costi (costi doppi; senza costi) | SPY stessi giorni | Dall'8 feb 2016: conto / SPY | Ordini (vendite) | "
        "Guadagno senza costi / con i costi / costi doppi | Perdita massima |",
        "|---|---|---|---|---|---|---|---|",
        pubblicata,
        _r("A. Il codice della prova 15 com'era (leva fino a 1,5, interesse 6%, prezzi e calendario dal 2016, i suoi costi)", pt["A"]),
        _r("C. Come A senza leva (quota al massimo 1, cioè il 98% del conto)", pt["C"]),
        _r("B. Il codice della prova 15 senza leva, con il calendario, i prezzi, i costi e la chiusura finale del banco", pt["B"]),
        _r("T15 nel banco, contanti a zero", t0),
        (f"| T15 nel banco, contanti al tasso dei buoni | {t0['dal']} | **{sr(g['costi']):.2f}** ({sr(g['costi doppi']):.2f}; "
         f"{sr(g['senza costi']):.2f}) | {sr(c['spy']):.2f} | — | {t0['ordini']} ({t0['vendite']}) | {tot(g['senza costi']):+.1%} / "
         f"{tot(g['costi']):+.1%} / {tot(g['costi doppi']):+.1%} | {dd(g['costi']):.1%} |"),
        (f"| T15 nel banco, oltre i contanti (l'esame) | {t0['dal']} | **{sr(go['costi']):.2f}** ({sr(go['costi doppi']):.2f}; "
         f"{sr(go['senza costi']):.2f}) | {sr(e['spy_o']):.2f} | — | — | — | — |"),
        "",
        (f"* **Il codice della prova 15 (B) e il banco (T15) sugli stessi prezzi, con gli stessi costi**: ordini uguali per giorno e "
         f"quantità {uguali} (B {na}, T15 {nb}); {separati}. Sharpe con i contanti a zero: B {pt['B']['sr']:.3f}, T15 {t0['sr']:.3f}."),
        (f"* **Come leggerla**: il banco fa i conti giusti se A ritrova la prova 15 pubblicata (lo stesso codice sugli stessi prezzi) e "
         f"se T15 a contanti zero ritrova B (lo stesso segnale; gli ordini si separano solo al bordo della soglia, dove le azioni intere "
         f"della prova 15 e le quote del banco danno risposte diverse, e da lì i due conti vanno per strade vicine). Da A a C "
         f"pesa la leva; da C a B il gennaio 2016 in più, i costi dello SPY del banco e la chiusura finale; da T15 a contanti zero a T15 "
         f"al tasso i contanti; da qui all'esame il tasso dei buoni tolto. Quote oltre il 98% ridotte {c['piano']['ridotte']} su "
         f"{len(c['decisioni'])} decisioni; senza il segnale {c['piano']['senza_segnale']}."),
    ]


def taratura(finta: bool = False, f: banco.Fonti | None = None, tassi: pd.Series | None = None, fonte_tassi: str = "",
             scrivi: bool | None = None) -> dict:
    """T15 nel banco (le funzioni di `banco.py`, senza toccarlo: il calcolo di `banco.calcola` e l'esame di `banco.esegui` con le serie
    in memoria, mai salvate in `serie/`), i ponti con il codice della prova 15 e il testo; con `scrivi` (vero fuori dalla prova locale) in
    `banco/T15_risultati.md`."""
    segnali = banco.carica_lotti()
    if f is None:
        f = fonti_agitate() if finta else banco.fonti_vere()
    if tassi is None:
        tassi, fonte_tassi = banco.tassi_dei_buoni(finta)
    tassi_prova = tassi[[d < banco.CHIUSO_DAL for d in tassi.index]]
    banco.controlla_fino(tassi_prova.index, "il DTB3 della prova")
    c = {**banco.calcola_con(segnali[CODICE], f, tassi_prova, finta), "tassi": tassi, "tassi_prova": tassi_prova,
         "fonte_tassi": fonte_tassi, "codice": CODICE}
    if c["g"] is None:
        raise SystemExit("taratura fermata: T15 senza posizioni in tutto il periodo (da controllare i dati)")
    gc = c["g"]["costi"]
    tutte = carica_serie()
    miscela = tutte["P025_miscela"]
    comuni = miscela.index.intersection(gc.index)
    nome, nome_m, file_risultati = banco.percorsi(CODICE)
    tutte[nome], tutte[nome_m] = gc, 0.75 * miscela.loc[comuni] + 0.25 * gc.loc[comuni]     # in memoria: mai in `serie/`
    e, mi, tutte_o = banco.esami(c, tutte, c["tassi"], c["tassi_prova"])
    e["tutte_o"] = tutte_o
    cr = banco.come_le_crypto(e["go"]["costi"], tutte_o)
    cal = sorted(d for d in f.giorni() if d <= banco.FINO)
    pt = ponti(f, cal)
    comune = banco.risultati(CODICE, c, e, mi, tutte, cr)
    avviso = ("> **TARATURA, non un'idea**: calcolato da `python -m stock.prove.p015t` con le funzioni del banco (`banco.py` non è "
              "cambiato); le serie di T15 non sono salvate in `serie/` e non entrano nel conto delle prove. Le attese, scritte prima: "
              "`banco/TARATURA_T15.md`.")
    rt = righe_taratura(c, e, pt)
    testo = [comune[0], "", avviso, *comune[1:], "", "## La taratura: la prova 15 rifatta", "", *rt]
    if scrivi is None:
        scrivi = not finta
    if scrivi:
        banco.CARTELLA.mkdir(exist_ok=True)
        file_risultati.write_text("\n".join(testo) + "\n")
    print("\n".join([f"TARATURA T15 ({'risultati in banco/' + file_risultati.name if scrivi else 'dati finti, niente scritto'}; "
                     f"{fonte_tassi})", *banco.riassunto(c, e, mi, cr), *rt[4:11], rt[12]]))
    return {"c": c, "e": e, "mi": mi, "cr": cr, "ponti": pt, "testo": testo}


def main(argv: Sequence[str] | None = None) -> None:
    a = argparse.ArgumentParser(prog="python -m stock.prove.p015t", description="La taratura del banco con la prova 15 (T15).")
    a.add_argument("--finta", action="store_true", help="dati finti, senza rete: non scrive niente")
    x = a.parse_args(argv)
    taratura(finta=x.finta)


if __name__ == "__main__":
    main(sys.argv[1:])
