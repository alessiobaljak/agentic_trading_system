"""Prova 310 (TRECENTODECIMA.md, con «Chiuso prima del calcolo»): la rottura dell'escursione di ieri, in giornata, solo in acquisto.

Varianti fisse: A (20 monete, 1/20), B (A con la chiusura di ieri sopra la media delle 5), C (BTC ed ETH, 1/2, con il filtro di B).
Solo il periodo di sviluppo (``vault.pannello_sviluppo``). Prima il cancello sui soli conteggi: se fallisce non si calcola nessun rendimento.
Nessun numero casuale: il risultato si riproduce da commit e pannello.

Uso: python3 -m research.programma7.trecentodecima [cancello]
"""
from __future__ import annotations

import json
import math
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma5.strumenti import motore5 as m5
from research.programma6 import asticella as ast
from research.programma6 import seconda as sc
from research.programma6.trentesima import STABILI
from research.src import prove, vault

warnings.simplefilter("ignore", RuntimeWarning)
QUI = Path(__file__).parent
RIS = QUI / "risultati_trecentodecima"
ID = "trecentodecima"
ANNI = (2021, 2022, 2023, 2024)
N_MONETE, GIORNI_VOLUME, FRAZIONE, TOLLERANZA, FILTRO = 20, 30, 0.5, 1e-9, 5
SCARTO_SEVERO = 0.0010
FUORI = {x + "USDT" for x in STABILI} | {"USTUSDT", "BTCDOMUSDT", "DEFIUSDT"}
PESI = {"A": 1 / 20, "B": 1 / 20, "C": 1 / 2}
CONTEGGI = {"A": (2972, 2695, 2958, 2960), "B": (1598, 1228, 1518, 1499), "C": (171, 135, 162, 171)}
MINIMI = {"A": 2000, "B": 900, "C": 100}
PRIMO, ULTIMO = sc.giorno(2021, 1, 1), sc.giorno(2024, 12, 31)
LUNEDI = np.arange(sc.giorno(2021, 1, 4), sc.giorno(2024, 12, 23) + 1, 7)        # 208 settimane


def segnali(p: dict) -> dict:
    """Le maschere (giorni × monete) degli acquisti di A, B e C, e la soglia."""
    O, H, L, C, V, t0 = p["open"], p["high"], p["low"], p["close"], p["quote_volume"], p["t0"]
    T, S = C.shape
    nomi = np.array(p["simboli"])
    fuori = np.array([s in FUORI or s in p["non_monete"] for s in p["simboli"]])
    A, B, U = (np.zeros((T, S), bool) for _ in range(3))
    soglia = np.full((T, S), np.nan)
    for t in range(PRIMO - t0, ULTIMO - t0 + 1):
        w = V[t - GIORNI_VOLUME: t]
        ok = np.isfinite(w).all(0) & (np.nan_to_num(w) > 0).all(0) & ~fuori
        media = np.where(ok, np.nan_to_num(w).mean(0), -1.0)
        scelte = np.argsort(-media, kind="stable")[:N_MONETE]
        U[t, scelte[media[scelte] > 0]] = True
        esc = H[t - 1] - L[t - 1]
        soglia[t] = O[t] + FRAZIONE * esc
        A[t] = U[t] & (np.nan_to_num(esc) > 0) & np.isfinite(soglia[t]) & (H[t] >= soglia[t] * (1 - TOLLERANZA))
        B[t] = A[t] & (C[t - 1] > C[t - FILTRO: t].mean(0))
    Cm = B & np.isin(nomi, ["BTCUSDT", "ETHUSDT"])
    return {"A": A, "B": B, "C": Cm, "universo": U, "soglia": soglia}


