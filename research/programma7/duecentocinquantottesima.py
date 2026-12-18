"""Prova 258 (DUECENTOCINQUANTOTTESIMA.md, regole 133120c): le soglie dentro la giornata cercate sui dati (stop del giorno, presa di guadagno,
uscita dal picco), scelte sugli anni prima e provate sull'anno dopo. G1, G11, F5 e G1 neutra al 300%.

Il motore orario e i periodi sono quelli della prova 257 (`duecentocinquantasettesima.py`, importato, non cambiato). Qui:
* `simula2`: copia di `simula` della 257 con la regola data da una funzione del giorno (soglie S, T oppure A, R); senza regola e con le
  regole della 257 deve ridare byte per byte le serie della 257 (controllo all'inizio);
* il motore veloce (`veloce`): per ogni periodo precalcola i 24 valori orari e le spese e fa girare tutte le 1.757 regole di una strategia
  insieme. E' il motore della 257 senza lo stop del conto vero (scatta 1-2 volte in 4 anni): serve per CERCARE; si controlla contro `simula2`
  con stop spento. La prova in avanti usa invece `simula2` intero, con lo stop del conto vero.

Uso (dalla radice del repo):  python3 -m research.programma7.duecentocinquantottesima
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

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentocinquantottesima"
RIS7 = m7.RIS
ID = "duecentocinquantottesima"
SEME = 258
STRAT = ("G1", "G11", "F5", "G1N")
SOGLIA_STOP = m7.SOGLIA_STOP
lun_ok = m7.lun_ok

# ----------------------------------------------------------------------------- le griglie (fisse)
S_VAL = np.concatenate([[np.inf], np.array([(0.5 + 0.25 * i) / 100 for i in range(31)])])      # nessuno, 0,50%..8,00%
T_VAL = np.concatenate([[np.inf], np.array([(1.0 + 0.25 * i) / 100 for i in range(45)])])      # nessuna, 1,00%..12,00%
A_VAL = np.array([(1.0 + 0.5 * i) / 100 for i in range(15)])                                   # 1,0%..8,0%
R_VAL = np.array([(0.5 + 0.25 * i) / 100 for i in range(19)])                                  # 0,50%..5,00%
NS, NT, NA, NR = len(S_VAL), len(T_VAL), len(A_VAL), len(R_VAL)
N_ST, N_PK = NS * NT, NA * NR
assert (NS, NT, NA, NR) == (32, 46, 15, 19) and N_ST == 1472 and N_PK == 285
S_ARR = np.repeat(S_VAL, NT)
T_ARR = np.tile(T_VAL, NS)
A_ARR = np.repeat(A_VAL, NR)
R_ARR = np.tile(R_VAL, NA)


def regola_di(i):
    """La regola numero i (0..1756) come tupla per simula2: ('ST', S, T) oppure ('PK', A, R); None = nessuna regola."""
    if i < N_ST:
        S, T = S_ARR[i], T_ARR[i]
        if not np.isfinite(S) and not np.isfinite(T):
            return None
        return ("ST", None if not np.isfinite(S) else float(S), None if not np.isfinite(T) else float(T))
    j = i - N_ST
    return ("PK", float(A_ARR[j]), float(R_ARR[j]))


# ----------------------------------------------------------------------------- il motore pieno (copia di `simula` della 257)
def simula2(P, regola_giorno, stop=True, restart="giusto"):
    """regola_giorno(giorno_dall_epoca) -> None | ('ST', S, T) | ('PK', A, R). Per il resto uguale a `simula` della 257."""
    H, n, ND = P["H"], P["n"], P["H"] // 24
    day0, costo = P["day0"], P["costo"]
    cap, massimo, cap_fase, fuori_fino, piatto = 1.0, 1.0, 1.0, -1, False
    E = np.zeros(n * ND)
    Xh = np.zeros(n * H)
    spese_tot = 0.0
    eventi, chiusure = [], []
    for k in range(n):
        base = k * H
        if k < fuori_fino:
            Xh[base:base + H] = cap
            E[k * ND:(k + 1) * ND] = cap
            continue
        if k == fuori_fino:
            cap_fase, massimo, piatto = cap, cap, True
        nz, C, w = P["nz"][k], P["C"][k], P["w"][k]
        spseg = P["apertura"](k) if (piatto and k > 0) else P["sp_n"][k]
        piatto = False
        run_max = massimo
        start, capS = 0, cap
        Xh[base:base + H] = np.nan
        while start < H:
            Crel = C if start == 0 else C[start:] / C[start - 1]
            V = 1 + (Crel - 1) @ w - spseg
            spese_tot += spseg
            ev = None
            mx = -np.inf
            V0 = 1 - spseg
            for t in range(start, H):
                j = t - start
                hd = t % 24
                if hd == 0:
                    mx = -np.inf
                    V0 = (1 - spseg) if t == start else V[j - 1]
                v = capS * V[j]
                run_max = max(run_max, v)
                Xh[base + t] = v
                if stop and v <= max(SOGLIA_STOP * run_max, SOGLIA_STOP * cap_fase):
                    ev = ("stop", t)
                    break
                if hd <= 22:
                    rg = regola_giorno(int(day0[k]) + t // 24)
                    if rg is not None:
                        g = V[j] / V0 - 1
                        if rg[0] == "ST":
                            if (rg[1] is not None and g <= -rg[1]) or (rg[2] is not None and g >= rg[2]):
                                ev = ("soglia", t)
                        else:
                            if mx >= rg[1] and g <= mx - rg[2]:
                                ev = ("soglia", t)
                            else:
                                mx = max(mx, g)
                        if ev:
                            break
            fine_t = (H - 1) if ev is None else ev[1]
            for dday in range(start // 24, fine_t // 24):
                E[k * ND + dday] = capS * (V[24 * dday + 23 - start] - P["fund"][k] * (24 * dday + 24 - start) / H)
            if ev is None:
                if start == 0:
                    r = P["lordo"][k] - spseg - P["fund"][k]
                else:
                    r = (V[-1] - 1) - P["fund"][k] * (H - start) / H
                cap = capS * (1 + r)
                massimo = max(run_max, cap)
                E[k * ND + ND - 1] = cap
                break
            t = ev[1]
            j = t - start
            chius = float((np.abs(w) * Crel[j] * costo[nz]).sum())
            f = P["fund"][k] * (j + 1) / H
            r = (V[j] - 1) - f - chius
            spese_tot += chius
            valore = capS * V[j]
            cap = capS * (1 + r)
            E[k * ND + t // 24:(k + 1) * ND] = cap
            Xh[base + t + 1:base + H] = cap
            if ev[0] == "stop":
                D = int(day0[k]) + t // 24
                if restart == "158":
                    fuori_fino = lun_ok(k + 3)
                else:
                    fuori_fino = int(np.searchsorted(day0, lun_ok(D + 3), side="left"))
                eventi.append({"giorno": int(day0[k]) + t // 24, "ora": t % 24, "valore_conto": float(valore), "riparte_periodo": int(fuori_fino),
                               "conto_dopo": float(cap)})
                break
            chiusure.append({"giorno": int(day0[k]) + t // 24, "ora": t % 24})
            nuovo = (t // 24 + 1) * 24
            if nuovo < H:
                start, capS, spseg = nuovo, cap, P["apertura"](k)
                continue
            massimo = max(run_max, cap)
            piatto = True
            break
    return {"E": E, "Xh": np.where(np.isnan(Xh), 0, Xh), "spese_tot": spese_tot, "eventi": eventi, "chiusure": chiusure, "cap": cap}


# ----------------------------------------------------------------------------- il motore veloce (tutte le regole insieme, senza lo stop del conto vero)
def veloce(P):
    """Per ogni periodo precalcola i valori orari; poi un solo giro sui giorni per tutte le 1.757 regole. Restituisce (E, DD):
    E[giorno, regola] = valore del conto a fine giorno; DD[giorno, regola] = punto piu' basso del giorno rispetto al massimo (alle chiusure orarie)."""
    H, n, ND = P["H"], P["n"], P["H"] // 24
    costo = P["costo"]
    nR = N_ST + N_PK
    code = np.zeros(nR, dtype=int)             # 0: inizio periodo normale; 1: inizio periodo dopo chiusura (spese piene); 1+sd: segmento da giorno sd
    capS = np.ones(nR)
    picco = np.ones(nR)
    E = np.zeros((n * ND, nR))
    DD = np.zeros((n * ND, nR))
    ore = np.arange(24)
    cache = {}

    def tab(k, c):
        if (k, c) not in cache:
            start = 0 if c < 2 else (c - 1) * 24
            spseg = P["sp_n"][k] if c == 0 else P["apertura"](k)
            nz, C, w = P["nz"][k], P["C"][k], P["w"][k]
            Crel = C if start == 0 else C[start:] / C[start - 1]
            V = 1 + (Crel - 1) @ w - spseg
            ch = (np.abs(w)[None, :] * Crel * costo[nz][None, :]).sum(axis=1)
            cache[(k, c)] = (V, ch, start, spseg)
        return cache[(k, c)]

    for k in range(n):
        fund, lordo = P["fund"][k], P["lordo"][k]
        for dd in range(ND):
            giorno = k * ND + dd
            code0 = code.copy()
            for c in np.unique(code0):
                ids = np.flatnonzero(code0 == c)
                V, ch, start, spseg = tab(k, int(c))
                j0 = 24 * dd - start
                Vd = V[j0:j0 + 24]
                V0 = (1 - spseg) if j0 == 0 else V[j0 - 1]
                G = Vd / V0 - 1
                fcum = fund * (np.arange(j0, j0 + 24) + 1) / H
                chd = ch[j0:j0 + 24]
                eh = np.full(len(ids), 23)
                m_st = ids < N_ST
                if m_st.any():
                    a = ids[m_st]
                    cm = np.minimum.accumulate(G[:23])
                    cx = np.maximum.accumulate(G[:23])
                    eh[m_st] = np.minimum(np.searchsorted(-cm, S_ARR[a], side="left"), np.searchsorted(cx, T_ARR[a], side="left"))
                if (~m_st).any():
                    b = ids[~m_st] - N_ST
                    pm = np.maximum.accumulate(G[:22])
                    cond = (pm[None, :] >= A_ARR[b][:, None]) & (G[1:23][None, :] <= pm[None, :] - R_ARR[b][:, None])
                    prima = np.where(cond.any(axis=1), cond.argmax(axis=1) + 1, 23)
                    eh[~m_st] = prima
                ev = eh < 23
                cS = capS[ids]
                Xd = cS[:, None] * Vd[None, :]
                cap_ev = cS * (1 + (Vd[np.minimum(eh, 22)] - 1) - fcum[np.minimum(eh, 22)] - chd[np.minimum(eh, 22)])
                Xd = np.where(ev[:, None] & (ore[None, :] > eh[:, None]), cap_ev[:, None], Xd)
                runp = np.maximum(picco[ids][:, None], np.maximum.accumulate(Xd, axis=1))
                DD[giorno, ids] = (Xd / runp).min(axis=1) - 1
                picco[ids] = runp[:, -1]
                # fine del giorno
                Eday = np.where(ev, cap_ev, cS * (Vd[23] - fcum[23]))
                if dd == ND - 1:
                    if start == 0:
                        r_end = lordo - spseg - fund
                    else:
                        r_end = (V[-1] - 1) - fund * (H - start) / H
                    cap_end = np.where(ev, cap_ev, cS * (1 + r_end))
                    Eday = cap_end
                    code[ids] = np.where(ev, 1, 0)
                    capS[ids] = cap_end
                else:
                    code[ids] = np.where(ev, dd + 2, c)
                    capS[ids] = np.where(ev, cap_ev, cS)
                E[giorno, ids] = Eday
    return E, DD


