"""Prova 192 (CENTONOVANTADUESIMA.md, regole 0b19e49): l'inversione di una settimana condizionata al volume (A: inversione nella meta' a volume basso,
B: continuazione nella meta' a volume alto). Periodo di sviluppo soltanto (research/VAULT.md). Motore = quello della 174 (m = 1, ordini limite), pesi di F5.

Uso (dalla radice del repo):  python3 -m research.programma7.centonovantaduesima
"""
from __future__ import annotations

import json
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import centosettantaquattresima as b
from research.programma7.centottantatreesima import nw_t

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_centonovantaduesima"
SEME = 192
ID = "centonovantaduesima"


def r7_e_volume(pan: dict, lun: np.ndarray) -> tuple:
    C, V = pan["close"], pan["quote_volume"]
    n = len(lun)
    r7 = np.full((n, C.shape[1]), np.nan)
    v = np.full((n, C.shape[1]), np.nan)
    for k, m in enumerate(lun):
        m = int(m)
        if m - 35 < 0:
            continue
        with np.errstate(all="ignore"):
            r7[k] = C[m - 1] / C[m - 8] - 1
            ult = V[m - 7:m]
            prima = V[m - 35:m - 7]
            ok = np.isfinite(V[m - 35:m]).all(axis=0)
            mp = prima.mean(axis=0)
            v[k] = np.where(ok & (mp > 0), ult.sum(axis=0) / (7 * mp), np.nan)
    return r7, v


def meta(U: np.ndarray, v: np.ndarray, r7: np.ndarray, sig: np.ndarray) -> tuple:
    base = U & np.isfinite(v) & np.isfinite(r7) & np.isfinite(sig) & (sig > 0)
    bassa = np.zeros_like(base)
    alta = np.zeros_like(base)
    for k in range(base.shape[0]):
        idx = np.flatnonzero(base[k])
        if len(idx) < 10:
            continue
        pr = pd.Series(v[k, idx]).rank(pct=True).to_numpy()
        bassa[k, idx[pr <= 0.5]] = True
        alta[k, idx[pr > 0.5]] = True
    return base, bassa, alta


def misure(x: pd.Series, anni_tot: float) -> dict:
    from research.programma6 import asticella as ast, terza as te
    v = x.to_numpy(float)
    eq = np.concatenate([[1.0], np.cumprod(1 + v)])
    comp = float(eq[-1] - 1)
    n = te.numeri_settimana(x)
    return {"settimane": len(v), "rendimento_composto": comp, "annuo_composto": float((1 + comp) ** (1 / anni_tot) - 1) if comp > -1 else -1.0,
            "discesa_max": float((eq / np.maximum.accumulate(eq) - 1).min()), "sharpe_52": n["sharpe"], "asimmetria": n["asimmetria"], "curtosi": n["curtosi"],
            "per_anno_composto": ast.per_anno_composto(x)}


def senza_migliore(x: np.ndarray) -> float:
    return float(np.prod(np.delete(1 + x, int(np.argmax(x)))) - 1)


def regr(y: np.ndarray, x: np.ndarray) -> dict:
    bb = np.polyfit(x, y, 1)
    sd = (y - (bb[0] * x + bb[1])).std(ddof=2)
    return {"beta": float(bb[0]), "intercetta_sett": float(bb[1]), "t_intercetta": float(bb[1] / (sd / np.sqrt(len(y)))), "sharpe_dopo": float(bb[1] / sd * np.sqrt(52))}


def quota(Wa: np.ndarray, Wr: np.ndarray) -> float:
    q = []
    for k in range(Wa.shape[0]):
        sa = set(zip(np.flatnonzero(Wa[k]).tolist(), np.sign(Wa[k][Wa[k] != 0]).tolist()))
        sr = set(zip(np.flatnonzero(Wr[k]).tolist(), np.sign(Wr[k][Wr[k] != 0]).tolist()))
        if sa:
            q.append(len(sa & sr) / len(sa))
    return float(np.mean(q))


