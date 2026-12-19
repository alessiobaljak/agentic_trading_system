"""Prova 269 (FB5): F5 (prova 24, `programma6/ventiquattresima.py`) su Bybit, con le candele di un giorno, il controvalore e il funding di Bybit.

Regole: `DUECENTOSESSANTANOVESIMA.md`. Solo i file 2020-2024 di `ops/results/bybit/` (il 2025 e il 2026 sono il periodo chiuso).
Uso: python3 -m research.programma7.duecentosessantanovesima
"""
from __future__ import annotations

import gzip
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma5.strumenti import motore5 as m5
from research.programma6 import asticella as ast
from research.programma6 import ottava as ot
from research.programma6 import seconda as sc
from research.programma6 import sesta as se
from research.programma6 import terza as te
from research.programma6 import ventiquattresima as v24
from research.programma6.esclusi import ESCLUSI
from research.src import prove, vault

QUI = Path(__file__).parent
RIS = QUI / "risultati_duecentosessantanovesima"
BYBIT = QUI.parents[1] / "ops" / "results" / "bybit"
ID = "duecentosessantanovesima"
ANNI = (2020, 2021, 2022, 2023, 2024)
TAKER_BYBIT = 0.00055
STORIA_BYBIT = 30          # regole: «almeno 30 giorni di storia»
SEME = 0                   # nessun elemento casuale (il bootstrap dell'esame ha il suo seme fisso, 2026)
# il confronto con F5 su Binance (control di parita'): la prova 24 usa STORIA_MIN di terza (200 giorni)


def commit() -> str:
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()


