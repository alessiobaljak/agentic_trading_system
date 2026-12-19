"""Prova 272 (DUECENTOSETTANTADUESIMA.md, regole b94a979): presa di guadagno e stop su ogni moneta di G1, dalle candele di ogni giorno.
G1 al 300% nel motore orario della prova 257 (importato). Qui: le candele delle posizioni, il motore con presa e stop per moneta (`simula4`),
la griglia di 64 coppie, la scelta sugli anni prima e la prova in avanti 2022-2024 come la 258.

Uso (dalla radice del repo):  python3 -m research.programma7.duecentosettantaduesima
"""
from __future__ import annotations

import gzip
import io
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentocinquantasettesima as m7
from research.programma7 import duecentocinquantottesima as m8

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentosettantaduesima"
ID = "duecentosettantaduesima"
SEME = 272
TP_VAL = np.array([np.inf, 0.02, 0.03, 0.04, 0.05, 0.07, 0.10, 0.15])
SL_VAL = np.array([np.inf, 0.02, 0.03, 0.04, 0.05, 0.07, 0.10, 0.15])
EXTRA_STOP = 0.0005
MAKER = 0.0002
NESSUNA = 99
SOGLIA = m7.SOGLIA_STOP


def costruisci_tabelle(cx, P):
    """Per ogni giorno: massimi e minimi orari dei rapporti al prezzo delle 00:00 per ogni moneta tenuta, e l'ora del primo tocco di ogni livello."""
    giorni, simboli, ore = cx["giorni"], cx["simboli"], cx["ore"]
    nd = len(giorni)
    g0 = int(giorni[0])
    oraidx = np.arange(g0 * 24, (g0 + nd) * 24, dtype=np.int64)
    T = [dict(hi=np.ones((24, len(P["nz"][k]))), lo=np.ones((24, len(P["nz"][k]))), senza_candele=np.zeros(len(P["nz"][k]), bool)) for k in range(nd)]
    pos = [{int(j): q for q, j in enumerate(P["nz"][k])} for k in range(nd)]
    per_moneta = {}
    for k in range(nd):
        for j in P["nz"][k]:
            per_moneta.setdefault(int(j), []).append(k)
    for j, ks in per_moneta.items():
        b = ore(simboli[j])
        if b.empty:
            for k in ks:
                q = pos[k][j]
                T[k]["hi"][:, q] = P["C"][k][:, q]
                T[k]["lo"][:, q] = P["C"][k][:, q]
                T[k]["senza_candele"][q] = True
            continue
        hi_r = b["high"].reindex(oraidx).to_numpy(float).reshape(nd, 24)
        lo_r = b["low"].reindex(oraidx).to_numpy(float).reshape(nd, 24)
        cl_r = b["close"].reindex(oraidx).to_numpy(float).reshape(nd, 24)
        op_r = b["open"].reindex(oraidx).to_numpy(float).reshape(nd, 24)[:, 0]
        for k in ks:
            q = pos[k][j]
            o0 = op_r[k]
            c = P["C"][k][:, q]
            if (not np.isfinite(o0)) or (not np.isfinite(cl_r[k]).any()):
                T[k]["hi"][:, q] = c
                T[k]["lo"][:, q] = c
                T[k]["senza_candele"][q] = True
            else:
                T[k]["hi"][:, q] = np.where(np.isfinite(hi_r[k]), hi_r[k] / o0, c)
                T[k]["lo"][:, q] = np.where(np.isfinite(lo_r[k]), lo_r[k] / o0, c)
    for k in range(nd):
        w = P["w"][k]
        lungo = w > 0
        hi, lo = T[k]["hi"], T[k]["lo"]
        fav = np.where(lungo[None, :], hi - 1, 1 - lo)          # il meglio toccato nel verso della posizione, ora per ora
        adv = np.where(lungo[None, :], lo - 1, 1 - hi)          # il peggio toccato (negativo)
        T[k]["fav"], T[k]["adv"] = fav, adv
        nq = len(w)
        tp = np.full((nq, len(TP_VAL)), NESSUNA, dtype=int)
        sl = np.full((nq, len(SL_VAL)), NESSUNA, dtype=int)
        for i in range(1, len(TP_VAL)):
            m = fav[:23] >= TP_VAL[i]
            tp[:, i] = np.where(m.any(axis=0), m.argmax(axis=0), NESSUNA)
            m = adv[:23] <= -SL_VAL[i]
            sl[:, i] = np.where(m.any(axis=0), m.argmax(axis=0), NESSUNA)
        T[k]["tp"], T[k]["sl"] = tp, sl
        T[k]["lungo"] = lungo
    return T