def metriche_rapide(E, DD, n):
    """Guadagno composto, Sharpe dei giorni e discesa sulle prime n giornate, per tutte le regole."""
    Ep = E[:n]
    Eall = np.vstack([np.ones((1, Ep.shape[1])), Ep])
    rg = Ep / Eall[:-1] - 1
    sd = rg.std(axis=0, ddof=1)
    sh = np.where(sd > 0, rg.mean(axis=0) / np.where(sd > 0, sd, 1) * math.sqrt(365), 0.0)
    return Ep[-1] - 1, sh, DD[:n].min(axis=0)


def liscio(valore, forma):
    """Media del valore sulla regola e sulle vicine della griglia (le 8 intorno, quelle che esistono)."""
    M = valore.reshape(forma)
    nr, nc = forma
    P_ = np.full((nr + 2, nc + 2), np.nan)
    P_[1:-1, 1:-1] = M
    acc = np.zeros(forma)
    cnt = np.zeros(forma)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            blocco = P_[1 + di:1 + di + nr, 1 + dj:1 + dj + nc]
            ok = np.isfinite(blocco)
            acc += np.where(ok, blocco, 0.0)
            cnt += ok
    return (acc / cnt).ravel()


def scegli(E, DD, n, griglia):
    """Sceglie la regola sui primi n giorni: guadagno composto lisciato piu' alto, discesa non piu' profonda della base; a parita' la soglia piu' larga.
    Restituisce (indice globale, punteggio, composto, discesa, discesa della base)."""
    comp, sh, dd = metriche_rapide(E, DD, n)
    dd_base = dd[0]
    logg = np.log(np.maximum(1 + comp, 1e-12))
    if griglia == "ST":
        sl = slice(0, N_ST)
        punt = liscio(logg[sl], (NS, NT))
        larghezza = np.stack([S_ARR, T_ARR], axis=1)
        off = 0
    else:
        sl = slice(N_ST, N_ST + N_PK)
        punt = liscio(logg[sl], (NA, NR))
        larghezza = np.stack([A_ARR, R_ARR], axis=1)
        off = N_ST
    ok = dd[sl] >= dd_base - 1e-12
    cand = np.flatnonzero(ok)
    if len(cand) == 0:           # nessuna regola della griglia ha la discesa non piu' profonda della base: si resta senza regola
        return 0, float("nan"), float(comp[0]), float(dd[0]), float(dd_base)
    # ordine: punteggio piu' alto, poi soglie piu' larghe (stop e presa: nessuna = piu' larga; picco: A e R piu' grandi)
    chiave = np.lexsort((larghezza[cand, 1], larghezza[cand, 0], np.round(punt[cand], 12)))
    best = cand[chiave[-1]]
    gi = off + int(best)
    return gi, float(punt[best]), float(comp[gi]), float(dd[gi]), float(dd_base)