def main() -> int:
    from research.programma6 import asticella as ast, seconda as sc, sesta as se, terza as te, ottava as ot, ventiquattresima as vq
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = b.commit()
    log = lambda s: print(s, flush=True)
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    S7 = se.funding_7(pan, lun)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]

    ctx = {"pan": pan, "ps": ps, "R": ps["R"], "F": ps["F"], "simboli": ps["simboli"], "costo": sc.costi_moneta(ps["simboli"]), "lunedi": ps["lunedi"], "ore": ore}
    lun_all = ps["lunedi"]
    righe = np.flatnonzero(lun_all >= se.INIZIO)
    lg = lun_all[righe]
    assert int(lg[-1]) + 6 <= vault.GIORNO_FINE, "una settimana esce dal periodo di sviluppo"
    anni_tot = len(righe) * 7 / 365.25
    log(f"[pronto] {time.time() - t0:.0f}s settimane {len(righe)} {sc.data(int(lg[0]))}..{sc.data(int(lg[-1]))} commit {cm}")

    r7, v = r7_e_volume(pan, lun)
    U = ps["U"]
    base, bassa, alta = meta(U, v, r7, sig)
    # ---------- cancello 0 (descrittivo, senza rendimenti) ----------
    ctA = np.where(bassa, -r7, np.nan)
    ctB = np.where(alta, r7, np.nan)
    WA = vq.pesi_banda(ctA, bassa, sig)
    WB = vq.pesi_banda(ctB, alta, sig)
    W_inv = vq.pesi_banda(np.where(U & np.isfinite(r7) & np.isfinite(sig), -r7, np.nan), U, sig)       # inversione a 7 giorni senza condizione
    W_f5 = vq.pesi_banda(np.where(np.isfinite(sig), -S7, np.nan), U, sig)
    sl = righe
    rho = []
    for k in sl:
        idx = np.flatnonzero(base[k])
        if len(idx) > 10:
            rho.append(pd.Series(r7[k, idx]).rank().corr(pd.Series(v[k, idx]).rank()))
    c0 = {}
    for nome, W in (("A", WA), ("B", WB)):
        Wl = W[sl]
        nl, ns = (Wl > 0).sum(axis=1), (Wl < 0).sum(axis=1)
        c0[nome] = {"monete_lungo_medie": float(nl.mean()), "monete_corto_medie": float(ns.mean()), "minimo_per_lato": int(min(nl.min(), ns.min())),
                    "settimane_con_un_lato_sotto_8": int(((nl < 8) | (ns < 8)).sum()),
                    "quota_in_comune_con_inversione_senza_condizione": quota(Wl, W_inv[sl]), "quota_in_comune_con_F5": quota(Wl, W_f5[sl])}
    c0["correlazione_rango_r7_volume_media"] = float(np.nanmean(rho))
    c0["monete_universo_con_v_medie"] = float(base[sl].sum(axis=1).mean())
    (RIS / "cancello0.json").write_text(json.dumps(c0, indent=1, default=b.conv))
    log(f"[cancello0] A: lati {c0['A']['monete_lungo_medie']:.1f}/{c0['A']['monete_corto_medie']:.1f} min {c0['A']['minimo_per_lato']} comune F5 {c0['A']['quota_in_comune_con_F5']:.2f} inv {c0['A']['quota_in_comune_con_inversione_senza_condizione']:.2f} | "
        f"B comune F5 {c0['B']['quota_in_comune_con_F5']:.2f} | rho(r7,v) {c0['correlazione_rango_r7_volume_media']:+.2f}")
    if c0["A"]["quota_in_comune_con_F5"] > 0.60:
        log("CANCELLO 0: A sopra il 60% in comune con F5, ci si ferma (come scritto nelle regole)")
        return 2

    W = {"A": WA, "B": WB}
    par_comune = {"m": 1.0, "esposizione": "200%", "banda": "entra 20%, esce sotto 40% (dentro la meta')", "pesi": "inverso volatilita 30 giorni", "spese": "a limite (0,02%) poi a mercato (0,05%)",
                  "periodo": f"2021-01-04..{sc.data(int(lg[-1]))} (+6 giorni)", "universo": 100, "volume": "somma 7 giorni / (7 x media 28 giorni prima), mediana del lunedi'"}
    par = {"A": par_comune | {"segnale": "inversione r7, meta' a volume basso"}, "B": par_comune | {"segnale": "continuazione r7, meta' a volume alto"}}
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora"
    ser, tab, info = {}, {}, {}
    for nome in ("A", "B"):
        tv = time.time()
        try:
            d = b.conta(dict(ctx, W5=W[nome]), 1.0)
            d = d.loc[d.index >= se.INIZIO].copy()
            assert len(d) == len(righe)
            x = d["netto"]
            vault.controlla_serie(x, "settimane")
            d.to_csv(RIS / f"settimane_{nome}.csv.gz")
            ser[nome], tab[nome] = x, d
            m = misure(x, anni_tot)
            anno = pd.to_datetime(d.index.to_numpy() * 86400, unit="s").year
            m |= {"spese_annue": float(d["spese"].mean() * 52), "funding_annuo": float(d["funding"].mean() * 52), "giro_medio": float(d["giro"].mean()),
                  "costo_medio_per_unita_di_giro": float(d["spese"].sum() / d["giro"].sum()), "monete_medie": float(d["monete"].mean()),
                  "spese_per_anno": {int(a): float(q * 52) for a, q in d["spese"].groupby(anno).mean().items()},
                  "funding_per_anno": {int(a): float(q * 52) for a, q in d["funding"].groupby(anno).mean().items()},
                  "composto_senza_settimana_migliore": senza_migliore(x.to_numpy()), "ordini_limite": d.attrs.get("ordini")}
            info[nome] = m
            log(f"[{nome}] {time.time() - tv:.0f}s composto {m['rendimento_composto']:+.3f} discesa {m['discesa_max']:.3f} sharpe {m['sharpe_52']:.2f}")
        except Exception as e:
            prove.registra(ID, nome, par[nome], scala, len(righe), {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            log(f"[{nome}] FALLITA {e!r}")
            raise

    ultimo_lunedi = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo_lunedi] for n, s in serie_m.items()}
    nuove = {"192 A": ser["A"], "192 B": ser["B"]}

    def mis(nome):
        r = info[nome]
        return {**te.numeri_settimana(ser[nome]), "annuo": r["annuo_composto"], "per_anno": r["per_anno_composto"]}
    ex = ast.esame(nuove, {"192 A": mis("A"), "192 B": mis("B")}, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({k: v_ for k, v_ in ex.items() if k != "gruppi"}, indent=1, default=b.conv))
    f5, g1 = serie_m.get("24 F5"), serie_m.get("57 G1")
    jb = ps["simboli"].index("BTCUSDT")
    btc = pd.Series(ps["R"][:, jb], index=lun_all)
    esiti, extra = {}, {}
    for nome in ("A", "B"):
        x = ser[nome]
        e = ex["candidate"][f"192 {nome}"]["in_vigore"]
        c = {"esame_in_vigore": {k: e[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")},
             "non_ufficiali": ex["candidate"][f"192 {nome}"].get("non_ufficiali"), "gruppo_famiglia": ex["candidate"][f"192 {nome}"].get("gruppo")}
        for etich, s in (("F5", f5), ("G1", g1)):
            if s is None:
                c[etich] = None
                continue
            idx = x.index.intersection(s.index)
            c[etich] = {"settimane": len(idx), "correlazione": float(np.corrcoef(x.loc[idx], s.loc[idx])[0, 1])}
            if etich == "F5":
                c["dopo_F5"] = regr(x.loc[idx].to_numpy(), s.loc[idx].to_numpy())
        c["beta_Bitcoin"] = regr(x.to_numpy(), btc.loc[x.index].to_numpy())
        c["t_robusto_nw"] = nw_t(x.to_numpy())
        c["composto_senza_migliore"] = info[nome]["composto_senza_settimana_migliore"]
        corr_f5 = c["F5"]["correlazione"] if c["F5"] else float("nan")
        c["correlazione_F5_sotto_0_3"] = bool(abs(corr_f5) < 0.3)
        c["regge_senza_migliore"] = bool(c["composto_senza_migliore"] > 0)
        c["promettente"] = bool(e["esito"] == "PROMETTENTE" and c["correlazione_F5_sotto_0_3"] and c["regge_senza_migliore"])
        esiti[nome] = "promettente" if c["promettente"] else "non promettente"
        extra[nome] = c
    for nome in ("A", "B"):
        r = info[nome]
        mr = {k: r[k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "spese_annue", "funding_annuo", "giro_medio", "costo_medio_per_unita_di_giro",
                                "composto_senza_settimana_migliore")} | {"per_anno_composto": r["per_anno_composto"]}
        mr |= {"esame_in_vigore": {k: extra[nome]["esame_in_vigore"][k] for k in ("esito", "probabilita", "t")}, "corr_F5": extra[nome]["F5"]["correlazione"] if extra[nome]["F5"] else None,
               "sharpe_dopo_F5": extra[nome]["dopo_F5"]["sharpe_dopo"]}
        prove.registra(ID, nome, par[nome], scala, len(righe), mr, esiti[nome], note="solo periodo di sviluppo; cancello 0 superato", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "misure": info, "extra": extra, "esiti": esiti, "cancello0": c0}, indent=1, default=b.conv))
    for nome in ("A", "B"):
        c, r = extra[nome], info[nome]
        e = c["esame_in_vigore"]
        log(f"{nome} {esiti[nome]} comp {r['rendimento_composto']:+.3f} annuo {r['annuo_composto']:+.3f} disc {r['discesa_max']:.3f} sh {r['sharpe_52']:.2f} t {e['t']:.2f} p {e['probabilita']:.2f} {e['esito']} "
            f"anni {e['per_anno']} corrF5 {c['F5']['correlazione']:+.2f} G1 {c['G1']['correlazione'] if c['G1'] else float('nan'):+.2f} s.migliore {c['composto_senza_migliore']:+.3f}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