def cancello(p: dict, s: dict) -> dict:
    t0 = p["t0"]
    anno = np.array([int(sc.data(t0 + t)[:4]) for t in range(len(p["close"]))])
    conti = {v: tuple(int(s[v][anno == a].sum()) for a in ANNI) for v in "ABC"}
    buchi = {m: int((~np.isfinite(p["close"][PRIMO - 31 - t0: ULTIMO - t0 + 1, p["simboli"].index(m)])).sum())
             for m in ("BTCUSDT", "ETHUSDT")}
    vault.controlla_serie(pd.Series(0.0, index=t0 + np.arange(len(p["close"]))))
    ok = all(conti[v] == CONTEGGI[v] and min(conti[v]) >= MINIMI[v] for v in "ABC") and not any(buchi.values())
    return {"conteggi": conti, "buchi_btc_eth": buchi, "passato": bool(ok)}


def operazioni(p: dict, s: dict, v: str) -> pd.DataFrame:
    """Una riga per acquisto: lordo, spese, funding e netto per unita' di peso (frazioni del nozionale d'ingresso)."""
    O, C, F, t0, nomi = p["open"], p["close"], p["funding"], p["t0"], p["simboli"]
    t, j = np.nonzero(s[v])
    prezzo = s["soglia"][t, j]
    domani = np.where(t + 1 <= ULTIMO - t0, O[np.minimum(t + 1, ULTIMO - t0), j], np.nan)
    alla_chiusura = ~np.isfinite(domani)
    uscita = np.where(alla_chiusura, C[t, j], domani)
    r = uscita / prezzo
    scarto = np.array([m5.scarto(nomi[k]) for k in j])
    d = pd.DataFrame({"giorno": t0 + t, "simbolo": [nomi[k] for k in j], "lordo": r - 1,
                      "spese": (sc.TAKER + scarto) * (1 + r), "funding": F[t, j],
                      "spese_severe": (sc.TAKER + SCARTO_SEVERO) + (sc.TAKER + scarto) * r,
                      "funding_severo": np.maximum(F[t, j], 0.0), "alla_chiusura": alla_chiusura,
                      "stimato": p["funding_stimato"][t, j]})
    d["netto"] = d["lordo"] - d["spese"] - d["funding"]
    d["severo"] = d["lordo"] - d["spese_severe"] - d["funding_severo"]
    assert np.isfinite(d[["netto", "severo"]].to_numpy()).all()
    return d


def giornaliera(d: pd.DataFrame, peso: float) -> pd.DataFrame:
    """La serie di ogni giorno sul capitale d'inizio giorno."""
    col = ["netto", "lordo", "spese", "funding", "severo", "spese_severe", "funding_severo"]
    g = d.groupby("giorno")[col].sum() * peso
    g["entrate"] = d.groupby("giorno").size()
    g = g.reindex(np.arange(PRIMO, ULTIMO + 1)).fillna(0.0)
    g.index.name = "giorno"
    vault.controlla_serie(g, "giorni")
    return g


def settimane(x: pd.Series) -> pd.Series:
    w = (1 + x).groupby(ast._lunedi(x.index)).prod() - 1
    w = w.reindex(LUNEDI)
    assert w.notna().all()
    w.index.name = "lunedi"
    vault.controlla_serie(w, "settimane")
    return w.rename("netto")


def composto(x) -> float:
    return float(np.prod(1 + np.asarray(x, float)) - 1)


def discesa(x) -> float:
    e = np.concatenate([[1.0], np.cumprod(1 + np.asarray(x, float))])
    return float((e / np.maximum.accumulate(e) - 1).min())


def sharpe(x, periodi: int) -> float:
    x = np.asarray(x, float)
    return float(x.mean() / x.std(ddof=1) * math.sqrt(periodi))


def t_e_probabilita(w: pd.Series) -> tuple:
    n = ast.te.numeri_settimana(w)
    rob = ast._robusto(w, n["settimane"], n["sharpe"], ast.RITARDI)
    return rob["t"], ast.probabilita_da_sola(n["sharpe"], rob["settimane_efficaci"], n["asimmetria"], n["curtosi"])


