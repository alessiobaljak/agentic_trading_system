"""Prova 314: ribilancio di fine giornata dei fondi a leva sulla volatilità, su VIXY (regole: REGOLE.md; letture: AMBIGUITA.md).

    python3 -m stock.ricerca.prova_314.prova --controllo   # solo dati e conteggi, nessun rendimento
    python3 -m stock.ricerca.prova_314.prova               # versioni A, B, C (registrate in varianti.csv), lettura, informazioni
Seme 314. Dati fino al 31/12/2024.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E

QUI = Path(__file__).parent
D = DATI / "p314"
SEME, GIRI = 314, 1000
CAPITALE = 10_000.0
SCARTO = 0.0005
SEC, FINRA, FINRA_MAX, REGISTRO_SCAMBI = 20.60e-6, 0.000166, 8.30, 0.000003
ASTA, PRESTITO = 0.0043, 0.03
VERSIONI = {"A": {"soglia": 0.04, "notte": False}, "B": {"soglia": 0.02, "notte": False}, "C": {"soglia": 0.04, "notte": True}}


# ------------------------------------------------------------------ dati
def leggi() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Una riga per giorno di borsa del calendario 2016-2024; minuti grezzi per il controllo."""
    cal = pd.read_csv(D / "calendario.csv")
    cal["date"] = pd.to_datetime(cal["date"])
    cal = cal[(cal.date >= "2016-01-04") & (cal.date <= "2024-12-31")].set_index("date")
    giorni = cal.index
    fine = cal["close"].str.slice(0, 2).astype(int) * 60 + cal["close"].str.slice(3, 5).astype(int)
    t = pd.DataFrame(index=giorni)
    t["mezza"] = fine < 960
    for nome in ("raw", "all"):
        m = pd.read_parquet(D / f"VIXY_1min_{nome}.parquet")
        vault.controlla_serie(m)
        m["data"] = m.index.tz_localize(None).normalize()
        m["mi"] = m.index.hour * 60 + m.index.minute
        m = m[m.mi < m.data.map(fine)]                        # sola seduta regolare del giorno
        n = "g" if nome == "raw" else "r"                     # g grezzo, r rettificato

        def primo(da, a, col="Open"):
            return m[(m.mi >= da) & (m.mi <= a)].groupby("data")[col].first()

        def ultimo(da, a, col="Close"):
            return m[(m.mi >= da) & (m.mi <= a)].groupby("data")[col].last()

        t[n + "_1529"] = ultimo(570, 929)
        t[n + "_chiusura"] = ultimo(570, 959)
        t[n + "_apertura"] = primo(570, 959)
        t[n + "_entrata"] = primo(931, 958)
        t[n + "_uscita"] = primo(959, 959).reindex(giorni).fillna(ultimo(570, 958))
        if nome == "raw":
            t["n_minuti"] = m.groupby("data").size()
            t["min_1529"] = ultimo(570, 929, "mi")
            t["min_entrata"] = primo(931, 958, "mi")
            t["min_uscita"] = primo(959, 959, "mi")
            t["minimo"] = m.groupby("data")["Low"].min()
            t["minimo_1530"] = m[m.mi <= 930].groupby("data")["Low"].min()
    t["ieri"] = t["r_chiusura"].shift(1)
    t["x"] = t["r_1529"] / t["ieri"] - 1
    t["valido"] = (~t.mezza) & t[["x", "g_entrata", "g_uscita"]].notna().all(axis=1)
    return t, cal


