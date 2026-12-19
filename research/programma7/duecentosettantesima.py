"""Prova 270 (GB1): G1, G11 e G1 neutra (prove 57, 69 e 88) su Bybit, con le candele di un giorno, il controvalore e il funding di Bybit.

Regole: `DUECENTOSETTANTESIMA.md`. Solo i file 2020-2024 di `ops/results/bybit/` (il 2025 e il 2026 sono il periodo chiuso).
Il codice delle tre prove originali (`prima.py`, `tredicesima.py`, `ventiseiesima.py`, `ventiquattresima.py` del programma 7) e' usato tal quale:
cambia solo il pannello. Bybit non ha le candele a 1 ora: le variazioni di peso sono a mercato (scritto nel rapporto).
Uso: python3 -m research.programma7.duecentosettantesima
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma5.strumenti import motore5 as m5
from research.programma6 import asticella as ast
from research.programma6 import cinquantaseiesima as cs
from research.programma6 import ottava as ot
from research.programma6 import seconda as sc
from research.programma6 import sesta as se
from research.programma6 import terza as te
from research.programma6 import ventiquattresima as vq
from research.programma6.esclusi import ESCLUSI
from research.programma7 import prima as pr
from research.programma7 import tredicesima as t13
from research.programma7 import ventiquattresima as f5n
from research.src import prove, vault

QUI = Path(__file__).parent
RIS = QUI / "risultati_duecentosettantesima"
BYBIT = QUI.parents[1] / "ops" / "results" / "bybit"
ID = "duecentosettantesima"
ANNI = (2020, 2021, 2022, 2023, 2024)
TAKER_BYBIT = 0.00055
SCALA300 = 1.5            # i pesi delle prove originali sono al 200% (ogni lato 100%): 1,5 = 300%
SEME = 0                  # nessun elemento casuale (il bootstrap dell'esame ha il suo seme fisso)
STABILI = ("USDCUSDT", "BUSDUSDT", "FDUSDUSDT", "USDEUSDT", "TUSDUSDT", "DAIUSDT", "USDPUSDT", "USD1USDT", "PYUSDUSDT")   # monete stabili: fuori


def commit() -> str:
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()


def pannello_bybit(anni: tuple = ANNI, fine: int | None = None) -> dict:
    """Il pannello giornaliero di Bybit (stesso formato di `seconda.pannello`), solo 2020-2024, senza monete stabili ne' non-monete."""
    c = pd.concat([pd.read_csv(BYBIT / f"candele_{a}.csv.gz") for a in anni], ignore_index=True)
    fine = vault.GIORNO_FINE if fine is None else fine      # i valori di prima: 2020-2024, fino al 31 dicembre 2024
    c["giorno"] = c["ts"] // 86_400_000
    c = c[c["giorno"] <= fine].drop_duplicates(["simbolo", "giorno"], keep="last")
    fu = pd.concat([pd.read_csv(BYBIT / f"funding_{a}.csv.gz") for a in anni], ignore_index=True)     # niente funding_1970
    fu = fu[fu["ts"] > 1_500_000_000_000].drop_duplicates(["simbolo", "ts"])
    fu["tenuta"] = (fu["ts"] // 60_000 - 1) // 1440
    somme = fu.groupby(["simbolo", "tenuta"])["tasso"].sum()
    fuori = set(ESCLUSI) | set(STABILI)
    simboli = sorted(s for s in c["simbolo"].unique() if s not in fuori)
    t0, t1 = int(c["giorno"].min()), int(fine)
    T = t1 - t0 + 1
    P = {k: np.full((T, len(simboli)), np.nan) for k in ("open", "high", "low", "close", "quote_volume")}
    F = np.zeros((T, len(simboli)))
    riempiti = np.zeros((T, len(simboli)), bool)
    gc = {s: g for s, g in c.groupby("simbolo")}
    for j, s in enumerate(simboli):
        g = gc[s]
        r = g["giorno"].to_numpy() - t0
        for k, col in (("open", "apertura"), ("high", "massimo"), ("low", "minimo"), ("close", "chiusura"), ("quote_volume", "controvalore")):
            P[k][r, j] = g[col].to_numpy()
        giorni = np.arange(T) + t0
        col = np.zeros(T)
        coperti = np.zeros(T, bool)
        if s in somme.index.get_level_values(0):
            f = somme.loc[s]
            f = f[(f.index >= t0) & (f.index <= t1)]
            col[f.index.to_numpy() - t0] = f.to_numpy()
            coperti = (giorni >= f.index.min()) & (giorni <= f.index.max())
        c_ok = np.isfinite(P["close"][:, j])
        zero = c_ok & (np.nan_to_num(P["quote_volume"][:, j]) == 0)
        F[:, j] = np.where(zero, 0.0, sc.riempi_funding(col, c_ok, coperti))
        riempiti[:, j] = c_ok & ~zero & ~coperti
    return {"t0": t0, "simboli": simboli, **P, "funding": F, "funding_riempito": riempiti}


def unisci_rilanci(pb: dict) -> dict:
    """Binance: il vecchio BNX e il vecchio TLM uniti ai nuovi (in memoria), come prima del 27 novembre (controllo della prova 269)."""
    s = pb["simboli"]
    p = dict(pb)
    for nuovo, vecchio in (("BNXUSDT", "BNXUSDT_prima_del_2023-02-22"), ("TLMUSDT", "TLMUSDT_prima_del_2023-03-29")):
        a, b = s.index(nuovo), s.index(vecchio)
        for k in ("open", "high", "low", "close", "quote_volume"):
            v = p[k].copy()
            v[:, a] = np.where(np.isfinite(v[:, a]), v[:, a], v[:, b])
            v[:, b] = np.nan
            p[k] = v
        f = p["funding"].copy()
        f[:, a] = f[:, a] + f[:, b]
        f[:, b] = 0
        p["funding"] = f
    return p


def costi_bybit(simboli) -> np.ndarray:
    return np.array([TAKER_BYBIT + m5.scarto(s) for s in simboli])


def calcola(pan: dict, costo: np.ndarray, scala: float, ore_di=None) -> dict:
    """G1, G11 e G1N giorno per giorno (codice delle prove 57, 69 e 88). ``ore_di`` None: variazioni a mercato; altrimenti a limite come le prove.
    Restituisce {nome: DataFrame dei giorni con i conti}, il pannello settimanale, i giorni, e i pesi."""
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    ultimo = int(ps["lunedi"][-1]) + 6
    giorni = np.arange(se.INIZIO, ultimo + 1, dtype=np.int64)
    idx = giorni - pan["t0"]
    Ud = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
    sig = ot.sigma_30(pan, idx)
    W1 = vq.pesi_banda(np.where(np.isfinite(sig), -se.funding_7(pan, idx), np.nan), Ud, sig)
    W11 = vq.pesi_banda(np.where(np.isfinite(sig), t13.segnale_fresco(pan, idx, Ud), np.nan), Ud, sig)
    beta = f5n.beta_delle_monete(pan, Ud, idx)
    WN = f5n.scala_neutra(W1, beta)[0]
    R, F = sc.rendimenti(pan)[idx], np.nan_to_num(pan["funding"][idx])
    out, pesi = {}, {}
    for nome, W in (("G1", W1), ("G11", W11), ("G1N", WN)):
        W = W * scala
        g = te.conto(W, R, F, costo)
        if ore_di is not None:
            g["spese"] = cs.spese_a_limite(W, R, giorni, pan["simboli"], costo, ore_di=ore_di)[0]
            g["netto"] = g["lordo"] - g["spese"] - g["funding"]
            g["netto_doppio"] = g["lordo"] - 2 * g["spese"] - g["funding"]
        g["giorno"] = giorni
        out[nome] = g
        pesi[nome] = W
    return {"giorni": out, "ps": ps, "giorni_idx": giorni, "W": pesi}


def serie_giorni(g: pd.DataFrame) -> pd.Series:
    return pd.Series(g["netto"].to_numpy(), index=g["giorno"].to_numpy())


def settimane(g: pd.DataFrame) -> pd.DataFrame:
    return pr.per_settimana(g, g["giorno"].to_numpy())


def misure_giorni(r: pd.Series) -> dict:
    """Sul conto composto giorno per giorno: guadagno l'anno, Sharpe su 365 giorni, discesa a fine giorno, ogni anno."""
    x = r.to_numpy()
    cap = np.cumprod(1 + x)
    anni = pd.to_datetime(r.index.to_numpy() * 86400, unit="s").year
    n = len(x)
    picco = np.maximum.accumulate(np.concatenate([[1.0], cap]))[1:]
    sd = x.std(ddof=1)
    return {"giorni": n, "rendimento_composto": float(cap[-1] - 1), "annuo_composto": float(cap[-1] ** (365 / n) - 1), "annuo_somma": float(x.mean() * 365),
            "sharpe_365": float(x.mean() / sd * np.sqrt(365)) if sd > 0 else 0.0, "discesa_fine_giorno": float((cap / picco - 1).min()),
            "per_anno_composto": {int(a): float(np.prod(1 + x[anni == a]) - 1) for a in sorted(set(anni))},
            "per_anno_somma": {int(a): float(x[anni == a].sum()) for a in sorted(set(anni))}}


def salva(g: pd.DataFrame, nome: str, dal: int) -> None:
    r = g["netto"].to_numpy()
    pd.DataFrame({"giorno": g["giorno"].to_numpy(), "rendimento": r, "capitale_fine_giorno": np.cumprod(1 + r)}).to_csv(RIS / f"giorni_{nome}.csv.gz", index=False)


def main() -> int:
    RIS.mkdir(parents=True, exist_ok=True)
    cm = commit()
    out = {"commit": cm}
    # ---- controllo: lo stesso codice con i dati di Binance (200%, a limite) contro i file delle tre prove originali ----
    pb = vault.pannello_sviluppo()
    cb = sc.costi_moneta(pb["simboli"])
    orig = {"G1": pd.read_csv(QUI / "risultati_prima" / "giorni_G1.csv.gz"),
            "G11": pd.read_csv(QUI / "risultati_tredicesima" / "settimane_G11.csv.gz", index_col=0),
            "G1N": pd.read_csv(QUI / "risultati_ventiseiesima" / "settimane_G1N.csv.gz", index_col=0)}
    ctrl = {}
    ww = pd.read_csv(QUI / "risultati_prima" / "settimane_G1_mercato.csv.gz", index_col=0)
    for etichetta, pan_c in (("pannello", pb), ("rilanci_uniti", unisci_rilanci(pb))):
        cc = sc.costi_moneta(pan_c["simboli"])
        r0 = calcola(pan_c, cc, 1.0, ore_di=vault.ore_sviluppo)
        rm0 = calcola(pan_c, cc, 1.0, ore_di=None)
        for nome in ("G1", "G11", "G1N"):
            g = r0["giorni"][nome]
            confronti = {}
            for col in ("lordo", "funding", "spese", "netto"):
                if nome == "G1":
                    o = orig["G1"].set_index("giorno")[col]
                    m = g.set_index("giorno")[col]
                    liv = "giorni"
                else:
                    o = orig[nome][col]
                    m = settimane(g)[col]
                    liv = "settimane"
                ci = m.index.intersection(o.index)
                d = (m.loc[ci] - o.loc[ci]).abs()
                confronti[col] = {"livello": liv, "in_comune": int(len(ci)), "differenza_max": float(d.max()), "con_differenza_sopra_1e-9": int((d > 1e-9).sum()),
                                  "primo": int(d[d > 1e-9].index.min()) if (d > 1e-9).any() else None, "ultimo": int(d[d > 1e-9].index.max()) if (d > 1e-9).any() else None,
                                  "somma_mia": float(m.loc[ci].sum()), "somma_orig": float(o.loc[ci].sum()),
                                  "corr": float(np.corrcoef(m.loc[ci], o.loc[ci])[0, 1])}
            c = {"componenti": confronti}
            if nome == "G1":      # a mercato contro settimane_G1_mercato (nessun dato a 1 ora di mezzo)
                sm = settimane(rm0["giorni"]["G1"])
                ci = sm.index.intersection(ww.index)
                c["mercato_contro_settimane_G1_mercato"] = {col: {"differenza_max": float((sm.loc[ci, col] - ww.loc[ci, col]).abs().max()),
                                                                  "con_differenza_sopra_1e-9": int(((sm.loc[ci, col] - ww.loc[ci, col]).abs() > 1e-9).sum())}
                                                            for col in ("lordo", "funding", "spese", "netto")} | {"settimane": int(len(ci))}
            ctrl[f"{nome}_{etichetta}"] = c
            prove.registra(ID, f"C0_controllo_{nome}_{etichetta}", {"dati": f"Binance sviluppo, {etichetta}", "scala": 1.0, "esecuzione": "limite"}, confronti["netto"]["livello"],
                           confronti["netto"]["in_comune"], c, "controllo di parita' con la prova originale", seme=SEME, commit=cm)
    out["controllo_binance"] = ctrl
    # ---- Binance a 300%: a limite (come le prove) e a mercato (stessa esecuzione di Bybit) ----
    bl = calcola(pb, cb, SCALA300, ore_di=vault.ore_sviluppo)
    bm = calcola(pb, cb, SCALA300, ore_di=None)
    # ---- Bybit a 300%, a mercato ----
    pan = pannello_bybit()
    costo = costi_bybit(pan["simboli"])
    by = calcola(pan, costo, SCALA300, ore_di=None)
    ps = by["ps"]
    n = ps["U"].sum(axis=1)
    anni_l = pd.to_datetime(ps["lunedi"] * 86400, unit="s").year
    uni = {int(a): {"media": float(n[anni_l == a].mean()), "minimo": int(n[anni_l == a].min()), "massimo": int(n[anni_l == a].max())} for a in sorted(set(anni_l))}
    sotto = int(((anni_l == 2021) & (n < 60)).sum())
    tot21 = int((anni_l == 2021).sum())
    out["universo"] = {"per_anno": uni, "lunedi_2021": tot21, "lunedi_2021_sotto_60": sotto}
    giudica_dal = sc.giorno(2022, 1, 3) if sotto > tot21 / 2 else sc.giorno(2021, 1, 4)
    out["giudicato_dal"] = sc.data(giudica_dal)
    bsim = set(pb["simboli"])
    mancanti = {}
    for nome in ("G1", "G11", "G1N"):
        W = by["W"][nome]
        scelte = np.flatnonzero((W != 0).any(axis=0))
        nomi = [pan["simboli"][j] for j in scelte]
        senza = [s for s in nomi if s not in bsim]
        quota = float(np.abs(W[:, [pan["simboli"].index(s) for s in senza]]).sum() / np.abs(W).sum()) if senza else 0.0
        mancanti[nome] = {"scelte_almeno_una_volta": len(nomi), "senza_perpetuo_binance_per_nome": len(senza), "quota_del_peso_assoluto": quota, "nomi": senza}
    out["monete_senza_binance"] = mancanti
    out["universo_nomi_senza_binance"] = sorted({pan["simboli"][j] for j in np.flatnonzero(ps["U"].any(axis=0))} - bsim)
    # ---- esame e confronti ----
    ultimo_lunedi = int(ps["lunedi"][-1])
    serie_m, soli = ast.mazzo(None)
    serie_m = {k_: s_[s_.index <= ultimo_lunedi] for k_, s_ in serie_m.items()}
    nome_n = lambda k: f"270 {k}"
    btc_j = pan["simboli"].index("BTCUSDT")
    btc_s = pd.Series(te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)["R"][:, btc_j], index=ps["lunedi"])
    cand, nuove, info = {}, {}, {}
    for v in ("G1", "G11", "G1N"):
        gb, gl, gm = by["giorni"][v], bl["giorni"][v], bm["giorni"][v]
        salva(gb, v, giudica_dal)
        rb = serie_giorni(gb)
        rl, rm = serie_giorni(gl), serie_giorni(gm)
        rb, rl, rm = (s[s.index >= giudica_dal] for s in (rb, rl, rm))
        sw = settimane(gb)
        sj = sw[sw.index >= giudica_dal]
        x = sj["netto"]
        dj = sj
        b_ = btc_s.reindex(dj.index).fillna(0.0).to_numpy()
        coef, *_ = np.linalg.lstsq(np.vstack([np.ones(len(b_)), b_]).T, dj["netto"].to_numpy(), rcond=None)
        e = {"intero": te.numeri_settimana(dj["netto"]), "boot": sc.bootstrap_blocchi(dj["netto"].to_numpy(), blocco=4), "costi_doppi": float(dj["netto_doppio"].mean()),
             "spese_annue": float(dj["spese"].mean() * 52), "funding_annuo": float(dj["funding"].mean() * 52), "lordo_annuo": float(dj["lordo"].mean() * 52),
             "extra_btc_annuo": float(coef[0] * 52), "beta_btc": float(coef[1]), "giro_medio_settimana": float(dj["giro"].mean() * 7)}
        wsl = settimane(gl)
        info[v] = {"bybit": misure_giorni(rb), "bybit_settimane": {"annuo": float(x.mean() * 52), "per_anno_somma": ast.per_anno(x), "per_anno_composto": ast.per_anno_composto(x)},
                   "esame_terza": e, "binance_limite": misure_giorni(rl), "binance_mercato": misure_giorni(rm),
                   "binance_limite_spese_annue": float(wsl[wsl.index >= giudica_dal]["spese"].mean() * 52)}
        for k, rr in (("limite", rl), ("mercato", rm)):
            ci = rb.index.intersection(rr.index)
            wk = (ci.to_numpy() + 3) // 7
            info[v][f"con_binance_{k}"] = {"giorni": int(len(ci)), "correlazione_giorni": float(np.corrcoef(rb.loc[ci], rr.loc[ci])[0, 1]),
                                           "correlazione_settimane": float(np.corrcoef(*[pd.Series(s.loc[ci].to_numpy()).groupby(wk).sum() for s in (rb, rr)])[0, 1]),
                                           "miscela_meta_meta": misure_giorni(0.5 * rb.loc[ci] + 0.5 * rr.loc[ci])}
        cand[nome_n(v)] = {**te.numeri_settimana(x), "annuo": float(x.mean() * 52), "per_anno": ast.per_anno(x)}
        nuove[nome_n(v)] = x
    ex = ast.esame(nuove, cand, base=(serie_m, soli))
    dj_ = lambda o: o.item() if hasattr(o, "item") else str(o)
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=dj_))
    for v in ("G1", "G11", "G1N"):
        iv = ex["candidate"][nome_n(v)]["in_vigore"]
        info[v]["esame_in_vigore"] = {q: iv.get(q) for q in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno", "settimane_usate")}
        info[v]["non_ufficiali_regola_27_nov"] = ex["candidate"][nome_n(v)]["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"]
        m = info[v]["bybit"]
        prove.registra(ID, v, {"esposizione": "300%", "scala_pesi": SCALA300, "universo": 100, "storia_min": te.STORIA_MIN, "volume_min": sc.VOLUME_MIN, "taker": TAKER_BYBIT,
                               "esecuzione": "a mercato (Bybit senza candele a 1 ora)", "stabili_fuori": list(STABILI), "giudicato_dal": out["giudicato_dal"], "dati": "Bybit 2020-2024"},
                       "giornaliero (conti per settimana, 00:00 UTC)", m["giorni"],
                       {"annuo_composto": m["annuo_composto"], "sharpe_365": m["sharpe_365"], "dd": m["discesa_fine_giorno"], "per_anno_composto": m["per_anno_composto"],
                        "t": iv.get("t"), "p": iv.get("probabilita"), "corr_binance_limite": info[v]["con_binance_limite"]["correlazione_giorni"]},
                       str(iv.get("esito")), note=f"giudicato dal {out['giudicato_dal']}; solo sviluppo", seme=SEME, commit=cm)
    out["varianti"] = info
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, default=dj_))
    print("controllo Binance:", {k: {col: (x["con_differenza_sopra_1e-9"], f"{x['differenza_max']:.0e}") for col, x in c["componenti"].items()} for k, c in ctrl.items()})
    print("universo:", {a: round(x["media"], 1) for a, x in uni.items()}, "lunedi 2021 sotto 60:", sotto, "/", tot21, "dal", out["giudicato_dal"])
    for v in ("G1", "G11", "G1N"):
        i = info[v]
        a, b, e = i["bybit"], i["binance_limite"], i["esame_in_vigore"]
        print(f"{v} Bybit: annuo {a['annuo_composto']:+.1%} sharpe {a['sharpe_365']:.2f} dd {a['discesa_fine_giorno']:.1%} anni {({k: round(x, 2) for k, x in a['per_anno_composto'].items()})} t {e['t']:.2f} p {e['probabilita']:.2f} {e['esito']}")
        print(f"   Binance limite: annuo {b['annuo_composto']:+.1%} sharpe {b['sharpe_365']:.2f} dd {b['discesa_fine_giorno']:.1%}; corr {i['con_binance_limite']['correlazione_giorni']:.2f}; meta-meta sharpe {i['con_binance_limite']['miscela_meta_meta']['sharpe_365']:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