# ----------------------------------------------------------------------------- utilita'
def csv_giorni(giorni, rg, E):
    b = io.StringIO()
    pd.DataFrame({"giorno": giorni, "rendimento": rg, "capitale_fine_giorno": E}).to_csv(b, index=False)
    return b.getvalue().encode()


def anno_di(giorni):
    return pd.to_datetime(np.asarray(giorni) * 86400, unit="s").year.to_numpy()


def serie_in_avanti(s, giorni, i0):
    """Metriche della serie dal giorno i0 (1 gennaio 2022) alla fine, con il capitale riportato a 1."""
    E = s["E"]
    base_cap = E[i0 - 1]
    E2 = E[i0:] / base_cap
    Eall = np.concatenate([[1.0], E2])
    rg = E2 / Eall[:-1] - 1
    X = np.concatenate([[1.0], s["Xh"][i0 * 24:] / base_cap])
    sd = rg.std(ddof=1)
    gg = giorni[i0:]
    anno = anno_di(gg)
    # settimane da lunedi a lunedi, dal primo lunedi' del periodo
    iM = int(np.flatnonzero(((gg + 3) % 7) == 0)[0])
    nw = (len(gg) - iM) // 7
    wk = np.array([E2[iM + 7 * w + 6] / (E2[iM + 7 * w - 1] if iM + 7 * w > 0 else 1.0) - 1 for w in range(nw)])
    lun = gg[iM] + 7 * np.arange(nw)
    return {"rendimento_composto": float(E2[-1] - 1), "sharpe_365": float(rg.mean() / sd * math.sqrt(365)) if sd > 0 else 0.0,
            "discesa_con_chiusure_orarie": float((X / np.maximum.accumulate(X) - 1).min()),
            "per_anno_composto": {int(a): float(np.prod(1 + rg[anno == a]) - 1) for a in sorted(set(anno))}, "giorni": int(len(rg)),
            "chiusure": int(sum(1 for c in s["chiusure"] if c["giorno"] >= gg[0])), "stop_scatti": int(sum(1 for c in s["eventi"] if c["giorno"] >= gg[0]))}, rg, E2, wk, lun