def pannello_bybit() -> dict:
    """Il pannello giornaliero di Bybit (stesso formato di `seconda.pannello`), solo 2020-2024."""
    c = pd.concat([pd.read_csv(BYBIT / f"candele_{a}.csv.gz") for a in ANNI], ignore_index=True)
    c["giorno"] = c["ts"] // 86_400_000
    c = c[c["giorno"] <= vault.GIORNO_FINE].drop_duplicates(["simbolo", "giorno"], keep="last")
    fu = pd.concat([pd.read_csv(BYBIT / f"funding_{a}.csv.gz") for a in ANNI], ignore_index=True)     # niente funding_1970
    fu = fu[fu["ts"] > 1_500_000_000_000].drop_duplicates(["simbolo", "ts"])
    fu["tenuta"] = (fu["ts"] // 60_000 - 1) // 1440
    somme = fu.groupby(["simbolo", "tenuta"])["tasso"].sum()
    simboli = sorted(s for s in c["simbolo"].unique() if s not in ESCLUSI)
    t0, t1 = int(c["giorno"].min()), int(vault.GIORNO_FINE)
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
            # coperti: dal primo all'ultimo giorno di tenuta con un regolamento (come i mesi coperti dell'archivio di Binance)
            coperti = (giorni >= f.index.min()) & (giorni <= f.index.max())
        c_ok = np.isfinite(P["close"][:, j])
        zero = c_ok & (np.nan_to_num(P["quote_volume"][:, j]) == 0)
        F[:, j] = np.where(zero, 0.0, sc.riempi_funding(col, c_ok, coperti))
        riempiti[:, j] = c_ok & ~zero & ~coperti
    return {"t0": t0, "simboli": simboli, **P, "funding": F, "funding_riempito": riempiti}


def costi_bybit(simboli) -> np.ndarray:
    return np.array([TAKER_BYBIT + m5.scarto(s) for s in simboli])


def f5(pan: dict, costo: np.ndarray, storia: int, scala: float = 1.0) -> tuple:
    """F5 passo per passo come `ventiquattresima.esegui`; `scala` moltiplica i pesi (1 = 200%, 1,5 = 300%)."""
    vecchia = te.STORIA_MIN
    te.STORIA_MIN = storia
    try:
        ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    finally:
        te.STORIA_MIN = vecchia
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    ct = np.where(np.isfinite(sig), -se.funding_7(pan, lun), np.nan)
    Wt = v24.pesi_banda(ct, ps["U"], sig) * scala
    df = te.conto(Wt, ps["R"], ps["F"], costo)
    df.index = ps["lunedi"]
    return df, ps, Wt


def conto_universo(ps: dict) -> dict:
    """Monete nell'universo (per lunedi'): media e minimo per anno, e quanti lunedi' del 2021 sotto 60."""
    n = ps["U"].sum(axis=1)
    anni = pd.to_datetime(ps["lunedi"] * 86400, unit="s").year
    out = {int(a): {"media": float(n[anni == a].mean()), "minimo": int(n[anni == a].min()), "massimo": int(n[anni == a].max())} for a in sorted(set(anni))}
    return {"per_anno": out, "lunedi_2021": int((anni == 2021).sum()), "lunedi_2021_sotto_60": int(((anni == 2021) & (n < 60)).sum())}


def misure(x: pd.Series) -> dict:
    n = te.numeri_settimana(x)
    comp = ast.per_anno_composto(x)
    return {**n, "rendimento_composto": float(np.prod(1 + x.to_numpy()) - 1), "per_anno_somma": ast.per_anno(x), "per_anno_composto": comp}


def main() -> int:
    RIS.mkdir(parents=True, exist_ok=True)
    cm = commit()
    ultimo_lunedi = vault.GIORNO_FINE - 6
    out = {"commit": cm}
    # ---- controllo: lo stesso codice con i dati di Binance (sviluppo) contro settimane_F5 della prova 24 ----
    pb = vault.pannello_sviluppo()
    dfb, psb, _ = f5(pb, sc.costi_moneta(pb["simboli"]), te.STORIA_MIN)
    rif = pd.read_csv(QUI.parent / "programma6" / "risultati_controllo_parita" / "settimane_F5.csv.gz", index_col=0)
    c_idx = dfb.index.intersection(rif.index)
    dif = (dfb.loc[c_idx, "netto"] - rif.loc[c_idx, "netto"])
    ctrl = {"settimane_mie": len(dfb), "settimane_riferimento": len(rif), "in_comune": len(c_idx), "solo_mie": int(len(dfb.index.difference(rif.index))),
            "solo_rif": int(len(rif.index.difference(dfb.index))), "differenza_max_assoluta": float(dif.abs().max()),
            "settimane_con_differenza_sopra_1e-9": int((dif.abs() > 1e-9).sum()), "correlazione": float(np.corrcoef(dfb.loc[c_idx, "netto"], rif.loc[c_idx, "netto"])[0, 1]),
            "media_settimanale_mia": float(dfb.loc[c_idx, "netto"].mean()), "media_settimanale_rif": float(rif.loc[c_idx, "netto"].mean()),
            "differenze_prime": {int(k): float(v) for k, v in dif[dif.abs() > 1e-9].head(8).items()}}
    out["controllo_binance"] = ctrl
    prove.registra(ID, "C0_controllo_binance", {"dati": "Binance pannello sviluppo", "scala_pesi": 1.0, "storia_min": te.STORIA_MIN}, "settimanale (lunedi'-domenica)", len(c_idx),
                   {"diff_max": ctrl["differenza_max_assoluta"], "corr": ctrl["correlazione"], "settimane_diverse": ctrl["settimane_con_differenza_sopra_1e-9"]},
                   "controllo di parita' con settimane_F5 (prova 24)", seme=SEME, commit=cm)
    # ---- Bybit ----
    pan = pannello_bybit()
    costo = costi_bybit(pan["simboli"])
    sett, info = {}, {}
    for v, sca in (("A", 1.0), ("B", 1.5)):
        df, ps, Wt = f5(pan, costo, STORIA_BYBIT, sca)
        df.to_csv(RIS / f"settimane_{v}.csv.gz")
        sett[v] = df
        if v == "A":
            uni = conto_universo(ps)
            out["universo"] = uni
            simb = ps["simboli"]
            usate = sorted({simb[j] for j in np.flatnonzero(ps["U"].any(axis=0))})
            out["simboli_nell_universo_almeno_una_volta"] = len(usate)
            out["nomi_universo"] = usate
            out["funding_giorni_riempiti_nei_giorni_in_universo"] = float(pan["funding_riempito"][ps["lunedi"] - pan["t0"]][ps["U"]].mean())
    giudica_dal = sc.giorno(2022, 1, 3) if out["universo"]["lunedi_2021_sotto_60"] > out["universo"]["lunedi_2021"] / 2 else sc.giorno(2021, 1, 4)
    out["giudicato_dal"] = sc.data(giudica_dal)
    jb = pan["simboli"].index("BTCUSDT")
    btc_ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    btc = pd.Series(btc_ps["R"][:, jb], index=btc_ps["lunedi"])
    # F5 su Binance sugli stessi lunedi' (dal controllo di parita', come chiede la regola)
    f5b = rif["netto"]
    serie_m, soli = ast.mazzo(None)
    serie_m = {k_: s_[s_.index <= ultimo_lunedi] for k_, s_ in serie_m.items()}
    nome = lambda k: f"269 {k}"
    cand, nuove = {}, {}
    for v in ("A", "B"):
        d = sett[v]
        x = d["netto"]
        xj = x[x.index >= giudica_dal]
        dj = d[d.index >= giudica_dal]
        # te.esame non si puo' usare tal quale: la sua riga «dopo_aprile_2025» e' vuota nel periodo di sviluppo; qui le stesse misure senza di lei
        b_ = btc.reindex(dj.index).fillna(0.0).to_numpy()
        coef, *_ = np.linalg.lstsq(np.vstack([np.ones(len(b_)), b_]).T, dj["netto"].to_numpy(), rcond=None)
        e = {"intero": te.numeri_settimana(dj["netto"]), "boot": sc.bootstrap_blocchi(dj["netto"].to_numpy(), blocco=4),
             "costi_doppi": float(dj["netto_doppio"].mean()), "giro_medio": float(dj["giro"].mean()), "spese_annue": float(dj["spese"].mean() * 52),
             "funding_annuo": float(dj["funding"].mean() * 52), "long_annuo": float(dj["long"].mean() * 52), "short_annuo": float(dj["short"].mean() * 52),
             "extra_btc_annuo": float(coef[0] * 52), "beta_btc": float(coef[1]), "settimane_ferme": int((dj["monete"] == 0).sum())}
        info[v] = {"tutto": misure(x), "giudicato": misure(xj), "esame_terza": {k: e[k] for k in ("intero", "boot", "costi_doppi", "giro_medio", "spese_annue", "funding_annuo", "long_annuo", "short_annuo", "extra_btc_annuo", "beta_btc", "settimane_ferme")},
                   "dal_funding_annuo": float(-dj["funding"].mean() * 52), "dal_prezzo_annuo": float(dj["lordo"].mean() * 52)}
        ci = xj.index.intersection(f5b.index)
        info[v]["con_F5_binance"] = {"settimane": len(ci), "correlazione": float(np.corrcoef(xj.loc[ci], f5b.loc[ci])[0, 1]),
                                     "F5_binance": misure(f5b.loc[ci]),
                                     "miscela_meta_meta": misure(0.5 * xj.loc[ci] + 0.5 * f5b.loc[ci])}
        cand[nome(v)] = {**te.numeri_settimana(xj), "annuo": float(xj.mean() * 52), "per_anno": ast.per_anno(xj)}
        nuove[nome(v)] = xj
    ex = ast.esame(nuove, cand, base=(serie_m, soli))
    dj_ = lambda o: o.item() if hasattr(o, "item") else str(o)
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=dj_))
    for v in ("A", "B"):
        iv = ex["candidate"][nome(v)]["in_vigore"]
        info[v]["esame_in_vigore"] = {q: iv.get(q) for q in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno", "settimane_usate")}
        info[v]["non_ufficiali_regola_27_nov"] = ex["candidate"][nome(v)]["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"]
        g = info[v]["giudicato"]
        prove.registra(ID, v, {"esposizione": "200%" if v == "A" else "300%", "scala_pesi": 1.0 if v == "A" else 1.5, "universo": 100, "storia_min": STORIA_BYBIT, "volume_min": sc.VOLUME_MIN,
                               "entra": v24.ENTRA, "resta": v24.RESTA, "taker": TAKER_BYBIT, "giudicato_dal": out["giudicato_dal"], "dati": "Bybit 2020-2024"},
                       "settimanale (lunedi'-domenica, apertura 00:00 UTC)", g["settimane"],
                       {"annuo_somma": info[v]["esame_terza"]["intero"]["annuo"], "rend_composto": g["rendimento_composto"], "sharpe_52": g["sharpe"], "dd": g["discesa_max"],
                        "t": iv.get("t"), "p": iv.get("probabilita"), "per_anno_somma": g["per_anno_somma"],
                        "corr_F5_binance": info[v]["con_F5_binance"]["correlazione"]},
                       str(iv.get("esito")), note=f"giudicato dal {out['giudicato_dal']}; solo sviluppo", seme=SEME, commit=cm)
    out["varianti"] = info
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, default=dj_))
    c = ctrl
    print(f"controllo Binance: {c['in_comune']} lunedi in comune ({c['solo_mie']} solo miei, {c['solo_rif']} solo rif), diff max {c['differenza_max_assoluta']:.2e}, "
          f"settimane diverse {c['settimane_con_differenza_sopra_1e-9']}, corr {c['correlazione']:.6f}")
    print("universo per anno:", {a: round(v["media"], 1) for a, v in out["universo"]["per_anno"].items()}, "lunedi 2021 sotto 60:", out["universo"]["lunedi_2021_sotto_60"], "/", out["universo"]["lunedi_2021"], "giudicato dal", out["giudicato_dal"])
    for v in ("A", "B"):
        i = info[v]
        g, e = i["giudicato"], i["esame_in_vigore"]
        print(f"{v}: sett {g['settimane']} rend {g['rendimento_composto']:+.1%} annuo(somma) {i['esame_terza']['intero']['annuo']:+.1%} sharpe {g['sharpe']:.2f} dd {g['discesa_max']:.1%} anni {({a: round(x, 3) for a, x in g['per_anno_somma'].items()})} "
              f"t {e['t']:.2f} p {e['probabilita']:.2f} -> {e['esito']}")
        b = i["con_F5_binance"]
        print(f"   F5 Binance stessi lunedi: annuo {b['F5_binance']['annuo']:+.1%} sharpe {b['F5_binance']['sharpe']:.2f} dd {b['F5_binance']['discesa_max']:.1%}; corr {b['correlazione']:.2f}; "
              f"meta-meta annuo {b['miscela_meta_meta']['annuo']:+.1%} sharpe {b['miscela_meta_meta']['sharpe']:.2f} dd {b['miscela_meta_meta']['discesa_max']:.1%}")
    return 0