class Costi:
    """Costo per unita' di una variazione a ordine limite all'apertura di un giorno (come `cinquantaseiesima.spese_a_limite`)."""

    def __init__(self, cx):
        from research.programma6 import cinquantaseiesima as cs
        self.cs, self.cx, self.cache = cs, cx, {}

    def __call__(self, j, giorno, compra):
        key = (j, giorno, compra)
        if key not in self.cache:
            cx = self.cx
            b = cx["ore"](cx["simboli"][j])
            ora = int(giorno) * 24
            if b.empty or ora not in b.index or ora + 1 not in b.index or not np.isfinite(b.loc[[ora, ora + 1]].to_numpy()).all():
                self.cache[key] = float(cx["costo"][j])
            else:
                self.cache[key] = float(self.cs.costo_limite(b.loc[ora, "open"], b.loc[ora, "high"], b.loc[ora, "low"], b.loc[ora + 1, "open"], compra, cx["costo"][j])[0])
        return self.cache[key]


def simula4(P, T, cx, D, costi, coppia_giorno, stop=True):
    """G1 con presa di guadagno e stop su ogni moneta. coppia_giorno(giorno) -> (indice presa, indice stop) (0 = nessuna)."""
    H, n = 24, P["n"]
    day0, costo = P["day0"], P["costo"]
    R0 = np.nan_to_num(cx["R"])
    F = np.nan_to_num(cx["F"])
    cap, massimo, cap_fase, fuori_fino, piatto = 1.0, 1.0, 1.0, -1, False
    E = np.zeros(n)
    Xh = np.zeros(n * H)
    eventi, uscite = [], []
    chiuse_ieri = None
    n_tp = n_sl = 0
    for k in range(n):
        base = k * H
        if k < fuori_fino:
            Xh[base:base + H] = cap
            E[k] = cap
            chiuse_ieri = None
            continue
        if k == fuori_fino:
            cap_fase, massimo, piatto = cap, cap, True
        nz, C, w = P["nz"][k], P["C"][k], P["w"][k]
        if piatto and k > 0:
            spseg = P["apertura"](k)
            corr = 0.0
        else:
            spseg = P["sp_n"][k]
            corr = 0.0
            if chiuse_ieri is not None and len(chiuse_ieri):
                for g in chiuse_ieri:
                    q = int(np.searchsorted(nz, g))
                    wk = float(w[q]) if q < len(nz) and nz[q] == g else 0.0
                    if wk != 0.0:
                        corr += abs(wk) * costi(int(g), day0[k], wk > 0)
                    d = float(D[k, g])
                    if d != 0.0:
                        corr -= abs(d) * costi(int(g), day0[k], d > 0)
            spseg = spseg + corr
        piatto = False
        chiuse_ieri = None
        a, bsl = coppia_giorno(int(day0[k]))
        tpf, slf = T[k]["tp"][:, a], T[k]["sl"][:, bsl]
        eh = np.minimum(tpf, slf)
        usc = eh < NESSUNA
        run_max = massimo
        capS = cap
        if usc.any():
            lungo = T[k]["lungo"]
            e_stop = usc & (slf <= tpf)
            lev = np.where(e_stop, np.where(lungo, 1 - SL_VAL[bsl], 1 + SL_VAL[bsl]), np.where(lungo, 1 + TP_VAL[a], 1 - TP_VAL[a]))
            rate = np.where(e_stop, costo[nz] + EXTRA_STOP, MAKER)
            costo_q = np.abs(w) * lev * rate
            Cm = C.copy()
            costcum = np.zeros(24)
            for q in np.flatnonzero(usc):
                Cm[eh[q]:, q] = lev[q]
                costcum[eh[q]:] += costo_q[q]
            V = 1 + (Cm - 1) @ w - spseg - costcum
        else:
            V = 1 + (C - 1) @ w - spseg
        ev = None
        for t in range(H):
            v = capS * V[t]
            run_max = max(run_max, v)
            Xh[base + t] = v
            if stop and v <= max(SOGLIA * run_max, SOGLIA * cap_fase):
                ev = t
                break
        if ev is None:
            if usc.any():
                fq = w * F[k, nz]
                adj = float((w[usc] * ((lev[usc] - 1) - R0[k, nz][usc]) - costo_q[usc] + fq[usc] * (1 - (eh[usc] + 1) / 24)).sum())
                r = P["lordo"][k] - spseg - P["fund"][k] + adj
                chiuse_ieri = nz[usc]
                n_tp += int((usc & ~e_stop).sum())
                n_sl += int(e_stop.sum())
                uscite.append((int(day0[k]), int(usc.sum())))
            else:
                r = P["lordo"][k] - spseg - P["fund"][k]
            cap = capS * (1 + r)
            massimo = max(run_max, cap)
            E[k] = cap
            continue
        t = ev
        if usc.any():
            aperte = ~(usc & (eh <= t))
            chius = float((np.abs(w[aperte]) * C[t][aperte] * costo[nz][aperte]).sum())
            fq = w * F[k, nz]
            f = float((fq * (np.minimum(eh, t) + 1) / 24).sum())
        else:
            chius = float((np.abs(w) * C[t] * costo[nz]).sum())
            f = P["fund"][k] * (t + 1) / H
        r = (V[t] - 1) - f - chius
        cap = capS * (1 + r)
        E[k] = cap
        Xh[base + t + 1:base + H] = cap
        fuori_fino = int(np.searchsorted(day0, m7.lun_ok(int(day0[k]) + 3), side="left"))
        eventi.append({"giorno": int(day0[k]), "ora": t, "conto_dopo": float(cap)})
    return {"E": E, "Xh": Xh, "eventi": eventi, "uscite": uscite, "tp": n_tp, "sl": n_sl}