def controllo(t: pd.DataFrame) -> None:
    L = ["# Prova 314: controllo dei dati (nessun rendimento di strategia)", ""]
    L.append(f"* giorni di borsa {len(t)}, mezze giornate {int(t.mezza.sum())}, giorni senza barre {int(t.n_minuti.isna().sum())}, sedute intere valide {int(t.valido.sum())}")
    L.append(f"* sedute intere non valide {[str(i.date()) for i in t[(~t.mezza) & (~t.valido)].index]}")
    v = t[t.valido]
    L.append(f"* senza il minuto 15:29: {int((v.min_1529 < 929).sum())}; entrata dopo le 15:31: {int((v.min_entrata > 931).sum())}; uscita senza il minuto 15:59: {int(v.min_uscita.isna().sum())}")
    L.append(f"* minuti per seduta intera, mediana per anno: {t[~t.mezza].groupby(t[~t.mezza].index.year).n_minuti.median().astype(int).to_dict()}")
    fatt = (t.r_chiusura / t.g_chiusura).round(4)
    salti = (fatt / fatt.shift(1) - 1).abs()
    L.append(f"* cambi del rapporto rettificato/grezzo (raggruppamenti): {[(str(i.date()), round(float(fatt.shift(1)[i] / fatt[i]), 3)) for i in salti[salti > 0.01].index]}")
    diff = ((v.r_uscita / v.r_entrata) - (v.g_uscita / v.g_entrata)).abs()
    L.append(f"* differenza grezzo/rettificato sul movimento 15:31-15:59: massimo {float(diff.max()):.5f}")
    L.append(f"* prezzo grezzo di entrata: minimo {v.g_entrata.min():.2f}, massimo {v.g_entrata.max():.2f}")
    L.append(f"* movimenti x oltre il 20% in valore assoluto: {[(str(i.date()), round(float(a), 3)) for i, a in v.x[v.x.abs() > 0.20].items()]}")
    for s in (0.04, 0.02):
        a = v[v.x.abs() >= s]
        L.append(f"* soglia {s:.0%}: {len(a)} giorni ({int((a.x > 0).sum())} in salita, {int((a.x < 0).sum())} in discesa), per anno {a.groupby(a.index.year).size().to_dict()}")
    h = pd.read_parquet(D / "VIXY_30min.parquet")
    L.append(f"* file a mezz'ora dello scout: righe {len(h)}, ultima data {h.index.max() if isinstance(h.index, pd.DatetimeIndex) else list(h.columns)}")
    (QUI / "controllo_dati.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L)[:3500])


# ------------------------------------------------------------------ conto
def tasse(azioni: float, valore: float, vende: bool) -> float:
    c = azioni * REGISTRO_SCAMBI
    if vende:
        c += valore * SEC + min(azioni * FINRA, FINRA_MAX)
    return c


def gamba(conto, lato, p0_g, p1_g, rend, scarto, asta_chiusura=False):
    """Una posizione: quote intere al prezzo grezzo p0_g, movimento `rend`. Rende (guadagno netto, lordo, spese, azioni, valore)."""
    q = math.floor(conto / p0_g)
    if q < 1:
        return 0.0, 0.0, 0.0, 0, 0.0
    v0 = q * p0_g
    v1 = v0 * (1 + rend)
    lordo = lato * (v1 - v0)
    spese = scarto * (v0 + v1) + tasse(q, v0, lato < 0) + tasse(q, v1, lato > 0) + (ASTA * q if asta_chiusura else 0.0)
    return lordo - spese, lordo, spese, q, v0


def simula(t: pd.DataFrame, c: np.ndarray, lato: np.ndarray, notte: bool, scarto=SCARTO, prestito=PRESTITO) -> dict:
    n = len(t)
    ge, gu, gc = t.g_entrata.to_numpy(), t.g_uscita.to_numpy(), None
    gs = t.g_uscita.to_numpy()
    ru, ra = t.r_uscita.to_numpy(), t.r_apertura.to_numpy()
    date = t.index
    conto = CAPITALE
    r = np.zeros(n)
    righe, aperta, non_apribili, chiusure_forzate, margine_min = [], None, 0, 0, np.inf
    for i in range(n):
        inizio = conto
        guadagno = 0.0
        interesse = c[i] * inizio
        if aperta is not None:                                  # notte di C: si chiude all'apertura di oggi
            lato_n, q, p0_g, p0_r, lordo_g, spese_g = aperta
            rend = ra[i] / p0_r - 1
            v0 = q * p0_g
            v1 = v0 * (1 + rend)
            lordo = lato_n * (v1 - v0)
            spese = scarto * (v0 + v1) + tasse(q, v0, lato_n < 0) + tasse(q, v1, lato_n > 0) + ASTA * q
            if lato_n < 0:
                spese += prestito * v0 * (date[i] - date[i - 1]).days / 365
                prezzo = p0_g * (1 + rend)
                minimo = q * max(5.0, 0.30 * prezzo) if prezzo >= 5 else q * max(2.5, prezzo)
                rapporto = (inizio - (v1 - v0)) / minimo
                margine_min = min(margine_min, rapporto)
                chiusure_forzate += int(rapporto < 1)
            else:
                interesse = 0.0
            guadagno += lordo - spese
            righe.append({"giorno": date[i], "gamba": "notte", "lato": lato_n, "lordo": lordo / v0, "netto": (lordo - spese) / v0, "spese": spese})
            aperta = None
        if lato[i] != 0:
            disp = inizio + guadagno
            g, lordo, spese, q, v0 = gamba(disp, lato[i], ge[i], gu[i], gu[i] / ge[i] - 1, scarto)
            if q == 0:
                non_apribili += 1
            else:
                guadagno += g
                righe.append({"giorno": date[i], "gamba": "giorno", "lato": lato[i], "lordo": lordo / v0, "netto": g / v0, "spese": spese})
                if notte and i < n - 1:
                    q2 = math.floor((inizio + guadagno) / gs[i])
                    if q2 >= 1:
                        aperta = (-lato[i], q2, gs[i], ru[i], 0.0, 0.0)
                    else:
                        non_apribili += 1
        conto = max(inizio + guadagno + interesse, 0.0)
        r[i] = conto / inizio - 1
    op = pd.DataFrame(righe, columns=["giorno", "gamba", "lato", "lordo", "netto", "spese"])
    return {"r": pd.Series(r, index=date), "op": op, "non_apribili": non_apribili, "chiusure_forzate": chiusure_forzate,
            "margine_min": None if not np.isfinite(margine_min) else float(margine_min), "finale": conto}


def segnale(t: pd.DataFrame, soglia: float) -> np.ndarray:
    return np.where(t.valido & (t.x.abs() >= soglia), np.sign(t.x.fillna(0.0)), 0.0)


# ------------------------------------------------------------------ misure
def discesa(x: pd.Series) -> float:
    eq = np.concatenate([[1.0], np.cumprod(1 + x.to_numpy())])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def annuo(x: pd.Series) -> float:
    return float(np.prod(1 + x.to_numpy()) ** (E.GIORNI / len(x)) - 1)


def criterio(x, spy) -> bool:
    return annuo(x) > annuo(spy) and discesa(x) >= discesa(spy)


def valuta(nome, sim, spy, c, sharpe_v, sharpe_d) -> dict:
    x = sim["r"]
    es = E.esame(x, spy, contanti=c, sharpe_versioni=sharpe_v, n_versioni=3)
    diff = x - spy
    ed = E.esame(diff, sharpe_versioni=sharpe_d, n_versioni=3)
    iv, m = es["in_vigore"], es["misure"]
    n_cap = min(iv["giorni_efficaci"], m["giorni"])
    mb = es["confronto_spy"]["misure"]
    p_spy_cap = E.prob_non_fortuna(m["sharpe"], n_cap, m["asimmetria"], m["curtosi"], soglia_annua=mb["sharpe"])
    t_cap = m["sharpe"] * math.sqrt(n_cap / E.GIORNI)
    anni_comp = {int(a): float((1 + g).prod() - (1 + c[g.index]).prod()) for a, g in x.groupby(x.index.year)}
    op = sim["op"]
    g = giudizio(es)
    return {"variante": nome, "operazioni": len(op), "operazioni_giorno": int((op.gamba == "giorno").sum()), "comprate": int(((op.gamba == "giorno") & (op.lato > 0)).sum()),
            "vendute": int(((op.gamba == "giorno") & (op.lato < 0)).sum()), "non_apribili": sim["non_apribili"], "annuo": annuo(x), "discesa": discesa(x),
            "sharpe_252": E.sharpe(x), "sharpe_oltre": m["sharpe"], "spese": float(op.spese.sum()), "finale": float(sim["finale"]),
            "lordo_medio_op": float(op.lordo.mean()) if len(op) else 0.0, "netto_medio_op": float(op.netto.mean()) if len(op) else 0.0,
            "spy_annuo": annuo(spy), "spy_discesa": discesa(spy), "spy_sharpe_252": E.sharpe(spy), "spy_sharpe_oltre": mb["sharpe"], "criterio": criterio(x, spy),
            "p_spy": es["confronto_spy"]["probabilita_di_battere_lo_spy"], "p_spy_tetto": p_spy_cap,
            "p_diff": ed["esame"]["sconto"]["probabilita"], "p_diff_senza_sconto": ed["in_vigore"]["probabilita"], "sharpe_diff": ed["misure"]["sharpe"],
            "p_esame": es["esame"]["sconto"]["probabilita"], "t": iv["t_robusto"], "t_tetto": t_cap, "n_eff": iv["giorni_efficaci"], "giorni": m["giorni"],
            "anni_somma": es["per_anno"], "anni_composto_oltre": anni_comp, "anni_conto": es["per_anno_composto"] and {int(a): float((1 + g2).prod() - 1) for a, g2 in x.groupby(x.index.year)},
            "anni_spy": {int(a): float((1 + g2).prod() - 1) for a, g2 in spy.groupby(spy.index.year)},
            "operazioni_per_anno": op[op.gamba == "giorno"].groupby(op.giorno.dt.year).size().to_dict(),
            "anni_perdita_composto": [a for a, v in anni_comp.items() if not v > 0], "giudizio": g, "chiusure_forzate": sim["chiusure_forzate"], "margine_min": sim["margine_min"],
            "peggior_giorno": [str(x.idxmin().date()), float(x.min())]}


def rimescolato(t, c, spy, veri: np.ndarray, notte: bool) -> int:
    rng = np.random.default_rng(SEME)
    anni = t.index.year.to_numpy()
    gruppi = []
    for a in np.unique(anni):
        idx = np.where((anni == a) & t.valido.to_numpy())[0]
        v = veri[anni == a]
        gruppi.append((idx, int((v > 0).sum()), int((v < 0).sum())))
    passati = 0
    for _ in range(GIRI):
        lato = np.zeros(len(t))
        for idx, su, giu in gruppi:
            s = rng.choice(idx, size=su + giu, replace=False)          # in ordine casuale: i primi `su` comprati
            lato[s[:su]] = 1.0
            lato[s[su:]] = -1.0
        passati += int(criterio(simula(t, c, lato, notte)["r"], spy))
    return passati


# ------------------------------------------------------------------ registro
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta", "commit", "seme", "giorni", "operazioni", "annuo", "discesa", "sharpe_252", "spese",
           "criterio", "p_spy", "p_diff", "p_esame", "t", "anni_in_perdita", "rimescolato_su_1000", "esito", "note"]


