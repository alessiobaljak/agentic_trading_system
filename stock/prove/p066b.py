"""Prova 66b — le obbligazioni del Tesoro a fine mese sul periodo chiuso, dal 2 gennaio 2025 al 30 settembre 2026, con la regola, i
dati e i costi della prova 66 (`P066b_periodo_chiuso.md`, scritto prima di guardare i dati; si apre una volta sola, dopo la revisione
separata PASS di `REVISIONE_P066.md`).

    python -m stock.prove.p066b        # in locale: chiusure di Yahoo e DTB3 di FRED in memoria (mai un prezzo nel repository)

Usa le funzioni della prova 66 (`finestre_del_mese`, `conto`, `lettura_mesi`, `giorni_spy_senza_ief`, i costi): solo le date cambiano.
Nel conto: 1 prova (l'apertura del periodo chiuso). Scrive solo `P066b_risultati.md`, nessuna serie.
"""
from __future__ import annotations

from collections.abc import Mapping
from datetime import UTC, date, datetime
from itertools import pairwise

import numpy as np
import pandas as pd

from stock.prove import p066 as b
from stock.prove.p001 import PB, QUI
from stock.prove.p035 import dd, sr, tot
from stock.prove.p054 import contanti, dtb3

DAL_DATI, DAL, FINO = date(2024, 12, 1), date(2025, 1, 2), date(2026, 9, 30)
FINESTRE_ATTESE = 21                         # da gennaio 2025 a settembre 2026
RISULTATI = QUI / "P066b_risultati.md"


# --- senza rete -------------------------------------------------------------------------------------------------------------------
def prepara(dati: Mapping[str, pd.DataFrame]) -> dict:
    """Il calendario di IEF dal 31 dicembre 2024 (la chiusura d'inizio del conto) al 30 settembre 2026, le finestre intere dentro il
    periodo, le chiusure di IEF e di TLT sui giorni di IEF; ci si ferma se i dati sono monchi o il calendario di IEF perde un giorno dello
    SPY negli ultimi 4 giorni di un mese o ha un buco di più di 10 giorni (come la prova 66). Un prezzo vuoto o non positivo ferma il
    programma (più severo della prova 66, che toglieva la riga e la contava: qui i dati sono pochi e si apre una volta sola)."""
    for s, x in dati.items():
        if x.empty or x.index.max() != FINO or x.index.min() > date(2024, 12, 31) or x.index.duplicated().any():
            raise SystemExit(f"prova 66b fermata: {s} di Yahoo non copre dal 31 dicembre 2024 al {FINO} (dal "
                             f"{x.index.min() if len(x) else '—'} al {x.index.max() if len(x) else '—'}).")
        if (x[["rettificata", "scambiata"]].to_numpy(float) <= 0).any() or not np.isfinite(x[["rettificata", "scambiata"]]
                                                                                              .to_numpy(float)).all():
            raise SystemExit(f"prova 66b fermata: {s} di Yahoo ha prezzi vuoti o non positivi.")
    tutto = sorted(dati[b.FONDO].index)
    prima = [d for d in tutto if d < DAL]
    if not prima or prima[-1] != date(2024, 12, 31):
        raise SystemExit(f"prova 66b fermata: manca la chiusura d'inizio del 31 dicembre 2024 (ultima prima: {prima[-1] if prima else '—'}).")
    cal = [prima[-1], *[d for d in tutto if DAL <= d <= FINO]]
    for s in (b.FONDO, b.ALTRO):
        giorni = sorted(d for d in dati[s].index if d >= cal[0])
        buchi = [(x, y) for x, y in pairwise(giorni) if y - x > b.BUCO_MASSIMO]
        if buchi:
            raise SystemExit(f"prova 66b fermata: nei giorni di {s} c'è un buco di più di {b.BUCO_MASSIMO.days} giorni (dal "
                             f"{buchi[0][0]} al {buchi[0][1]}).")
    mancanti = b.giorni_spy_senza_ief(cal, dati[b.INDICE].index)
    vicini = [d for d, fine in mancanti if fine]
    if vicini:
        raise SystemExit(f"prova 66b fermata: IEF non ha giorni di borsa dello SPY negli ultimi 4 giorni di un mese ({vicini[0]}).")
    fin = [(e, u) for e, u in b.finestre_del_mese(cal) if DAL <= e and u <= FINO]
    if len(fin) != FINESTRE_ATTESE:
        raise SystemExit(f"prova 66b fermata: {len(fin)} finestre invece di {FINESTRE_ATTESE}.")
    rett, scambiate = {}, {}
    for s in (b.FONDO, b.ALTRO):
        x = dati[s].reindex(cal).ffill()
        rett[s] = dict(zip(cal, x["rettificata"].to_numpy(float)))
        scambiate[s] = dict(zip(cal, x["scambiata"].to_numpy(float)))
    return {"cal": cal, "finestre": fin, "rett": rett, "scambiate": scambiate,
            "spy": dati[b.INDICE]["rettificata"].astype(float).reindex(cal).pct_change().iloc[1:],
            "tlt_riempiti": [d for d in cal if d not in set(dati[b.ALTRO].index)], "spy_senza_ief": [d for d, _ in mancanti]}