def csv_bytes(giorni, rg, E):
    b = io.StringIO()
    pd.DataFrame({"giorno": giorni, "rendimento": rg, "capitale_fine_giorno": E}).to_csv(b, index=False)
    return b.getvalue().encode()


def liscio8(val):
    M = val.reshape(8, 8)
    Pd = np.full((10, 10), np.nan)
    Pd[1:-1, 1:-1] = M
    acc = np.zeros((8, 8))
    cnt = np.zeros((8, 8))
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            bl = Pd[1 + di:9 + di, 1 + dj:9 + dj]
            ok = np.isfinite(bl)
            acc += np.where(ok, bl, 0.0)
            cnt += ok
    return (acc / cnt).ravel()


def scegli(Es, Xs, n):
    """Coppia scelta sui primi n giorni (come la 258): composto lisciato sulle vicine, discesa non piu' profonda di quella senza regola; a parita' la piu' larga."""
    comp = np.array([E[n - 1] for E in Es]) - 1
    dd = np.array([(np.concatenate([[1.0], X[:n * 24]]) / np.maximum.accumulate(np.concatenate([[1.0], X[:n * 24]])) - 1).min() for X in Xs])
    punt = liscio8(np.log(np.maximum(1 + comp, 1e-12)))
    ok = dd >= dd[0] - 1e-12
    cand = np.flatnonzero(ok)
    tp_w = np.repeat(TP_VAL, 8)
    sl_w = np.tile(SL_VAL, 8)
    chiave = np.lexsort((sl_w[cand], tp_w[cand], np.round(punt[cand], 12)))
    return int(cand[chiave[-1]]), comp, dd, punt


