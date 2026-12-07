"""Prova 181: le monete che si somigliano per il testo (CENTOTTANTUNESIMA.md, regole 930e8162).

Prima: python3 -m research.programma7.centottantunesima_dati   (scarica le descrizioni, piano, si riprende da solo)
Poi:   python3 -m research.programma7.centottantunesima
Scrive in research/programma7/risultati_centottantunesima/ e in research/trials/centottantunesima.csv.
Letture delle regole: nel RISULTATI_CENTOTTANTUNESIMA.md, ultima sezione.
"""
from __future__ import annotations

import html
import json
import re
import subprocess
import time
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_centottantunesima"
P6 = QUI.parent / "programma6"
DESC = QUI.parent / "data" / "p7_181_descrizioni.json"
CAPF = QUI / "risultati_capitale_finale"
ID = "centottantunesima"
SEME = 181
VICINI = 5
GIORNI = 5
MODELLO = "sentence-transformers/all-MiniLM-L6-v2"
MIN_MONETE = 10
TETTO = 0.10
N_ESTRAZIONI = 20
ULTIMO_LUNEDI = None            # l'ultimo lunedi' con la settimana intera nel pannello


def commit() -> str:
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def conv(o):
    if isinstance(o, np.generic):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


def testo_di(c: dict) -> str:
    d = re.sub(r"<[^>]+>", " ", html.unescape(c.get("description") or ""))
    d = re.sub(r"\s+", " ", d).strip()
    cat = ", ".join(c.get("categories") or [])
    return f"{d} Categories: {cat}".strip() if d else ""


def vicini_dal_testo(testi: list, ids: list) -> np.ndarray:
    """Per ogni moneta le VICINI monete piu' simili (coseno), senza se' stessa e senza le monete con lo stesso id CoinGecko."""
    from sentence_transformers import SentenceTransformer
    m = SentenceTransformer(MODELLO)
    E = m.encode(testi, normalize_embeddings=True, batch_size=32, show_progress_bar=False)
    S = E @ E.T
    n = len(testi)
    stesso = np.array([[ids[i] == ids[j] for j in range(n)] for i in range(n)])
    S = np.where(stesso, -np.inf, S)
    NB = np.argsort(-S, axis=1, kind="stable")[:, :VICINI]
    return NB, S


def vicini_a_caso(n: int, ids: list, rng) -> np.ndarray:
    NB = np.zeros((n, VICINI), int)
    for i in range(n):
        ok = np.array([j for j in range(n) if ids[j] != ids[i]])
        NB[i] = rng.choice(ok, size=VICINI, replace=False)
    return NB


def segnale(NB: np.ndarray, r5: np.ndarray, U: np.ndarray, colonne: np.ndarray) -> np.ndarray:
    """r5: (settimane x monete del pannello); NB indici dentro `colonne`. Ritardo = media vicini - propria, tolta la media dell'universo."""
    W, S = r5.shape
    out = np.full((W, S), np.nan)
    for k in range(W):
        x = r5[k]
        u = U[k] & np.isfinite(x)
        if u.sum() == 0:
            continue
        x = x - x[u].mean()                                           # media delle monete dell'universo tolta
        xv = x[colonne]
        nb = xv[NB]                                                   # (n x VICINI)
        with np.errstate(all="ignore"):
            med = np.nanmean(np.where(np.isfinite(nb), nb, np.nan), axis=1)
        out[k, colonne] = med - xv
    return out


def pesi(S: np.ndarray, U: np.ndarray, idonee: np.ndarray) -> np.ndarray:
    W = np.zeros(S.shape)
    ok = U & np.isfinite(S) & idonee[None, :]
    for k in range(S.shape[0]):
        j = np.flatnonzero(ok[k])
        if len(j) < MIN_MONETE:
            continue
        q = len(j) // 5
        o = j[np.argsort(S[k, j], kind="stable")]
        W[k, o[-q:]] = min(0.5 / q, TETTO)
        W[k, o[:q]] = -min(0.5 / q, TETTO)
    return W


def lordo_annuo(x: pd.Series) -> float:
    return float(np.prod(1 + x) ** (52 / len(x)) - 1)


def comp_anni(x: pd.Series) -> dict:
    anno = pd.to_datetime(x.index.to_numpy() * 86400, unit="s").year
    return {int(a): float(np.prod(1 + x[anno == a]) - 1) for a in sorted(set(anno))}


def sharpe_sett(x) -> float:
    x = np.asarray(x, float)
    return float(x.mean() / x.std(ddof=1) * np.sqrt(52))