def misure(d: pd.DataFrame, g: pd.DataFrame, w: pd.Series, btc_mese: pd.Series) -> dict:
    date = pd.to_datetime(g.index.to_numpy() * 86400, unit="s")
    anno_w = pd.to_datetime(w.index.to_numpy() * 86400, unit="s").year
    per_anno = {}
    for a in ANNI:
        x = g[date.year == a]
        t, pr = t_e_probabilita(w[anno_w == a])
        per_anno[a] = {"netto_composto": composto(x["netto"]), "netto_somma": float(x["netto"].sum()),
                       "lordo": float(x["lordo"].sum()), "spese": float(x["spese"].sum()), "funding": float(x["funding"].sum()),
                       "severo_composto": composto(x["severo"]), "severo_somma": float(x["severo"].sum()),
                       "entrate": int(x["entrate"].sum()), "discesa": discesa(x["netto"]), "t_robusto": t, "probabilita": pr,
                       "sharpe_365": sharpe(x["netto"], 365)}
    mese = (1 + g["netto"]).groupby(date.to_period("M")).prod() - 1
    b = btc_mese.reindex(mese.index)
    assert b.notna().all()
    mesi = {n: {"mesi": int(m.sum()), "medio": float(mese[m].mean()), "somma": float(mese[m].sum()), "positivi": int((mese[m] > 0).sum())}
            for n, m in (("btc_sale", b > 0), ("btc_scende", b <= 0))}
    senza = w.drop(w.nlargest(5).index)
    vinte, perse = d["netto"][d["netto"] > 0], d["netto"][d["netto"] <= 0]
    return {"entrate": int(len(d)), "composto": composto(g["netto"]), "annuo_settimane": float(w.mean() * 52),
            "somma": float(g["netto"].sum()), "lordo": float(g["lordo"].sum()), "spese": float(g["spese"].sum()),
            "funding": float(g["funding"].sum()), "severo_composto": composto(g["severo"]), "severo_somma": float(g["severo"].sum()),
            "severo_spese": float(g["spese_severe"].sum()), "severo_funding": float(g["funding_severo"].sum()),
            "sharpe_365": sharpe(g["netto"], 365), "sharpe_52": sharpe(w, 52), "discesa": discesa(g["netto"]),
            "discesa_settimanale": discesa(w), "senza_5_settimane": {"composto": composto(senza), "annuo": float(senza.mean() * 52),
                                                                    "composto_con_le_5": composto(w)},
            "mesi": mesi, "per_anno": per_anno,
            "per_operazione": {"lordo": float(d["lordo"].mean()), "spese": float(d["spese"].mean()), "funding": float(d["funding"].mean()),
                               "netto": float(d["netto"].mean()), "vinte": float((d["netto"] > 0).mean()),
                               "vincita_media": float(vinte.mean()), "perdita_media": float(perse.mean())},
            "operazioni_al_giorno": float(len(d) / len(g)), "uscite_alla_chiusura": int(d["alla_chiusura"].sum()),
            "funding_stimato": int(d["stimato"].sum()),
            "piu_grande": {k: (str(d.loc[i, "simbolo"]), sc.data(int(d.loc[i, "giorno"])), float(d.loc[i, "lordo"]))
                           for k, i in (("vincita", d["lordo"].idxmax()), ("perdita", d["lordo"].idxmin()))}}


def durata_ore(p: dict, s: dict, v: str) -> float:
    """Ore medie di tenuta: dall'ora del primo tocco (candele a 1 ora) alle 00:00; solo i giorni con 24 ore."""
    t0, ore_tot, n = p["t0"], 0.0, 0
    for j in np.flatnonzero(s[v].any(0)):
        base, _, _ = sc.simbolo_base(p["simboli"][j], p.get("rilanci"))
        o = vault.ore_sviluppo(base)
        if not len(o):
            continue
        g, h, hi = o.index.to_numpy() // 24, o.index.to_numpy() % 24, o["high"].to_numpy()
        for t in np.flatnonzero(s[v][:, j]):
            m = g == t0 + t
            w = np.flatnonzero(hi[m] >= s["soglia"][t, j] * (1 - TOLLERANZA))
            if m.sum() == 24 and len(w):
                ore_tot += 24 - (h[m][w[0]] + 0.5)
                n += 1
    return ore_tot / n