def main() -> int:
    from research.programma6 import asticella as ast, terza as te
    from research.programma6 import cinquantunesima as cu
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = m7.commit()
    log = lambda x: print(x, flush=True)
    cx = m7.contesto()
    P = m7.periodi_G(cx, "G1")
    giorni = cx["giorni"]
    nd = len(giorni)
    anno = pd.to_datetime(giorni * 86400, unit="s").year.to_numpy()
    T = costruisci_tabelle(cx, P)
    D = cu.variazioni(cx["W"]["G1"] * m7.MM, cx["R"])
    costi = Costi(cx)
    log(f"[pronto] {time.time() - t0:.0f}s")

    # ---------------- 1. le candele delle posizioni (si consegnano comunque)
    righe = []
    for k in range(nd):
        nz, w = P["nz"][k], P["w"][k]
        hi, lo, C = T[k]["hi"], T[k]["lo"], P["C"][k]
        for q, j in enumerate(nz):
            lung = bool(w[q] > 0)
            fav_h = T[k]["fav"][:, q]
            adv_h = T[k]["adv"][:, q]
            chiusura = float(C[23, q] - 1)
            righe.append((int(giorni[k]), cx["simboli"][j], "comprata" if lung else "venduta", float(w[q]), float(hi[:, q].max() - 1), float(lo[:, q].min() - 1), chiusura,
                          int(np.argmax(hi[:, q])), int(np.argmin(lo[:, q])), float(fav_h.max()), float(adv_h.min()), chiusura if lung else -chiusura,
                          int(np.argmax(fav_h)), int(np.argmin(adv_h)), bool(T[k]["senza_candele"][q])))
    cand = pd.DataFrame(righe, columns=["giorno", "moneta", "lato", "peso_300", "massimo", "minimo", "chiusura", "ora_massimo", "ora_minimo", "guadagno_piu_alto_nel_verso",
                                        "perdita_piu_grande_nel_verso", "chiusura_nel_verso", "ora_guadagno_piu_alto", "ora_perdita_piu_grande", "senza_candele_orarie"])
    cand.to_csv(RIS / "candele_posizioni_G1.csv.gz", index=False)
    c_ok = cand[~cand["senza_candele_orarie"]]
    riass = []
    for L in range(1, 21):
        lv = L / 100
        fav = c_ok[c_ok["guadagno_piu_alto_nel_verso"] >= lv]
        con = c_ok[c_ok["perdita_piu_grande_nel_verso"] <= -lv]
        riass.append({"livello": lv, "posizioni_a_favore": int(len(fav)), "chiusura_media_nel_verso_di_quelle_a_favore": float(fav["chiusura_nel_verso"].mean()) if len(fav) else None,
                      "guadagno_medio_lasciato_dal_massimo_alla_chiusura": float((fav["guadagno_piu_alto_nel_verso"] - fav["chiusura_nel_verso"]).mean()) if len(fav) else None,
                      "quota_a_favore_che_chiude_sotto_il_livello": float((fav["chiusura_nel_verso"] < lv).mean()) if len(fav) else None,
                      "posizioni_contro": int(len(con)), "chiusura_media_nel_verso_di_quelle_contro": float(con["chiusura_nel_verso"].mean()) if len(con) else None,
                      "quota_contro_che_chiude_oltre_il_livello": float((con["chiusura_nel_verso"] <= -lv).mean()) if len(con) else None,
                      "quota_contro_che_chiude_in_positivo": float((con["chiusura_nel_verso"] > 0).mean()) if len(con) else None})
    pd.DataFrame(riass).to_csv(RIS / "riassunto_candele_per_livello.csv", index=False)
    log(f"[candele] {len(cand)} posizioni-giorno ({int(cand['senza_candele_orarie'].sum())} senza candele orarie) {time.time() - t0:.0f}s")

    # ---------------- 2. controllo: nessuna presa e nessuno stop = base_G1 della 257
    s0 = simula4(P, T, cx, D, costi, lambda g: (0, 0))
    rg0 = s0["E"] / np.concatenate([[1.0], s0["E"][:-1]]) - 1
    with gzip.open(m7.RIS / "base_G1.csv.gz", "rb") as f:
        ok0 = bool(f.read() == csv_bytes(giorni, rg0, s0["E"]))
    par = {"commit": cm, "nessuna_presa_nessuno_stop_uguale_a_base_G1_257_byte_per_byte": ok0}
    prove.registra(ID, "controllo_base", {"controllo": "nessuna presa e nessuno stop contro base_G1 della 257"}, "giornaliera con candele a 1 ora", nd, par, "identica" if ok0 else "DIVERSA",
                   note="controllo, non variante", seme=SEME, commit=cm)
    log(f"[controllo] {par}")
    (RIS / "controlli.json").write_text(json.dumps(par, indent=1))
    if not ok0:
        log("SENZA REGOLA NON RIDA' LA BASE: mi fermo")
        return 1

    # ---------------- 3. le 64 coppie su tutto il 2021-2024
    Es, Xs, runs = [], [], []
    for a in range(8):
        for b in range(8):
            s = simula4(P, T, cx, D, costi, lambda g, a=a, b=b: (a, b))
            Es.append(s["E"])
            Xs.append(s["Xh"])
            runs.append(s)
            Ep = np.concatenate([[1.0], s["E"]])
            rgp = s["E"] / Ep[:-1] - 1
            X = np.concatenate([[1.0], s["Xh"]])
            sh = float(rgp.mean() / rgp.std(ddof=1) * math.sqrt(365))
            prove.registra(ID, f"coppia_TP{a}_SL{b}", {"presa_di_guadagno": None if a == 0 else float(TP_VAL[a]), "stop": None if b == 0 else float(SL_VAL[b]), "periodo": "2021-01-04..2024-12-29",
                                                      "m": m7.MM}, "giornaliera con candele a 1 ora", nd,
                           {"composto": float(s["E"][-1] - 1), "sharpe_365": sh, "discesa_oraria": float((X / np.maximum.accumulate(X) - 1).min()), "uscite_presa": s["tp"], "uscite_stop": s["sl"],
                            "stop_conto_vero": len(s["eventi"])}, "cercata sul 2021-2024", note="la prova in avanti decide", seme=SEME, commit=cm)
    log(f"[64 coppie] {time.time() - t0:.0f}s")
    gi, comp, dd, punt = scegli(Es, Xs, nd)
    mappa = pd.DataFrame(comp.reshape(8, 8), index=["nessuna" if not np.isfinite(x) else f"TP{100 * x:.0f}" for x in TP_VAL], columns=["nessuno" if not np.isfinite(x) else f"SL{100 * x:.0f}" for x in SL_VAL])
    mappa.to_csv(RIS / "mappa_composto_64.csv")
    pd.DataFrame(dd.reshape(8, 8), index=mappa.index, columns=mappa.columns).to_csv(RIS / "mappa_discesa_64.csv")
    ordine = np.argsort(-np.where(dd >= dd[0] - 1e-12, punt, -np.inf))[:10]
    top = [{"coppia": [None if i // 8 == 0 else float(TP_VAL[i // 8]), None if i % 8 == 0 else float(SL_VAL[i % 8])], "composto": float(comp[i]), "composto_lisciato_log": float(punt[i]),
            "discesa": float(dd[i]), "uscite_presa": runs[i]["tp"], "uscite_stop": runs[i]["sl"]} for i in ordine]
    migliore = {"coppia": [None if gi // 8 == 0 else float(TP_VAL[gi // 8]), None if gi % 8 == 0 else float(SL_VAL[gi % 8])], "composto": float(comp[gi]), "discesa": float(dd[gi]),
                "composto_senza_regola": float(comp[0]), "discesa_senza_regola": float(dd[0])}
    log(f"[migliore su 2021-2024] {migliore}")

    # ---------------- 4. la prova in avanti
    scelte = {}
    for Y in (2022, 2023, 2024):
        n_pref = int((anno < Y).sum())
        g_, c_, d_, p_ = scegli(Es, Xs, n_pref)
        scelte[Y] = {"indice": g_, "coppia": [None if g_ // 8 == 0 else float(TP_VAL[g_ // 8]), None if g_ % 8 == 0 else float(SL_VAL[g_ % 8])], "composto_sul_prima": float(c_[g_]),
                     "discesa_sul_prima": float(d_[g_]), "discesa_senza_regola_sul_prima": float(d_[0])}
        prove.registra(ID, f"scelta_{Y}", {"anno_applicato": Y, "scelta_su": f"2021-01-04..{Y - 1}-12-31"}, "scelta sugli anni prima", n_pref, scelte[Y], "scelta", seme=SEME, commit=cm)
        log(f"[scelta {Y}] {scelte[Y]['coppia']}")
    epoca = {Y: (pd.Timestamp(f"{Y}-01-01") - pd.Timestamp("1970-01-01")).days for Y in (2022, 2023, 2024, 2025)}

    def coppia_giorno(g):
        for Y in (2022, 2023, 2024):
            if epoca[Y] <= g < epoca[Y + 1]:
                return divmod(scelte[Y]["indice"], 8)
        return (0, 0)
    sa = simula4(P, T, cx, D, costi, coppia_giorno)
    i0 = int(np.flatnonzero(anno == 2022)[0])
    sa["chiusure"] = [{"giorno": g} for g, _ in sa["uscite"]]
    mv, rg, E2, wk, lun = m8.serie_in_avanti(sa, giorni, i0)
    sb = simula4(P, T, cx, D, costi, lambda g: (0, 0))
    sb["chiusure"] = []
    mb, rgb, E2b, wkb, lunb = m8.serie_in_avanti(sb, giorni, i0)
    vault.controlla_serie(pd.Series(rg, index=giorni[i0:]), "giorni")
    pd.DataFrame({"giorno": giorni[i0:], "rendimento": rg, "capitale_fine_giorno": E2}).to_csv(RIS / "giorni_avanti_TS.csv.gz", index=False)
    pd.DataFrame({"giorno": giorni[i0:], "rendimento": rgb, "capitale_fine_giorno": E2b}).to_csv(RIS / "giorni_avanti_senza_regola.csv.gz", index=False)
    # ---------------- 5. esame e quattro punti
    nuove, cand_ = {}, {}
    for v in ("A", "B", "C", "D"):
        f = pd.read_csv(m7.RIS / f"giorni_G1_{v}.csv.gz")
        Eall = np.concatenate([[1.0], f["capitale_fine_giorno"].to_numpy()])
        w_ = Eall[7::7] / Eall[:-7:7] - 1
        nuove[f"257 G1 {v}"] = pd.Series(w_, index=(giorni[0] + 7 * np.arange(len(w_))).astype(np.int64))
    nuove["272 G1 TS"] = pd.Series(wk, index=lun.astype(np.int64))
    cand_["272 G1 TS"] = {**te.numeri_settimana(nuove["272 G1 TS"]), "annuo": float(mv["rendimento_composto"]), "per_anno": mv["per_anno_composto"]}
    ex = ast.esame(nuove, cand_)
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=m7.conv))
    diff = pd.Series(wk - wkb)
    neff = len(diff) * ast.rapporto_robusto(diff.to_numpy(), ast.RITARDI)
    sdv = diff.std(ddof=1)
    tt = float(diff.mean() / (sdv / math.sqrt(neff))) if sdv > 0 else 0.0
    iv = ex["candidate"]["272 G1 TS"]["in_vigore"]
    p1 = bool(mv["sharpe_365"] >= mb["sharpe_365"] + 0.10 and mv["rendimento_composto"] > mb["rendimento_composto"])
    p2 = bool(mv["discesa_con_chiusure_orarie"] >= mb["discesa_con_chiusure_orarie"] - 1e-12)
    p3 = bool(all(x > 0 for x in mv["per_anno_composto"].values()))
    p4 = bool(iv["esito"] == "PROMETTENTE")
    esito = "promettente" if (p1 and p2 and p3 and p4) else "non promettente"
    ris = {"p1": p1, "p2": p2, "p3": p3, "p4": p4, "esito": esito, "con_regola": mv, "senza_regola": mb, "esame": iv, "diff_settimane_media": float(diff.mean()), "diff_settimane_t_efficaci": tt,
           "scelte": scelte, "uscite_presa": sa["tp"], "uscite_stop": sa["sl"], "giorni_con_uscite": len(sa["uscite"]), "stop_conto_vero": len(sa["eventi"])}
    prove.registra(ID, "G1_in_avanti", {"periodo": "2022-01-01..2024-12-29", "scelte": {str(k): v["coppia"] for k, v in scelte.items()}}, "giornaliera con candele a 1 ora", mv["giorni"], ris, esito, seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"riassunto_candele": riass, "migliore_2021_2024": migliore, "prime_10": top, "in_avanti": ris, "controlli": par}, indent=1, default=m7.conv))
    log(f"in avanti: {esito} comp {mv['rendimento_composto']:+.2f}/{mb['rendimento_composto']:+.2f} sharpe {mv['sharpe_365']:.2f}/{mb['sharpe_365']:.2f} disc {mv['discesa_con_chiusure_orarie']:.3f}/{mb['discesa_con_chiusure_orarie']:.3f} punti {int(p1)}{int(p2)}{int(p3)}{int(p4)}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