def per_finestra(o: pd.Series, fin) -> pd.Series:
    """Il rendimento oltre i contanti, composto, di ogni finestra, dalla chiusura del giorno prima di T−3 a quella di T (il giorno T−3
    porta il costo d'acquisto)."""
    return pd.Series({u: float((1 + o[(o.index >= e) & (o.index <= u)]).prod() - 1) for e, u in fin})


def esame(p: dict, tassi: pd.Series) -> dict:
    """Le quattro condizioni di `P066b_periodo_chiuso.md`."""
    cal, fin = p["cal"], p["finestre"]
    cassa = contanti(cal, tassi)
    g = {nome: b.conto(cal, p["rett"][b.FONDO], p["scambiate"][b.FONDO], cassa, c, fin)["rendimenti"] for nome, c in b.VARIANTI}
    tlt = {nome: b.conto(cal, p["rett"][b.ALTRO], p["scambiate"][b.ALTRO], cassa, c, fin)["rendimenti"] for nome, c in b.VARIANTI}
    def oltre(v: pd.Series) -> pd.Series:               # anche il primo giorno (2 gennaio 2025): la cassa del conto lo copre
        return v - cassa.reindex(v.index)
    go = {k: oltre(v) for k, v in g.items()}
    let = b.lettura_mesi(p["rett"][b.FONDO], cal, cassa, fin)
    m, gi, nt = let["mesi"], let["giorni"], let["nei_tre"]
    c1 = bool(m["dentro"].mean() > 0 and gi[nt].mean() > gi[~nt].mean())
    c2 = bool(tot(go["costi"]) > 0 and tot(go["costi doppi"]) > 0)
    pf = per_finestra(go["costi"], fin)
    migliore = pf.idxmax()
    e_m = next(e for e, u in fin if u == migliore)
    senza = go["costi"][(go["costi"].index < e_m) | (go["costi"].index > migliore)]
    c3 = bool(tot(senza) > 0)
    spy = p["spy"].dropna()
    comuni = g["costi"].index.intersection(spy.index)
    corr = float(np.corrcoef(g["costi"].loc[comuni], spy.loc[comuni])[0, 1])
    insieme = oltre(0.75 * spy.loc[comuni] + 0.25 * g["costi"].loc[comuni])
    spy_o = oltre(spy.loc[comuni])
    c4 = bool(corr < 0.3 and sr(insieme) > sr(spy_o))
    return {"g": g, "go": go, "tlt": tlt, "tlt_o": {k: oltre(v) for k, v in tlt.items()}, "letture": let,
            "per_finestra": pf, "migliore": migliore, "senza": senza, "corr": corr, "sr_insieme": sr(insieme), "sr_spy": sr(spy_o),
            "spy": spy, "spy_o": spy_o, "cassa": cassa, "condizioni": (c1, c2, c3, c4), "passa": c1 and c2 and c3 and c4,
            "tlt_lettura": b.lettura_mesi(p["rett"][b.ALTRO], cal, cassa, fin)}