def controllo_bnx() -> int:
    """Spiegazione delle 17 settimane diverse del controllo (27 febbraio - 19 giugno 2023): settimane_F5 e' stato calcolato prima che il pannello
    separasse i rilanci (27 novembre); con il vecchio BNX unito al nuovo (e TLM) la differenza sparisce. Il pannello e' unito solo in memoria."""
    pb = vault.pannello_sviluppo()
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
    df, _, _ = f5(p, sc.costi_moneta(p["simboli"]), te.STORIA_MIN)
    rif = pd.read_csv(QUI.parent / "programma6" / "risultati_controllo_parita" / "settimane_F5.csv.gz", index_col=0)
    d = (df["netto"] - rif["netto"].reindex(df.index)).abs()
    r = {"settimane": len(df), "settimane_con_differenza_sopra_1e-9": int((d > 1e-9).sum()), "differenza_max": float(d.max())}
    prove.registra(ID, "C1_controllo_Binance_rilanci_uniti", {"dati": "Binance pannello sviluppo con BNX e TLM vecchi uniti ai nuovi (in memoria)", "storia_min": te.STORIA_MIN},
                   "settimanale (lunedi'-domenica)", len(df), r, "controllo di parita' con settimane_F5 (prova 24): identico", seme=SEME, commit=commit())
    (RIS / "controllo_rilanci_uniti.json").write_text(json.dumps(r, indent=1))
    print(r)
    return 0