def registra(riga: dict) -> None:
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    with f.open("a", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


def base_riga(nome):
    par = json.dumps(VERSIONI[nome])
    com = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 314, "variante": nome, "parametri": par,
            "impronta": hashlib.sha1(par.encode()).hexdigest()[:10], "commit": com + " (codice non ancora salvato)", "seme": SEME}


def principale() -> None:
    t, _ = leggi()
    c = contanti_giornalieri(t.index)
    s = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)["Adj Close"]
    spy = vault.taglia(s).pct_change().reindex(t.index)
    assert spy.notna().all(), "mancano giorni di SPY"
    vault.controlla_serie(t)
    try:
        sim = {n: simula(t, c.to_numpy(), segnale(t, v["soglia"]), v["notte"]) for n, v in VERSIONI.items()}
        sharpe_v = [E.sharpe(sim[n]["r"] - c) for n in VERSIONI]
        sharpe_d = [E.sharpe(sim[n]["r"] - spy) for n in VERSIONI]
    except Exception:
        for n in VERSIONI:
            registra({**base_riga(n), "esito": "FALLITA", "note": traceback.format_exc(limit=2).replace("\n", " | ")[:300]})
        raise
    out = {}
    for n, v in VERSIONI.items():
        try:
            r = valuta(n, sim[n], spy, c, sharpe_v, sharpe_d)
            r["rimescolato"] = rimescolato(t, c.to_numpy(), spy, segnale(t, v["soglia"]), v["notte"])
        except Exception:
            registra({**base_riga(n), "esito": "FALLITA", "note": traceback.format_exc(limit=2).replace("\n", " | ")[:300]})
            raise
        r["lettura"] = {"1_criterio": r["criterio"], "2_probabilita": bool(r["p_spy_tetto"] >= 0.80 and r["p_diff"] >= 0.80),
                        "3_rimescolato": r["rimescolato"] <= 50, "4_esame": r["giudizio"]["passa"]}
        out[n] = r
        registra({**base_riga(n), **{k: (round(r[k], 4) if isinstance(r[k], float) else r[k]) for k in ("giorni", "operazioni", "annuo", "discesa", "sharpe_252", "spese",
                                                                                                        "criterio", "p_spy", "p_diff", "p_esame", "t")},
                  "anni_in_perdita": " ".join(map(str, r["giudizio"]["anni_in_perdita"])), "rimescolato_su_1000": r["rimescolato"],
                  "esito": r["giudizio"]["scritta"], "note": "fissata" if n == "A" else ""})
    pd.DataFrame({**{n: sim[n]["r"] for n in sim}, "SPY": spy, "contanti": c}).to_csv(QUI / "rendimenti_giornalieri.csv")
    for n in sim:
        sim[n]["op"].to_csv(QUI / f"operazioni_{n}.csv", index=False)
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    informazioni(t, c, spy)
    for n, r in out.items():
        print(f"{n}: op {r['operazioni']} annuo {r['annuo']:.2%} disc {r['discesa']:.1%} sh {r['sharpe_252']:.2f} spese {r['spese']:.0f} | SPY {r['spy_annuo']:.2%} {r['spy_discesa']:.1%}")
        print(f"   crit {r['criterio']} pspy {r['p_spy']:.3f}/{r['p_spy_tetto']:.3f} pdiff {r['p_diff']:.3f} pes {r['p_esame']:.3f} t {r['t']:.2f}/{r['t_tetto']:.2f} mesc {r['rimescolato']} "
              f"lordo/op {r['lordo_medio_op']:.3%} anni {r['giudizio']['anni_in_perdita']} comp {r['anni_perdita_composto']}")