def si_no(x: bool) -> str:
    return "**sì**" if x else "**no**"


def testo(p: dict, e: dict, fonte_tassi: str) -> list[str]:
    m, gi, nt = e["letture"]["mesi"], e["letture"]["giorni"], e["letture"]["nei_tre"]
    gc, go, pf = e["g"]["costi"], e["go"], e["per_finestra"]
    c1, c2, c3, c4 = e["condizioni"]
    sp = e["spy"]
    spy_mese = (1 + sp).groupby(np.array([d.year * 100 + d.month for d in sp.index])).prod() - 1
    righe = [("| Finestra (T−3 → T) | La strategia con i costi, oltre i contanti | IEF nei 3 giorni oltre i contanti (prima dei costi) | "
              "IEF negli altri giorni del mese | Lo SPY nei 3 giorni | Lo SPY nel mese |"), "|---|---|---|---|---|---|"]
    aprile = "—"
    for e_, u in p["finestre"]:
        spy3 = float((1 + sp[(sp.index > e_) & (sp.index <= u)]).prod() - 1)
        righe.append(f"| {e_} → {u} | {pf[u]:+.3%} | {m.loc[u, 'dentro']:+.3%} | {m.loc[u, 'fuori']:+.3%} | {spy3:+.2%} | "
                     f"{spy_mese.get(u.year * 100 + u.month, float('nan')):+.1%} |")
        if (u.year, u.month) == (2025, 4):
            aprile = (f"la finestra {e_} → {u}: la strategia con i costi {pf[u]:+.3%} oltre i contanti; IEF nei 3 giorni "
                      f"{m.loc[u, 'dentro']:+.3%}, negli altri giorni del mese {m.loc[u, 'fuori']:+.3%}; lo SPY nei 3 giorni {spy3:+.2%}, "
                      f"nel mese {spy_mese.get(202504, float('nan')):+.1%}.")
    lordo = pf.clip(lower=0).sum()
    t3 = b.t_di(m["dentro"].to_numpy(float))
    tl = e["tlt_lettura"]["mesi"]["dentro"]
    return [
        "# Prova 66b — il periodo chiuso: risultati", "",
        (f"Calcolato da `python -m stock.prove.p066b` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
         f"`P066b_periodo_chiuso.md` (scritte prima di guardare i dati) e il programma della prova 66. IEF, TLT e SPY di Yahoo (chiusure "
         f"rettificate, in memoria), {fonte_tassi}. Dal {p['cal'][1]} al {p['cal'][-1]}, il conto parte in contanti alla chiusura del "
         f"{p['cal'][0]}; {len(p['finestre'])} finestre. Giorni di IEF senza TLT (presi con la chiusura prima): {len(p['tlt_riempiti'])}; "
         f"giorni di borsa dello SPY che mancano a IEF (nessuno negli ultimi 4 giorni di un mese): {len(p['spy_senza_ief'])}. Ogni "
         "rendimento «oltre i contanti» toglie i contanti anche dal primo giorno."),
        "",
        "## L'esame (tutte e quattro le condizioni)", "",
        (f"1. **Il segnale c'è ancora**: IEF nei 3 giorni, prima dei costi, oltre i contanti, **{m['dentro'].mean():+.3%} al mese** (t "
         f"{t3:.2f}, {int((m['dentro'] > 0).sum())} mesi su {len(m)} in guadagno); al giorno {gi[nt].mean() / PB:+.2f} punti base nei 3 "
         f"giorni contro {gi[~nt].mean() / PB:+.2f} negli altri giorni del mese → {si_no(c1)}"),
        (f"2. **Il guadagno c'è**: la strategia oltre i contanti, composto, con i costi **{tot(go['costi']):+.2%}**, con i costi doppi "
         f"**{tot(go['costi doppi']):+.2%}** (senza costi {tot(go['senza costi']):+.2%}) → {si_no(c2)}"),
        (f"3. **Non un solo mese**: la finestra migliore è quella che finisce il {e['migliore']} ({pf[e['migliore']]:+.3%}); senza di lei, "
         f"con i costi, oltre i contanti **{tot(e['senza']):+.2%}** → {si_no(c3)}"),
        (f"4. **Serve accanto a chi tiene le azioni**: correlazione giornaliera con lo SPY **{e['corr']:.2f}** (soglia 0,3); tre quarti di "
         f"SPY e un quarto di questa parte, Sharpe oltre i contanti **{e['sr_insieme']:.2f}** contro **{e['sr_spy']:.2f}** dello SPY da "
         f"solo → {si_no(c4)}"), "",
        f"**Esito della prova 66b: {'passa' if e['passa'] else 'non passa'}.**", "",
        ("Passa: la proposta di metterla sul demo come parte nuova della miscela (un quarto) va al proprietario, con la revisione del "
         "percorso degli ordini prima di ogni modifica al demo. Come scritto prima («Cosa ci si aspetta»), senza alcun effetto l'esame "
         "passerebbe circa il 15% delle volte: è un indizio forte, non una prova; decidono poi i giorni in avanti." if e["passa"] else
         "Non passa: per le regole la prova 66 è bocciata definitivamente e il periodo chiuso della famiglia è usato. Come scritto prima "
         "(«Cosa ci si aspetta»), l'esame boccia circa una volta su quattro anche con l'effetto intatto: il risultato si legge con le "
         "letture qui sotto, ma non si ritocca."), "",
        "## Da leggere accanto (non cambiano l'esito)", "",
        (f"* **La strategia**: con i costi {tot(gc):+.2%} (Sharpe oltre i contanti {sr(go['costi']):.2f}, perdita massima {dd(gc):.1%}); "
         f"lo SPY {tot(e['spy']):+.1%} (Sharpe oltre i contanti {sr(e['spy_o']):.2f}); i contanti {tot(e['cassa'].reindex(p['cal'][1:])):+.2%}."),
        (f"* **La finestra migliore** fa il {pf[e['migliore']] / lordo:.0%} della somma delle finestre in guadagno; finestre in guadagno "
         f"oltre i contanti, con i costi: {int((pf > 0).sum())} su {len(pf)}." if lordo > 0 else "* Nessuna finestra in guadagno."),
        (f"* **TLT con la stessa regola**: nei 3 giorni {tl.mean():+.3%} al mese oltre i contanti (t {b.t_di(tl.to_numpy(float)):.2f}); "
         f"con i costi, oltre i contanti, {tot(e['tlt_o']['costi']):+.2%} (Sharpe {sr(e['tlt_o']['costi']):.2f})."),
        "* **Aprile 2025** (i dazi): " + aprile, "",
        "**Ogni finestra:**", "", *righe, "",
        "Nel conto: 1 prova (l'apertura del periodo chiuso), 159 in tutto."]