def main() -> int:
    from research.programma6 import asticella as ast, cinquantaseiesima as cs, terza as te
    from research.programma7 import prima as pr, ventiquattresima as f5n
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = m7.commit()
    log = lambda x: print(x, flush=True)
    cx = m7.contesto()
    giorni_g = cx["giorni"]
    # G1 neutra: i suoi pesi di ogni giorno come in ventiseiesima.py, al 100%; qui al 300% come le altre
    pan, ps = cx["pan"], cx["ps"]
    from research.programma6 import sesta as se
    idx = giorni_g - pan["t0"]
    Ud = pr.universo_del_giorno(giorni_g, ps["lunedi"], ps["U"])
    beta = f5n.beta_delle_monete(pan, Ud, idx)
    WN = f5n.scala_neutra(cx["W"]["G1"], beta)[0]
    cx["W"]["G1N"] = WN
    P = {"G1": m7.periodi_G(cx, "G1"), "G11": m7.periodi_G(cx, "G11"), "F5": m7.periodi_F5(cx), "G1N": m7.periodi_G(cx, "G1N")}
    gs = {s: giorni_g for s in ("G1", "G11", "G1N")}
    gs["F5"] = (P["F5"]["day0"][0] + np.arange(208 * 7)).astype(np.int64)
    assert all(g[-1] == 20086 and g[0] == 18631 for g in gs.values())
    anni = {s: anno_di(gs[s]) for s in STRAT}
    log(f"[pronto] {time.time() - t0:.0f}s")

    # ---------------- 1. controlli
    par = {"commit": cm}
    # 1a. senza regola e con le regole della 257: byte per byte
    ident = {}
    for strat in ("G1", "G11", "F5"):
        s = simula2(P[strat], lambda g: None, True)
        mt, rg, wk = m7.metriche(s, gs[strat], None)
        with gzip.open(RIS7 / f"base_{strat}.csv.gz", "rb") as f:
            ident[f"base_{strat}"] = bool(f.read() == csv_giorni(gs[strat], rg, s["E"]))
        for v, r257 in (("A", ("ST", None, 0.05)), ("B", ("ST", None, 0.03)), ("C", ("ST", None, 0.07)), ("D", ("PK", 0.03, 0.02))):
            s = simula2(P[strat], lambda g, r=r257: r, True)
            mt, rg, wk = m7.metriche(s, gs[strat], None)
            with gzip.open(RIS7 / f"giorni_{strat}_{v}.csv.gz", "rb") as f:
                ident[f"{strat}_{v}"] = bool(f.read() == csv_giorni(gs[strat], rg, s["E"]))
    par["serie_257_identiche_byte_per_byte"] = ident
    par["serie_257_tutte_identiche"] = bool(all(ident.values()))
    # 1b. G1N al 100%: parita' con ventiseiesima (settimane prima del 27 febbraio 2023, dove i pesi del pannello tagliato e quelli salvati coincidono, P45)
    W1n = WN
    mercato = te.conto(W1n, cx["R"], cx["F"], cx["costo"])
    spese, n_tot, n_lim, n_senza = cs.spese_a_limite(W1n, cx["R"], giorni_g, cx["simboli"], cx["costo"], ore_di=cx["ore"])
    lim = mercato.copy()
    lim["spese"] = spese
    lim["netto"] = lim["lordo"] - lim["spese"] - lim["funding"]
    lim["netto_doppio"] = lim["lordo"] - 2 * lim["spese"] - lim["funding"]
    sett = pr.per_settimana(lim, giorni_g)
    rif = pd.read_csv(Path(__file__).parent / "risultati_ventiseiesima" / "settimane_G1N.csv.gz", index_col=0)
    fino = m7.sc_giorno_2023 if hasattr(m7, "sc_giorno_2023") else (pd.Timestamp("2023-02-27") - pd.Timestamp("1970-01-01")).days
    c = [i for i in sett.index if i in rif.index and i < fino]
    dif = {col: float(np.abs(sett.loc[c, col].to_numpy() - rif.loc[c, col].to_numpy()).max()) for col in ("lordo", "funding", "giro", "spese", "netto")}
    rel_spese = float(sett.loc[c, "spese"].mean() / rif.loc[c, "spese"].mean() - 1)
    par["G1N_parita_100pc"] = {"settimane_confrontate": len(c), "differenza_massima": dif, "spese_media_mia_contro_file_relativa": rel_spese,
                               "nota": "pesi (lordo, funding, giro) uguali a 1e-9; le spese a limite del file di ventiseiesima (7 dicembre) differiscono di qualche punto per cento (stessa famiglia di P45): non decidono il controllo (la parita' e' sui pesi); la differenza e' scritta nei risultati",
                               "regge": bool(max(dif[x] for x in ("lordo", "funding", "giro")) < 1e-9)}
    prove.registra(ID, "controllo_257_e_G1N", {"controllo": "serie 257 byte per byte; G1N al 100% contro ventiseiesima prima del 27 febbraio 2023"},
                   "giornaliera con candele a 1 ora", len(ident), {"identiche": par["serie_257_tutte_identiche"], "G1N": par["G1N_parita_100pc"]},
                   "regge" if (par["serie_257_tutte_identiche"] and par["G1N_parita_100pc"]["regge"]) else "NON regge", note="controllo, non variante",
                   seme=SEME, commit=cm)
    log(f"[controlli] 257 identiche {sum(ident.values())}/{len(ident)}; G1N parita' (pesi {max(dif[x] for x in ['lordo', 'funding', 'giro']):.1e}, spese {rel_spese:+.3f}) {par['G1N_parita_100pc']['regge']}")
    (RIS / "controlli.json").write_text(json.dumps(par, indent=1, default=m7.conv))
    if not (par["serie_257_tutte_identiche"] and par["G1N_parita_100pc"]["regge"]):
        log("UN CONTROLLO NON TORNA: mi fermo")
        return 1

    # ---------------- 2. il motore veloce per ogni strategia e il suo controllo contro simula2 (senza stop del conto vero)
    EE, DDm = {}, {}
    rng = np.random.default_rng(SEME)
    cvf = {}
    for strat in STRAT:
        EE[strat], DDm[strat] = veloce(P[strat])
        scelte = [0] + [int(x) for x in rng.integers(1, N_ST, 5)] + [int(x) for x in rng.integers(N_ST, N_ST + N_PK, 4)]
        dmax, ddmax = 0.0, 0.0
        for i in scelte:
            rg_ = regola_di(i)
            s = simula2(P[strat], lambda g, r=rg_: r, False)
            dmax = max(dmax, float(np.abs(s["E"] / EE[strat][:, i] - 1).max()))
            X = np.concatenate([[1.0], s["Xh"]])
            ddmax = max(ddmax, abs(float((X / np.maximum.accumulate(X) - 1).min()) - float(DDm[strat][:, i].min())))
        cvf[strat] = {"regole_controllate": scelte, "differenza_relativa_massima_E": dmax, "differenza_massima_discesa": ddmax}
        log(f"[veloce {strat}] {time.time() - t0:.0f}s controllo contro simula2: E {dmax:.1e} discesa {ddmax:.1e}")
    par["motore_veloce_contro_simula2_senza_stop"] = cvf
    (RIS / "controlli.json").write_text(json.dumps(par, indent=1, default=m7.conv))
    if max(max(v["differenza_relativa_massima_E"], v["differenza_massima_discesa"]) for v in cvf.values()) > 1e-8:
        log("IL MOTORE VELOCE NON COINCIDE CON simula2: mi fermo")
        return 1

    # ---------------- 3. la ricerca su tutto il 2021-2024 e ogni regola nel registro
    full = {}
    for strat in STRAT:
        nd = len(gs[strat])
        comp, sh, dd = metriche_rapide(EE[strat], DDm[strat], nd)
        full[strat] = (comp, sh, dd)
        for i in range(N_ST + N_PK):
            if i < N_ST:
                par_r = {"strategia": strat, "griglia": "stop_e_presa", "stop_giorno": None if not np.isfinite(S_ARR[i]) else float(S_ARR[i]),
                         "presa_di_guadagno": None if not np.isfinite(T_ARR[i]) else float(T_ARR[i]), "periodo": "2021-01-04..2024-12-29", "m": m7.MM}
                idv = f"{strat}_ST_{i}"
            else:
                par_r = {"strategia": strat, "griglia": "picco", "A": float(A_ARR[i - N_ST]), "R": float(R_ARR[i - N_ST]), "periodo": "2021-01-04..2024-12-29", "m": m7.MM}
                idv = f"{strat}_PK_{i - N_ST}"
            prove.registra(ID, idv, par_r, "giornaliera con candele a 1 ora (motore veloce, senza stop del conto vero)", nd,
                           {"composto": float(comp[i]), "sharpe_365": float(sh[i]), "discesa": float(dd[i])}, "cercata sul 2021-2024",
                           note="regola della ricerca; la prova in avanti decide", seme=SEME, commit=cm)
    log(f"[registro 7028 regole] {time.time() - t0:.0f}s")
    migliori, mappe = {}, {}
    for strat in STRAT:
        nd = len(gs[strat])
        comp, sh, dd = full[strat]
        migliori[strat] = {}
        for gr in ("ST", "PK"):
            gi, punt, c_, d_, dbase = scegli(EE[strat], DDm[strat], nd, gr)
            sl = slice(0, N_ST) if gr == "ST" else slice(N_ST, N_ST + N_PK)
            logg = np.log(np.maximum(1 + comp, 1e-12))
            forma = (NS, NT) if gr == "ST" else (NA, NR)
            punt_all = liscio(logg[sl], forma)
            ok = dd[sl] >= dd[0] - 1e-12
            ordine = [i for i in np.argsort(-np.where(ok, punt_all, -np.inf))[:10]]
            top = []
            for i in ordine:
                g_ = int(i) + (0 if gr == "ST" else N_ST)
                top.append({"indice": g_, "regola": regola_di(g_), "composto": float(comp[g_]), "composto_lisciato_log": float(punt_all[i]),
                            "sharpe": float(sh[g_]), "discesa": float(dd[g_])})
            migliori[strat][gr] = {"scelta": {"indice": gi, "regola": regola_di(gi), "punteggio": punt, "composto": c_, "discesa": d_, "discesa_base": dbase}, "prime_10": top,
                                   "base": {"composto": float(comp[0]), "sharpe": float(sh[0]), "discesa": float(dd[0])}}
        pd.DataFrame(comp[:N_ST].reshape(NS, NT), index=[("nessuno" if not np.isfinite(x) else f"{100 * x:.2f}") for x in S_VAL],
                     columns=[("nessuna" if not np.isfinite(x) else f"{100 * x:.2f}") for x in T_VAL]).to_csv(RIS / f"mappa_composto_stop_x_presa_{strat}.csv.gz")
        pd.DataFrame(comp[N_ST:].reshape(NA, NR), index=[f"{100 * x:.1f}" for x in A_VAL], columns=[f"{100 * x:.2f}" for x in R_VAL]).to_csv(RIS / f"mappa_composto_picco_{strat}.csv.gz")

    # ---------------- 4. la prova in avanti: scelta sugli anni prima, applicata all'anno dopo (motore pieno, con lo stop del conto vero)
    forward, scelte_anno, serie_av, base_av = {}, {}, {}, {}
    for strat in STRAT:
        i0 = int(np.flatnonzero(anni[strat] == 2022)[0])
        sb = simula2(P[strat], lambda g: None, True)
        mb, rgb, E2b, wkb, lunb = serie_in_avanti(sb, gs[strat], i0)
        base_av[strat] = (mb, rgb, wkb, lunb)
        pd.DataFrame({"giorno": gs[strat][i0:], "rendimento": rgb, "capitale_fine_giorno": E2b}).to_csv(RIS / f"giorni_avanti_{strat}_senza_regola.csv.gz", index=False)
        for gr in ("ST", "PK"):
            sc_y = {}
            for Y in (2022, 2023, 2024):
                n_pref = int((anni[strat] < Y).sum())
                gi, punt, c_, d_, dbase = scegli(EE[strat], DDm[strat], n_pref, gr)
                sc_y[Y] = {"indice": gi, "regola": regola_di(gi), "punteggio": punt, "composto_sul_prima": c_, "discesa_sul_prima": d_, "discesa_base_sul_prima": dbase}
                prove.registra(ID, f"{strat}_{gr}_scelta_{Y}", {"strategia": strat, "griglia": gr, "anno_applicato": Y, "scelta_su": f"2021-01-04..{Y - 1}-12-31", "regola": regola_di(gi)},
                               "scelta sugli anni prima (motore veloce)", n_pref, sc_y[Y], "scelta", seme=SEME, commit=cm)
            scelte_anno[(strat, gr)] = sc_y
            reg_y = {Y: regola_di(sc_y[Y]["indice"]) for Y in sc_y}
            anno_g = lambda g: int(1970 + 0) if False else None
            epoca = {Y: (pd.Timestamp(f"{Y}-01-01") - pd.Timestamp("1970-01-01")).days for Y in (2022, 2023, 2024, 2025)}

            def rule_fn(g, reg_y=reg_y, epoca=epoca):
                for Y in (2022, 2023, 2024):
                    if epoca[Y] <= g < epoca[Y + 1]:
                        return reg_y[Y]
                return None
            s = simula2(P[strat], rule_fn, True)
            mv, rg, E2, wk, lun = serie_in_avanti(s, gs[strat], i0)
            serie_av[(strat, gr)] = (mv, rg, wk, lun)
            vault.controlla_serie(pd.Series(rg, index=gs[strat][i0:]), "giorni")
            pd.DataFrame({"giorno": gs[strat][i0:], "rendimento": rg, "capitale_fine_giorno": E2}).to_csv(
                RIS / f"giorni_avanti_{strat}_{'stop_e_presa' if gr == 'ST' else 'picco'}.csv.gz", index=False)
        log(f"[avanti {strat}] {time.time() - t0:.0f}s")

    # ---------------- 5. l'analisi di tutti i giorni (base senza regola, tutti i giorni, senza lo stop del conto vero)
    livelli = [x / 100 for x in np.arange(-8.0, 12.5, 0.5) if abs(x) > 1e-9]
    bins = ((0, 5), (6, 11), (12, 17), (18, 22))
    ana, ana_ore = {}, {}
    for strat in STRAT:
        Pp = P[strat]
        H, n, ND = Pp["H"], Pp["n"], Pp["H"] // 24
        Gm = []
        for k in range(n):
            nz, C, w = Pp["nz"][k], Pp["C"][k], Pp["w"][k]
            V = 1 + (C - 1) @ w - Pp["sp_n"][k]
            for dd in range(ND):
                Vd = V[24 * dd:24 * dd + 24]
                V0 = (1 - Pp["sp_n"][k]) if dd == 0 else V[24 * dd - 1]
                Gm.append(Vd / V0 - 1)
        Gm = np.array(Gm)
        righe, righe_o = [], []
        for L in livelli:
            sopra = L > 0
            tocca = (Gm[:, :23] >= L).any(axis=1) if sopra else (Gm[:, :23] <= L).any(axis=1)
            fine = Gm[tocca, 23]
            cont = (fine >= L) if sopra else (fine <= L)
            righe.append({"livello": L, "giorni": int(tocca.sum()), "finiscono_oltre_il_livello": int(cont.sum()), "tornano_indietro": int((~cont).sum()),
                          "fine_giorno_medio": float(fine.mean()) if len(fine) else None, "giorni_totali": len(Gm)})
            if round(L * 100, 6) in (-5.0, -3.0, -2.0, 3.0, 5.0, 7.0):
                prima = np.argmax((Gm[:, :23] >= L) if sopra else (Gm[:, :23] <= L), axis=1)
                for a, b in bins:
                    m_ = tocca & (prima >= a) & (prima <= b)
                    fe = Gm[m_, 23]
                    co = (fe >= L) if sopra else (fe <= L)
                    righe_o.append({"livello": L, "ore_utc": f"{a}-{b}", "giorni": int(m_.sum()), "finiscono_oltre_il_livello": int(co.sum()),
                                    "tornano_indietro": int((~co).sum()), "fine_giorno_medio": float(fe.mean()) if len(fe) else None})
        ana[strat] = righe
        ana_ore[strat] = righe_o
        pd.DataFrame(righe).to_csv(RIS / f"analisi_giorni_{strat}.csv.gz", index=False)
        pd.DataFrame(righe_o).to_csv(RIS / f"analisi_giorni_per_ora_{strat}.csv.gz", index=False)

    # ---------------- 6. i quattro punti sulle 8 serie in avanti e l'esame
    nuove, cand = {}, {}
    for strat in ("G1", "G11", "F5"):
        for v in ("A", "B", "C", "D"):
            f = pd.read_csv(RIS7 / f"giorni_{strat}_{v}.csv.gz")
            Eall = np.concatenate([[1.0], f["capitale_fine_giorno"].to_numpy()])
            wk = Eall[7::7] / Eall[:-7:7] - 1
            nuove[f"257 {strat} {v}"] = pd.Series(wk, index=(gs[strat][0] + 7 * np.arange(len(wk))).astype(np.int64))
    for (strat, gr), (mv, rg, wk, lun) in serie_av.items():
        n_ = f"258 {strat} {gr}"
        nuove[n_] = pd.Series(wk, index=lun.astype(np.int64))
        cand[n_] = {**te.numeri_settimana(nuove[n_]), "annuo": float(mv["rendimento_composto"]), "per_anno": mv["per_anno_composto"]}
    ex = ast.esame(nuove, cand)
    log(f"[esame] {time.time() - t0:.0f}s")
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=m7.conv))
    tabella = []
    for strat in STRAT:
        b, rgb, wkb, lunb = base_av[strat]
        for gr in ("ST", "PK"):
            r, rg, wk, lun = serie_av[(strat, gr)]
            diff = pd.Series(wk - wkb)
            neff = len(diff) * ast.rapporto_robusto(diff.to_numpy(), ast.RITARDI)
            sdv = diff.std(ddof=1)
            tt = float(diff.mean() / (sdv / math.sqrt(neff))) if sdv > 0 else 0.0
            iv = ex["candidate"][f"258 {strat} {gr}"]["in_vigore"]
            p1 = bool(r["sharpe_365"] >= b["sharpe_365"] + 0.10 and r["rendimento_composto"] > b["rendimento_composto"])
            p2 = bool(r["discesa_con_chiusure_orarie"] >= b["discesa_con_chiusure_orarie"] - 1e-12)
            p3 = bool(all(x > 0 for x in r["per_anno_composto"].values()))
            p4 = bool(iv["esito"] == "PROMETTENTE")
            esito = "promettente" if (p1 and p2 and p3 and p4) else "non promettente"
            riga = {"serie": f"{strat}_{gr}", "p1": p1, "p2": p2, "p3": p3, "p4": p4, "esito": esito, "sharpe": r["sharpe_365"], "sharpe_senza_regola": b["sharpe_365"],
                    "composto": r["rendimento_composto"], "composto_senza_regola": b["rendimento_composto"], "discesa": r["discesa_con_chiusure_orarie"],
                    "discesa_senza_regola": b["discesa_con_chiusure_orarie"], "per_anno": r["per_anno_composto"], "per_anno_senza_regola": b["per_anno_composto"],
                    "chiusure": r["chiusure"], "stop_conto_vero": r["stop_scatti"], "esame_probabilita": iv["probabilita"], "esame_t": iv["t"], "esame_esito": iv["esito"],
                    "diff_settimane_media": float(diff.mean()), "diff_settimane_t_efficaci": tt,
                    "regole_scelte": {Y: scelte_anno[(strat, gr)][Y]["regola"] for Y in (2022, 2023, 2024)}}
            tabella.append(riga)
            prove.registra(ID, f"{strat}_{gr}_in_avanti", {"strategia": strat, "griglia": gr, "periodo": "2022-01-01..2024-12-29", "regole": riga["regole_scelte"]},
                           "giornaliera con candele a 1 ora (motore pieno, con stop del conto vero)", r["giorni"], riga, esito, seme=SEME, commit=cm)
    (RIS / "tabella_in_avanti.json").write_text(json.dumps({"tabella": tabella, "scelte_anno": {f"{a}_{b}": v for (a, b), v in scelte_anno.items()}, "migliori_2021_2024": migliori,
                                                           "analisi_giorni": ana, "analisi_per_ora": ana_ore, "riferimento_avanti": {s: base_av[s][0] for s in STRAT}, "controlli": par},
                                                          indent=1, default=m7.conv))
    for r in tabella:
        log(f"{r['serie']:12s} {r['esito']:16s} sharpe {r['sharpe']:.2f}/{r['sharpe_senza_regola']:.2f} comp {r['composto']:+.2f}/{r['composto_senza_regola']:+.2f} "
            f"disc {r['discesa']:.3f}/{r['discesa_senza_regola']:.3f} punti {int(r['p1'])}{int(r['p2'])}{int(r['p3'])}{int(r['p4'])}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