def informazioni(t, c, spy) -> None:
    """Non cambiano l'esito: scarto doppio, lati separati, prestito, periodi, blocco delle vendite allo scoperto."""
    ca = c.to_numpy()
    out = {}

    def riassunto(sim):
        x = sim["r"]
        return {"annuo": annuo(x), "discesa": discesa(x), "sharpe_252": E.sharpe(x), "criterio": criterio(x, spy), "operazioni": len(sim["op"]),
                "anni_perdita_somma": [int(a) for a, g in (x - c).groupby(x.index.year) if not g.mean() > 0]}

    for n, v in VERSIONI.items():
        lato = segnale(t, v["soglia"])
        casi = {"scarto_doppio": simula(t, ca, lato, v["notte"], scarto=2 * SCARTO), "scarto_zero": simula(t, ca, lato, v["notte"], scarto=0.0),
                "solo_comprato": simula(t, ca, np.where(lato > 0, lato, 0.0), v["notte"]), "solo_venduto": simula(t, ca, np.where(lato < 0, lato, 0.0), v["notte"])}
        if v["notte"]:
            casi["prestito_zero"] = simula(t, ca, lato, True, prestito=0.0)
            casi["prestito_cinque_volte"] = simula(t, ca, lato, True, prestito=5 * PRESTITO)
        out[n] = {k: riassunto(s) for k, s in casi.items()}
    lato = segnale(t, 0.04)
    a = simula(t, ca, lato, False)
    op = a["op"]
    for nome, taglio in (("27feb2018", "2018-02-27"), ("26ott2020", "2020-10-26")):
        for quando, sel in (("prima", a["r"].index < taglio), ("dopo", a["r"].index >= taglio)):
            x, s, k = a["r"][sel], spy[sel], c[sel]
            o = op[(op.giorno < taglio) if quando == "prima" else (op.giorno >= taglio)]
            out[f"A_{quando}_{nome}"] = {"annuo": annuo(x), "discesa": discesa(x), "spy_annuo": annuo(s), "operazioni": len(o), "lordo_medio_op": float(o.lordo.mean()),
                                         "netto_medio_op": float(o.netto.mean()), "annuo_oltre_somma": float((x - k).mean() * 252)}
    for nome, sel in (("comprato", op.lato > 0), ("venduto", op.lato < 0)):
        out[f"A_operazioni_{nome}"] = {"n": int(sel.sum()), "lordo_medio": float(op[sel].lordo.mean()), "netto_medio": float(op[sel].netto.mean()),
                                        "in_guadagno": float((op[sel].netto > 0).mean())}
    ordinate = op.netto.sort_values(ascending=False)
    senza = lato.copy()
    migliori = set(op.loc[ordinate.index[:10], "giorno"])
    senza[t.index.isin(migliori)] = 0.0
    out["A_senza_10_migliori"] = riassunto(simula(t, ca, senza, False))
    prec = t.r_chiusura.shift(1)
    # blocco delle vendite allo scoperto: minimo del giorno (fino alle 15:30) o di ieri sotto il -10% dalla chiusura prima (grezzo riportato al rettificato)
    fatt = t.r_chiusura / t.g_chiusura
    oggi = (t.minimo_1530 * fatt) / prec - 1 <= -0.10
    ieri = ((t.minimo * fatt) / prec - 1 <= -0.10).shift(1, fill_value=False)
    blocco = (oggi | ieri).to_numpy() & (lato < 0)
    out["A_blocco_scoperto"] = {"vendite_toccate": int(blocco.sum()), "vendite": int((lato < 0).sum()), **riassunto(simula(t, ca, np.where(blocco, 0.0, lato), False))}
    (QUI / "informazioni.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")


if __name__ == "__main__":
    if "--controllo" in sys.argv:
        controllo(leggi()[0])
    else:
        principale()