def main() -> None:
    p = vault.pannello_sviluppo()
    s = segnali(p)
    c = cancello(p, s)
    print("cancello:", c)
    if not c["passato"]:
        raise SystemExit("cancello fallito: nessun rendimento calcolato")
    if "cancello" in sys.argv[1:]:
        return
    registro = prove.CARTELLA / f"{ID}.csv"
    if registro.exists() and (~pd.read_csv(registro)["esito"].str.match("NON ESEGUITA|ERRORE")).any():
        raise SystemExit("la prova e' gia' registrata: non si riscrive")
    par = {v: {"variante": v, "monete": "BTC, ETH" if v == "C" else "prime 20 per volume medio a 30 giorni",
               "peso": PESI[v], "frazione_escursione": FRAZIONE, "filtro_media_5": v != "A",
               "uscita": "apertura del giorno dopo", "stop": None, "commissione": sc.TAKER, "scarto": "motore5.scarto",
               "periodo": "2021-01-01 / 2024-12-31"} for v in "ABC"}
    RIS.mkdir(exist_ok=True)
    try:
        j = p["simboli"].index("BTCUSDT")
        btc = pd.Series(p["close"][:, j], index=pd.to_datetime((p["t0"] + np.arange(len(p["close"]))) * 86400, unit="s"))
        fine_mese = btc.groupby(btc.index.to_period("M")).last()
        btc_mese = fine_mese / fine_mese.shift(1) - 1
        ris, serie = {}, {}
        for v in "ABC":
            d = operazioni(p, s, v)
            g = giornaliera(d, PESI[v])
            w = settimane(g["netto"])
            serie[f"310 {v}"] = w
            ris[v] = misure(d, g, w, btc_mese)
            ris[v]["ore_di_tenuta"] = durata_ore(p, s, v)
            g.to_csv(RIS / f"giorni_{v}.csv.gz")
            w.to_frame().to_csv(RIS / f"settimane_{v}.csv.gz")
            d.set_index("giorno").to_csv(RIS / f"operazioni_{v}.csv.gz")
        e = ast.esame(serie, list(serie))
        for v in "ABC":
            x = e["candidate"][f"310 {v}"]                       # solo le voci della prova 310
            ris[v]["esame"] = x["in_vigore"]
            ris[v]["regola_di_prima_non_ufficiale"] = x["non_ufficiali"]["regola_fino_al_29_dicembre"]
    except Exception as errore:
        for v in "ABC":
            prove.registra(ID, v, par[v], "giornaliera", 0, {}, "ERRORE", repr(errore)[:200])
        raise
    (RIS / "esame.json").write_text(json.dumps({"cancello": c, "varianti": ris}, ensure_ascii=False, indent=1) + "\n")
    for v in "ABC":
        r = ris[v]
        ev = r["esame"]
        prove.registra(ID, v, par[v], "giornaliera", r["entrate"],
                       {k: r[k] for k in ("composto", "annuo_settimane", "lordo", "spese", "funding", "severo_composto",
                                          "sharpe_365", "discesa")} | {"t_robusto": ev["t"], "probabilita": ev["probabilita"]},
                       ev["esito"], "codice non ancora committato: il commit e' quello delle regole")
    for v in "ABC":
        r, ev = ris[v], ris[v]["esame"]
        print(v, f"n={r['entrate']} composto={r['composto']:+.3f} somma={r['somma']:+.3f} lordo={r['lordo']:+.3f} spese={r['spese']:.3f} "
                 f"funding={r['funding']:+.3f} severo={r['severo_composto']:+.3f} sh365={r['sharpe_365']:.2f} dd={r['discesa']:.3f} "
                 f"t={ev['t']:.2f} p={ev['probabilita']:.2f} {ev['esito']}")
        print("  anni composto", {a: round(x["netto_composto"], 3) for a, x in r["per_anno"].items()},
              "severo", {a: round(x["severo_composto"], 3) for a, x in r["per_anno"].items()})
        print("  esame anni", {a: round(x, 3) for a, x in ev["per_anno"].items()}, "senza5", r["senza_5_settimane"], "mesi", r["mesi"])


if __name__ == "__main__":
    main()