# --- con i prezzi ------------------------------------------------------------------------------------------------------------------
def carica(simbolo: str) -> pd.DataFrame:
    from stock.dati import yahoo
    df = yahoo.prezzi(simbolo, DAL_DATI.isoformat(), FINO.isoformat(), frazionamenti=True)
    x = pd.DataFrame({"scambiata": pd.to_numeric(df["close"], errors="coerce").to_numpy(float),
                      "rettificata": pd.to_numeric(df["rettificata"], errors="coerce").to_numpy(float)},
                     index=pd.Index([d.date() for d in df.index])).sort_index()
    return x[[DAL_DATI <= d <= FINO for d in x.index]]


def main():
    t = dtb3()
    if t.empty or t.index.min() > DAL_DATI or t.index.max() < date(2026, 9, 25):
        raise SystemExit("prova 66b fermata: il DTB3 di FRED non copre il periodo chiuso.")
    tassi = t[t.index <= FINO]
    p = prepara({s: carica(s) for s in b.FONDI})
    e = esame(p, tassi)
    RISULTATI.write_text("\n".join(testo(p, e, f"DTB3 di FRED fino al {tassi.index.max()}")) + "\n")
    c = e["condizioni"]
    print(f"prova 66b: condizioni {c} → {'passa' if e['passa'] else 'non passa'}; scritto {RISULTATI.name}")


if __name__ == "__main__":
    main()