STABILI = ("USDCUSDT", "BUSDUSDT", "FDUSDUSDT", "USDEUSDT", "USTUSDT", "ETHBTCUSDT")   # monete stabili e un rapporto fra due monete (correzione del 19 dicembre)


def main_cd() -> int:
    """C e D: F5 vera su Bybit (storia minima 200 giorni, volume minimo 2 milioni, fuori le monete stabili), al 200% e al 300%."""
    cm = commit()
    pan = pannello_bybit()
    tieni = [j for j, s in enumerate(pan["simboli"]) if s not in STABILI]
    for k in ("open", "high", "low", "close", "quote_volume", "funding", "funding_riempito"):
        pan[k] = pan[k][:, tieni]
    pan["simboli"] = [pan["simboli"][j] for j in tieni]
    costo = costi_bybit(pan["simboli"])
    rif = pd.read_csv(QUI.parent / "programma6" / "risultati_controllo_parita" / "settimane_F5.csv.gz", index_col=0)
    f5b = rif["netto"]
    sett, out = {}, {"commit": cm, "escluse": list(STABILI)}
    for v, sca in (("C", 1.0), ("D", 1.5)):
        df, ps, _ = f5(pan, costo, te.STORIA_MIN, sca)
        df.to_csv(RIS / f"settimane_{v}.csv.gz")
        sett[v] = df
        if v == "C":
            out["universo"] = conto_universo(ps)
    giudica_dal = sc.giorno(2022, 1, 3) if out["universo"]["lunedi_2021_sotto_60"] > out["universo"]["lunedi_2021"] / 2 else sc.giorno(2021, 1, 4)
    out["giudicato_dal"] = sc.data(giudica_dal)
    ultimo_lunedi = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {k_: s_[s_.index <= ultimo_lunedi] for k_, s_ in serie_m.items()}
    nome = lambda k: f"269 {k}"
    cand, nuove, info = {}, {}, {}
    for v in ("C", "D"):
        d = sett[v]
        xj = d["netto"][d.index >= giudica_dal]
        dj = d[d.index >= giudica_dal]
        ci = xj.index.intersection(f5b.index)
        info[v] = {"giudicato": misure(xj), "spese_annue": float(dj["spese"].mean() * 52), "giro_medio": float(dj["giro"].mean()),
                   "dal_funding_annuo": float(-dj["funding"].mean() * 52), "dal_prezzo_annuo": float(dj["lordo"].mean() * 52),
                   "tutto_2021": ast.per_anno(d["netto"][d.index < giudica_dal]) if (d.index < giudica_dal).any() else {},
                   "con_F5_binance": {"settimane": len(ci), "correlazione": float(np.corrcoef(xj.loc[ci], f5b.loc[ci])[0, 1]), "F5_binance": misure(f5b.loc[ci]),
                                      "miscela_meta_meta": misure(0.5 * xj.loc[ci] + 0.5 * f5b.loc[ci])}}
        cand[nome(v)] = {**te.numeri_settimana(xj), "annuo": float(xj.mean() * 52), "per_anno": ast.per_anno(xj)}
        nuove[nome(v)] = xj
    ex = ast.esame(nuove, cand, base=(serie_m, soli))
    dj_ = lambda o: o.item() if hasattr(o, "item") else str(o)
    (RIS / "esame_CD.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=dj_))
    for v in ("C", "D"):
        iv = ex["candidate"][nome(v)]["in_vigore"]
        info[v]["esame_in_vigore"] = {q: iv.get(q) for q in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        g = info[v]["giudicato"]
        prove.registra(ID, v, {"esposizione": "200%" if v == "C" else "300%", "scala_pesi": 1.0 if v == "C" else 1.5, "universo": 100, "storia_min": te.STORIA_MIN,
                               "volume_min": sc.VOLUME_MIN, "escluse": list(STABILI), "taker": TAKER_BYBIT, "giudicato_dal": out["giudicato_dal"], "dati": "Bybit 2020-2024"},
                       "settimanale (lunedi'-domenica, apertura 00:00 UTC)", g["settimane"],
                       {"annuo_somma": cand[nome(v)]["annuo"], "rend_composto": g["rendimento_composto"], "sharpe_52": g["sharpe"], "dd": g["discesa_max"], "t": iv.get("t"),
                        "p": iv.get("probabilita"), "per_anno_somma": g["per_anno_somma"], "corr_F5_binance": info[v]["con_F5_binance"]["correlazione"]},
                       str(iv.get("esito")), note="correzione del 19 dicembre (F5 vera); solo sviluppo", seme=SEME, commit=cm)
    out["varianti"] = info
    (RIS / "risultati_CD.json").write_text(json.dumps(out, indent=1, default=dj_))
    print("universo per anno:", {a: round(v["media"], 1) for a, v in out["universo"]["per_anno"].items()}, "lunedi 2021 sotto 60:", out["universo"]["lunedi_2021_sotto_60"], "/", out["universo"]["lunedi_2021"], "dal", out["giudicato_dal"])
    for v in ("C", "D"):
        i = info[v]; g, e, b = i["giudicato"], i["esame_in_vigore"], i["con_F5_binance"]
        print(f"{v}: sett {g['settimane']} annuo {cand[nome(v)]['annuo']:+.1%} comp {g['rendimento_composto']:+.1%} sharpe {g['sharpe']:.2f} dd {g['discesa_max']:.1%} anni {({a: round(x, 3) for a, x in g['per_anno_somma'].items()})} "
              f"t {e['t']:.2f} p {e['probabilita']:.3f} -> {e['esito']}")
        print(f"   spese {i['spese_annue']:.1%} funding {i['dal_funding_annuo']:+.1%} prezzo {i['dal_prezzo_annuo']:+.1%}; corr F5 {b['correlazione']:.2f}; meta-meta annuo {b['miscela_meta_meta']['annuo']:+.1%} sharpe {b['miscela_meta_meta']['sharpe']:.2f} dd {b['miscela_meta_meta']['discesa_max']:.1%} comp {b['miscela_meta_meta']['rendimento_composto']:+.0%}")
    return 0


if __name__ == "__main__":
    import sys
    raise SystemExit(controllo_bnx() if "controllo_bnx" in sys.argv else main_cd() if "cd" in sys.argv else main())