def regr(y: np.ndarray, x: np.ndarray) -> dict:
    b = np.polyfit(x, y, 1)
    res = y - (b[0] * x + b[1])
    sd = res.std(ddof=2)
    return {"beta": float(b[0]), "intercetta_sett": float(b[1]), "t_intercetta": float(b[1] / (sd / np.sqrt(len(y)))),
            "sharpe_dopo": float(b[1] / sd * np.sqrt(52))}


def main() -> int:
    from scipy import stats
    from research.programma6 import asticella as ast, seconda as sc, terza as te
    from research.src import prove
    RIS.mkdir(exist_ok=True)
    t0, cm = time.time(), commit()
    log = lambda s: print(s, flush=True)
    cache = json.loads(DESC.read_text())
    mappa, coins = cache["mappa"], cache["coins"]
    pan = sc.pannello()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    simboli = pan["simboli"]
    lun = ps["lunedi"]
    sel = (lun >= sc.giorno(2021, 1, 4)) & (lun <= sc.giorno(2026, 11, 30))
    lun, U, R, F = lun[sel], ps["U"][sel], ps["R"][sel], ps["F"][sel]
    idx = lun - pan["t0"]
    C = pan["close"]
    with np.errstate(all="ignore"):
        r5 = C[idx - 1] / C[idx - 1 - GIORNI] - 1
    # monete con testo
    col, ids, testi = [], [], []
    for s in simboli:
        i = mappa.get(s)
        if i and i in coins:
            t = testo_di(coins[i])
            if t:
                col.append(simboli.index(s))
                ids.append(i)
                testi.append(t)
    col = np.array(col)
    idonee = np.zeros(len(simboli), bool)
    idonee[col] = True
    ever = ps["U"].any(axis=0)
    n_ever = int(ever.sum())
    log(f"monete mai nell'universo {n_ever}, con testo {int(idonee[ever].sum())}, settimane {len(lun)}")
    NB, Sim = vicini_dal_testo(testi, ids)
    costo = sc.costi_moneta(simboli)

    def run(NBx):
        S = segnale(NBx, r5, U, col)
        W = pesi(S, U, idonee)
        d = te.conto(W, R, F, costo)
        d.index = lun
        return d, W

    def misure(d: pd.DataFrame) -> dict:
        x = d["netto"]
        return {**te.numeri_settimana(x), "annuo": lordo_annuo(x), "per_anno": comp_anni(x)}

    # ---------- esempi di gruppi ----------
    nome_di = [mappa[simboli[c]] for c in col]
    esempi = []
    for s in ["BTCUSDT", "ETHUSDT", "SOLUSDT", "DOGEUSDT", "UNIUSDT", "LINKUSDT", "FETUSDT", "AAVEUSDT", "SANDUSDT", "XRPUSDT"]:
        if s in simboli and simboli.index(s) in set(col):
            k = int(np.flatnonzero(col == simboli.index(s))[0])
            esempi.append(f"{s}: " + ", ".join(simboli[col[j]].replace("USDT", "") for j in NB[k]))
    (RIS / "gruppi_esempi.txt").write_text("\n".join(esempi) + "\n")
    pd.DataFrame({"simbolo": [simboli[c] for c in col], "id": ids,
                  "vicini": [" ".join(simboli[col[j]].replace("USDT", "") for j in NB[k]) for k in range(len(col))]}).to_csv(RIS / "gruppi_tutti.csv", index=False)
    # ---------- A ----------
    parA = {"vicini": VICINI, "giorni": GIORNI, "modello": MODELLO, "tenuta": "settimana", "quinti": 5, "tetto": TETTO, "min_monete": MIN_MONETE,
            "periodo": "2021-01-04..2026-11-30 (ultimo lunedi' con settimana intera)", "monete_con_testo": int(len(col))}
    try:
        dA, WA = run(NB)
    except Exception as ex:  # noqa: BLE001
        prove.registra(ID, "A", parA, "settimana", 0, {"errore": repr(ex)}, "ERRORE", note="variante interrotta da un errore", seme=SEME, commit=cm)
        raise
    misA = misure(dA)
    dA.to_csv(RIS / "settimane_A.csv.gz")
    log(f"[A] {time.time() - t0:.0f}s sharpe {misA['sharpe']:.2f} annuo {100 * misA['annuo']:+.1f}%")
    # ---------- B: 20 estrazioni ----------
    dB, misB = [], []
    for e in range(N_ESTRAZIONI):
        nome = f"B_estrazione_{e + 1:02d}"
        parB = {"vicini": VICINI, "giorni": GIORNI, "vicini_a_caso": True, "seme_estrazione": SEME * 100 + e, "tenuta": "settimana", "quinti": 5,
                "tetto": TETTO, "periodo": parA["periodo"], "monete_con_testo": int(len(col))}
        try:
            rng = np.random.default_rng(SEME * 100 + e)
            d, _ = run(vicini_a_caso(len(col), ids, rng))
            dB.append(d)
            m = misure(d)
            misB.append(m)
            prove.registra(ID, nome, parB, "settimana", len(d), {"annuo": m["annuo"], "sharpe": m["sharpe"], "per_anno": m["per_anno"],
                           "discesa_max": m["discesa_max"]},
                           "CONTROLLO", note="vicini a caso (placebo), non e' una famiglia", seme=SEME * 100 + e, commit=cm)
        except Exception as ex:  # noqa: BLE001
            prove.registra(ID, nome, parB, "settimana", 0, {"errore": repr(ex)}, "ERRORE", note="estrazione interrotta da un errore", seme=SEME * 100 + e, commit=cm)
            log(f"[{nome}] ERRORE {ex!r}")
    netB = pd.concat([d["netto"] for d in dB], axis=1).mean(axis=1)           # media delle 20 estrazioni, settimana per settimana
    sharpe_B_estr = [m["sharpe"] for m in misB]
    annuo_B_estr = [m["annuo"] for m in misB]
    annuo_B_media = float(np.mean(annuo_B_estr))
    sharpe_B_serie = sharpe_sett(netB)
    # ---------- esame in vigore per A ----------
    ex = ast.esame({"181 A": dA["netto"]}, {"181 A": misA})
    cA = ex["candidate"]["181 A"]["in_vigore"]
    # ---------- criteri in piu' ----------
    g = pd.read_csv(CAPF / "giorni_G1_G1.csv.gz").set_index("giorno")["capitale_inizio_giorno_senza_stop"]
    g1 = pd.Series({int(m): float(g.get(m + 7) / g.get(m) - 1) for m in lun if (m in g.index and (m + 7) in g.index)})
    g1s = pd.read_csv(CAPF / "settimane_G1_G1_con_stop.csv.gz", index_col=0)["netto"]
    f5 = pd.read_csv(P6 / "risultati_controllo_parita" / "settimane_F5.csv.gz", index_col=0)["netto"]
    mercato = pd.Series(np.array([np.nanmean(R[k][U[k]]) for k in range(len(lun))]), index=lun)
    a = dA["netto"]
    c = a.index.intersection(g1.index)
    xa, xg = a.loc[c].to_numpy(), g1.loc[c].to_numpy()

    def cor(mask):
        if mask.sum() < 5:
            return {"n": int(mask.sum()), "pearson": None, "spearman": None}
        return {"n": int(mask.sum()), "pearson": float(np.corrcoef(xa[mask], xg[mask])[0, 1]),
                "spearman": float(stats.spearmanr(xa[mask], xg[mask])[0])}
    mk = mercato.loc[c].to_numpy()
    cr = {"tutte": cor(np.ones(len(c), bool)), "settimane_G1_perde": cor(xg < 0), "mercato_sopra_5pc": cor(mk > 0.05)}
    cs = a.index.intersection(g1s.index)
    cr["con_G1_con_stop_tutte"] = {"n": int(len(cs)), "pearson": float(np.corrcoef(a.loc[cs], g1s.loc[cs])[0, 1])}
    d_g1 = regr(xa, xg)
    cf = a.index.intersection(f5.index)
    d_f5 = regr(a.loc[cf].to_numpy(), f5.loc[cf].to_numpy())
    mix = 0.5 * xa + 0.5 * xg
    miscela = {"sharpe_G1": sharpe_sett(xg), "sharpe_miscela_50_50": sharpe_sett(mix), "sharpe_A": sharpe_sett(xa),
               "annuo_G1": lordo_annuo(pd.Series(xg)), "annuo_miscela": lordo_annuo(pd.Series(mix))}
    lato = {"long_annuo_semplice": float(dA["long"].mean() * 52), "short_annuo_semplice": float(dA["short"].mean() * 52),
            "lordo_annuo": float(dA["lordo"].mean() * 52), "spese_annue": float(dA["spese"].mean() * 52), "funding_annuo": float(dA["funding"].mean() * 52),
            "giro_medio_settimana": float(dA["giro"].mean()), "monete_medie_in_posizione": float(dA["monete"].mean())}
    anno = pd.to_datetime(a.index.to_numpy() * 86400, unit="s").year
    meta = {}
    for nome_, m_ in (("2021-2023", anno <= 2023), ("2024-2026", anno >= 2024)):
        y = a[m_]
        meta[nome_] = {"settimane": int(len(y)), "annuo_composto": lordo_annuo(y), "sharpe": sharpe_sett(y),
                       "B_annuo_medio": float(np.mean([lordo_annuo(d["netto"][m_]) for d in dB]))}
    # placebo: A deve battere B di almeno meta' del proprio rendimento
    placebo = {"annuo_A": misA["annuo"], "annuo_B_media_delle_estrazioni": annuo_B_media, "annuo_B_della_media_delle_serie": lordo_annuo(netB),
               "A_meno_B": misA["annuo"] - annuo_B_media, "mezza_A": 0.5 * misA["annuo"],
               "A_batte_B_di_meta": bool(misA["annuo"] > 0 and misA["annuo"] - annuo_B_media >= 0.5 * misA["annuo"]),
               "sharpe_A": misA["sharpe"], "sharpe_B_estrazioni_min_mediana_max": [float(np.min(sharpe_B_estr)), float(np.median(sharpe_B_estr)), float(np.max(sharpe_B_estr))],
               "A_sopra_quante_estrazioni_su_20": int(sum(misA["sharpe"] > s for s in sharpe_B_estr))}
    corr_ok = bool(cr["tutte"]["pearson"] is not None and abs(cr["tutte"]["pearson"]) < 0.3)
    out = {"commit": cm, "monete_con_testo": int(len(col)), "monete_mai_nell_universo": n_ever, "settimane": int(len(a)),
           "A": {**{k: v for k, v in misA.items()}, "esame_in_vigore": cA, "non_ufficiali": ex["candidate"]["181 A"]["non_ufficiali"],
                 "gruppo_famiglia": ex["candidate"]["181 A"]["gruppo"], "mazzo": {k: ex["in_vigore"][k] for k in ("famiglie", "in_v", "deviazione_v")}},
           "lati_e_costi": lato, "per_meta": meta, "placebo": placebo, "correlazione_G1": cr, "corr_ok_sotto_0_3": corr_ok,
           "dopo_G1": d_g1, "dopo_F5": d_f5, "miscela_G1": miscela, "B_media_serie": {"sharpe": sharpe_B_serie, "annuo": lordo_annuo(netB)}}
    (RIS / "esame.json").write_text(json.dumps(out, indent=1, default=conv))
    pd.DataFrame({"B_media_20": netB}).to_csv(RIS / "settimane_B_media.csv.gz")
    prove.registra(ID, "A", parA, "settimana", len(dA),
                   {"annuo": misA["annuo"], "sharpe": misA["sharpe"], "t": cA["t"], "probabilita": cA["probabilita"], "per_anno": misA["per_anno"],
                    "ogni_anno_positivo": cA["ogni_anno_positivo"], "corr_G1": cr["tutte"]["pearson"], "sharpe_dopo_G1": d_g1["sharpe_dopo"],
                    "t_dopo_G1": d_g1["t_intercetta"], "sharpe_dopo_F5": d_f5["sharpe_dopo"], "spese_annue": lato["spese_annue"]},
                   cA["esito"], note="costi del motore ufficiale, a mercato", seme=SEME, commit=cm)
    prove.registra(ID, "B_media", {"estrazioni": N_ESTRAZIONI, "seme_base": SEME * 100}, "settimana", len(netB),
                   {"annuo_medio_estrazioni": annuo_B_media, "sharpe_media_serie": sharpe_B_serie, "A_batte_B_di_meta": placebo["A_batte_B_di_meta"]},
                   "CONTROLLO", note="riassunto delle 20 estrazioni a caso", seme=SEME * 100, commit=cm)
    log(f"[fatto] {time.time() - t0:.0f}s")
    log(f"A: {cA['esito']} | t {cA['t']:.2f} prob {cA['probabilita']:.2f} | annuo {100 * misA['annuo']:+.1f}% sharpe {misA['sharpe']:.2f} | anni {misA['per_anno']}")
    log(f"B media {100 * annuo_B_media:+.1f}% | A batte B di meta: {placebo['A_batte_B_di_meta']} | corr G1 {cr['tutte']['pearson']:.2f} | dopo G1 {d_g1['sharpe_dopo']:.2f} (t {d_g1['t_intercetta']:.1f}) dopo F5 {d_f5['sharpe_dopo']:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
