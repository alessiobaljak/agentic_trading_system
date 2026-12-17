"""Prova 249 (CP): coppie di monete cointegrate dentro lo stesso settore (A) o in tutto l'universo (B), tenute una settimana.
Regole: DUECENTOQUARANTANOVESIMA.md (commit e913c2a, chiusure c6d81be). Solo periodo di sviluppo (fino al 31 dicembre 2024).
Uso (dalla radice del repo):  python3 -m research.programma7.duecentoquarantanovesima [cancello|prova]
"""
from __future__ import annotations

import json
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast, cinquantaseiesima as cs, seconda as sc, sesta as se, terza as te
from research.programma7 import centosettantaquattresima as b
from research.programma7 import ottantesima as o80
from research.programma7 import prima as g1
from research.programma7.centottantaseiesima import composto_senza_migliore, misure
from research.programma7.centottantatreesima import nw_t
from research.programma7.duecentocinquesima import quota
from research.programma7.duecentododicesima import prepara
from research.programma7.duecentotrentunesima import ORE, corr_rango, quota_lato, spese_limite
from research.programma7.duecentoventiquattresima import comp, disc, anni_neg, riferimento_g1, sharpe
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentoquarantanovesima"
ID = "duecentoquarantanovesima"
SEME = 249
FIN, TCRIT, NMAX, ZSOGLIA, PESO = 90, -3.34, 10, 2.0, 0.10
GIRI = 100
QUOTE = {"90_10": 0.9, "80_20": 0.8, "70_30": 0.7}
SCALA = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora, giro pagato per intero"


# ----------------------------------------------------------------------------- statistiche delle coppie di un lunedi'
def coppie_settimana(C: np.ndarray, Lz: np.ndarray, vol: np.ndarray, coins: np.ndarray, secs: np.ndarray, dopo: np.ndarray | None = None) -> dict:
    """C: chiusure (90 x S) della finestra di stima; Lz: ln chiusura del giorno del segnale (S); vol: volume in dollari 90 giorni (S).
    Per ogni coppia la moneta j e' quella con il volume piu' alto. Ritorna array per coppia con i, j, b, t, phi, mezza vita, correlazione, z, z dopo."""
    L = np.log(C)
    Rr = C[1:] / C[:-1] - 1
    out = {k: [] for k in ("i", "j", "b", "t", "phi", "hl", "corr", "z", "zdopo")}
    for j in coins:
        I = coins[(vol[coins] < vol[j]) | ((vol[coins] == vol[j]) & (coins < j))]
        if len(I) == 0:
            continue
        x = L[:, j]
        xm = x.mean()
        xc = x - xm
        Y = L[:, I]
        ym = Y.mean(axis=0)
        Yc = Y - ym
        vx = (xc * xc).sum()
        bb = (xc[:, None] * Yc).sum(axis=0) / vx
        E = Yc - bb[None, :] * xc[:, None]                      # media zero per costruzione (c'e' l'intercetta)
        e0, e1 = E[:-1], E[1:]
        den = (e0 * e0).sum(axis=0)
        phi = (e0 * e1).sum(axis=0) / den
        u = e1 - phi[None, :] * e0
        s2 = (u * u).sum(axis=0) / (len(e1) - 1)                # n-1 gradi di liberta'
        with np.errstate(all="ignore"):
            t = (phi - 1) / np.sqrt(s2 / den)
            hl = -np.log(2) / np.log(phi)
        sd = E.std(axis=0)                                      # ddof 0
        a = ym - bb * xm
        etoday = Lz[I] - a - bb * Lz[j]
        with np.errstate(all="ignore"):
            z = etoday / sd                                     # media di e = 0
        rj, rI = Rr[:, j], Rr[:, I]
        cj, cI = rj - rj.mean(), rI - rI.mean(axis=0)
        with np.errstate(all="ignore"):
            corr = (cj[:, None] * cI).sum(axis=0) / np.sqrt((cj * cj).sum() * (cI * cI).sum(axis=0))
        if dopo is not None:
            with np.errstate(all="ignore"):
                zd = (dopo[I] - a - bb * dopo[j]) / sd
        else:
            zd = np.full(len(I), np.nan)
        out["i"].append(I)
        out["j"].append(np.full(len(I), j))
        for k, v in (("b", bb), ("t", t), ("phi", phi), ("hl", hl), ("corr", corr), ("z", z), ("zdopo", zd)):
            out[k].append(v)
    return {k: (np.concatenate(v) if v else np.array([])) for k, v in out.items()}


def passa(p: dict) -> np.ndarray:
    with np.errstate(invalid="ignore"):
        return ((p["b"] >= 0.5) & (p["b"] <= 2) & (p["t"] <= TCRIT) & (p["phi"] > 0) & (p["phi"] < 1)
                & (p["hl"] >= 1) & (p["hl"] <= 10) & (p["corr"] >= 0.6))


def scegli(p: dict, ok: np.ndarray, ordine=None) -> np.ndarray:
    """Indici delle coppie scelte: per t crescente, ogni moneta una volta sola, fino a 10."""
    idx = np.flatnonzero(ok)
    idx = idx[np.lexsort((p["j"][idx], p["i"][idx], p["t"][idx]))] if ordine is None else idx[ordine[idx]]
    presi, usate = [], set()
    for q in idx:
        i, j = int(p["i"][q]), int(p["j"][q])
        if i in usate or j in usate:
            continue
        presi.append(q)
        usate |= {i, j}
        if len(presi) >= NMAX:
            break
    return np.array(presi, int)


def pesi_da_coppie(p: dict, sel: np.ndarray, S: int) -> np.ndarray:
    w = np.zeros(S)
    for q in sel:
        z = p["z"][q]
        if abs(z) < ZSOGLIA:
            continue
        s = 1.0 if z <= -ZSOGLIA else -1.0                      # z<=-2: long i, short j
        w[int(p["i"][q])] += s * PESO
        w[int(p["j"][q])] -= s * PESO * p["b"][q]
    return w


# ----------------------------------------------------------------------------- conto con giro pagato per intero
def conto_cp(W: np.ndarray, ctx: dict, lun: np.ndarray, R: np.ndarray, F: np.ndarray) -> pd.DataFrame:
    d = te.conto(W, R, F, ctx["costo"])
    n, S = W.shape
    W2, R2 = np.zeros((2 * n, S)), np.zeros((2 * n, S))
    W2[0::2], R2[0::2] = W, R
    lun2 = np.zeros(2 * n, np.int64)
    lun2[0::2], lun2[1::2] = lun, lun + 7
    sp = spese_limite(W2, R2, lun2, ctx["simboli"], ctx["costo"])
    d["spese"] = sp[0::2] + sp[1::2]
    d["giro"] = 2 * np.abs(W).sum(axis=1)
    d["netto"] = d["lordo"] - d["spese"] - d["funding"]
    d.index = lun
    return d


def main(modo: str) -> int:
    RIS.mkdir(exist_ok=True)
    t00 = time.time()
    cm = b.commit()
    log = lambda s: print(s, flush=True)
    pan, ps, ctx, P, sig, se_, sc_, te_ = prepara()
    simboli, S, t0 = ps["simboli"], len(ps["simboli"]), int(pan["t0"])
    lun_all = ps["lunedi"]
    righe = np.flatnonzero(lun_all >= se.INIZIO)
    lun = lun_all[righe]
    assert int(lun[-1]) + 6 <= vault.GIORNO_FINE and int(lun[-1]) == vault.GIORNO_FINE - 6 or int(lun[-1]) + 6 <= vault.GIORNO_FINE
    nW = len(righe)
    R, F, U = ps["R"][righe], ps["F"][righe], ps["U"][righe]
    close, qv = pan["close"], pan["quote_volume"]
    sett = o80.settore_di(simboli)
    # ---------------- statistiche di tutte le coppie per ogni lunedi' ----------------
    PA, PB, PT = [], [], []                                     # tutte le coppie non "altro" (poi A e' un sottoinsieme), e controllo del tempo
    n_pass_B, n_pass_A, n_tot_A = [], [], []
    for r, d in enumerate(lun):
        idx = int(d) - t0
        sl = slice(idx - FIN, idx)
        C = close[sl]
        ok = (np.isfinite(C).all(axis=0) & (C > 0).all(axis=0) & U[r] & (sett != "altro"))
        coins = np.flatnonzero(ok)
        vol = np.nansum(qv[sl], axis=0)
        Cs = np.where(np.isfinite(C) & (C > 0), C, 1.0)
        Lz = np.log(np.where(np.isfinite(close[idx - 1]) & (close[idx - 1] > 0), close[idx - 1], 1.0))
        dopo = np.log(np.where(np.isfinite(close[idx + 6]) & (close[idx + 6] > 0), close[idx + 6], np.nan))
        p = coppie_settimana(Cs, Lz, vol, coins, sett, dopo)
        PB.append(p)
        # controllo del tempo: stima nella finestra spostata, z di oggi
        sl2 = slice(idx - 2 * FIN, idx - FIN)
        C2 = close[sl2]
        ok2 = (np.isfinite(C2).all(axis=0) & (C2 > 0).all(axis=0) & U[r] & (sett != "altro") & np.isfinite(close[idx - 1]) & (close[idx - 1] > 0))
        coins2 = np.flatnonzero(ok2)
        p2 = coppie_settimana(np.where(np.isfinite(C2) & (C2 > 0), C2, 1.0), Lz, np.nansum(qv[sl2], axis=0), coins2, sett)
        PT.append(p2)
    log(f"[stat] {time.time() - t00:.0f}s")
    # maschere A (stesso settore, settore con almeno 5 monete nell'universo della settimana)
    def maschera_A(r, p):
        nsett = {s: int(((sett == s) & U[r]).sum()) for s in set(sett) if s != "altro"}
        return (sett[p["i"].astype(int)] == sett[p["j"].astype(int)]) & np.array([nsett.get(sett[int(i)], 0) >= 5 for i in p["i"]], bool)
    MA = [maschera_A(r, p) for r, p in enumerate(PB)]
    MAT = [maschera_A(r, p) for r, p in enumerate(PT)]
    # ---------------- scelta e pesi per le due varianti ----------------
    def pesi_variante(PP, nome, MM=None):
        W = np.zeros((nW, S))
        info = []
        for r, p in enumerate(PP):
            ok = passa(p)
            if nome == "A":
                ok = ok & (MA[r] if MM is None else MM[r])
            sel = scegli(p, ok)
            W[r] = pesi_da_coppie(p, sel, S)
            info.append((sel, int(ok.sum())))
        return W, info
    WV, INF = {}, {}
    for n in ("A", "B"):
        WV[n], INF[n] = pesi_variante(PB, n)
    # ---------------- F5 e G1 di riferimento ----------------
    W5 = ctx["W5"][righe]
    lg = lun - t0
    ug = g1.universo_del_giorno(lun, lun_all, ps["U"])
    sg = ot_sig = sig[righe]
    from research.programma6 import ottava as ot, ventiquattresima as vq
    fb7 = se.funding_7(pan, lg)
    Wg1 = vq.pesi_banda(np.where(np.isfinite(ot.sigma_30(pan, lg)) & ug, -fb7, np.nan), ug, ot.sigma_30(pan, lg))
    # ---------------- cancello 0 ----------------
    canc = {}
    with np.errstate(all="ignore"):
        r7 = close[lg - 1] / close[lg - 8] - 1
    for n in ("A", "B"):
        W = WV[n]
        att = (np.abs(W).sum(axis=1) > 0)
        n_att = (np.abs(W) > 0).sum(axis=1) / 2
        n_sel = np.array([len(s) for s, _ in INF[n]])
        o = {"settimane": nW, "settimane_con_coppie": int(att.sum()), "coppie_attive_medie": float(n_att.mean()),
             "coppie_scelte_medie": float(n_sel.mean()), "coppie_che_passano_il_controllo_medie": float(np.mean([k for _, k in INF[n]])),
             "quota_stesso_lato_F5": quota_lato(W[att], W5[att]), "quota_stesso_lato_G1": quota_lato(W[att], Wg1[att])}
        sg_ = np.sign(W)
        Um = np.abs(W) > 0
        o["corr_rango_segno_vs_F5"] = corr_rango(np.where(Um, sg_, np.nan), -se.funding_7(pan, lg), Um, minimo=6)
        o["corr_rango_segno_vs_G1"] = corr_rango(np.where(Um, sg_, np.nan), -fb7, Um, minimo=6)
        o["corr_rango_segno_vs_rend7"] = corr_rango(np.where(Um, sg_, np.nan), r7, Um, minimo=6)
        stop = []
        q = [o[f"quota_stesso_lato_{x}"][l] for x in ("F5", "G1") for l in ("long", "short")]
        if np.nanmax(q) > 0.35:
            stop.append("quota stesso lato sopra 35%")
        for k in ("F5", "G1"):
            c = o[f"corr_rango_segno_vs_{k}"]
            if c > 0.30:
                stop.append(f"correlazione per rango con {k} sopra +0,30")
            elif c < -0.30:
                o[f"nota_{k}"] = f"è il contrario di {k}"
        if abs(o["corr_rango_segno_vs_rend7"]) > 0.6:
            stop.append("già provata: inversione a una settimana (correlazione con il rendimento a 7 giorni sopra 0,6)")
        if o["coppie_attive_medie"] < 3:
            stop.append("troppo poche coppie attive (media sotto 3): inconcludente")
        # descrittivi
        ba = ps["R"][righe][:, simboli.index("BTCUSDT")]
        pesoB = (W * ps["R"][righe]).sum(axis=1)
        o["beta_btc_paniere"] = float(np.polyfit(ba, pesoB, 1)[0])
        sp_ = [sett[int(i)] for (s, _), p in zip(INF[n], PB) for i in p["i"][s]]
        o["settore_piu_frequente"] = (pd.Series(sp_).value_counts().index[0] if sp_ else None)
        o["quota_settore_piu_frequente"] = float(pd.Series(sp_).value_counts(normalize=True).iloc[0]) if sp_ else None
        o["si_ferma"], o["motivi"] = bool(stop), stop
        canc[n] = o
    (RIS / "cancello0.json").write_text(json.dumps(canc, indent=1, ensure_ascii=False, default=b.conv))
    for n, o in canc.items():
        prove.registra(ID, f"{n}_cancello0", {"variante": n, "regola": "cancello 0 contro F5 e G1"}, SCALA, nW,
                       {k: v for k, v in o.items() if k != "motivi"}, "FERMATA" if o["si_ferma"] else "passato", note="; ".join(o["motivi"]), seme=SEME, commit=cm)
        log(f"[cancello {n}] attive {o['coppie_attive_medie']:.2f} quota F5 {o['quota_stesso_lato_F5']} G1 {o['quota_stesso_lato_G1']} "
            f"corrF5 {o['corr_rango_segno_vs_F5']:.2f} corrG1 {o['corr_rango_segno_vs_G1']:.2f} r7 {o['corr_rango_segno_vs_rend7']:.2f} -> {'FERMA ' + str(o['motivi']) if o['si_ferma'] else 'passa'}")
    if modo == "cancello":
        return 0
    nomi = [n for n in ("A", "B") if not canc[n]["si_ferma"]]
    for n in ("A", "B"):
        if n not in nomi:
            prove.registra(ID, n, {"variante": n}, SCALA, 0, {}, "non_calcolata", note="fermata dal cancello 0 prima di ogni rendimento", seme=SEME, commit=cm)
    if not nomi:
        return 0
    # ---------------- F5 ricalcolata + controllo di parita' ----------------
    anni_tot = nW * 7 / 365.25
    dF5 = b.conta(dict(ctx, W5=ctx["W5"]), 1.0)
    dF5 = dF5.loc[dF5.index >= se.INIZIO].copy()
    par_f5 = pd.read_csv(QUI.parent / "programma6" / "risultati_controllo_parita" / "settimane_F5.csv.gz", index_col=0)["netto"].reindex(dF5.index)
    parita = float(np.abs(par_f5.to_numpy() - dF5["netto"].to_numpy()).max())
    f5 = dF5["netto"]
    vault.controlla_serie(f5, "settimane")
    dF5.to_csv(RIS / "settimane_F5.csv.gz")
    log(f"[F5] parità con controllo_parita: differenza massima {parita:.2e}")
    # controllo del codice delle spese veloci contro cs.spese_a_limite (su A o B calcolata)
    ser, dfs, info = {"F5": f5}, {}, {"F5": misure(f5, anni_tot)}
    pres = {}
    for n in nomi:
        try:
            d = conto_cp(WV[n], ctx, lun, R, F)
            vault.controlla_serie(d["netto"], "settimane")
            d.to_csv(RIS / f"settimane_{n}.csv.gz")
            ser[n], dfs[n] = d["netto"], d
            m = misure(d["netto"], anni_tot)
            m |= {"spese_annue": float(d["spese"].mean() * 52), "funding_annuo": float(d["funding"].mean() * 52), "giro_medio": float(d["giro"].mean()),
                  "costo_medio_per_unita_di_giro": float(d["spese"].sum() / max(1e-12, d["giro"].sum())),
                  "composto_senza_settimana_migliore": composto_senza_migliore(d["netto"].to_numpy()),
                  "gambe_aperte_totali": int((np.abs(WV[n]) > 0).sum()), "coppie_attive_totali": int((np.abs(WV[n]) > 0).sum() // 2)}
            info[n] = m
            log(f"[{n}] composto {m['rendimento_composto']:+.3f} disc {m['discesa_max']:.3f} sharpe {m['sharpe_52']:.2f} spese/anno {m['spese_annue']:.3f}")
        except Exception as e:  # noqa: BLE001
            prove.registra(ID, n, {"variante": n}, SCALA, nW, {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            raise
    # coppie scelte per settimana (file a parte)
    for n in nomi:
        righe_c = []
        for r, (p, (sel, _)) in enumerate(zip(PB, INF[n])):
            for q in sel:
                righe_c.append({"lunedi": int(lun[r]), "i": simboli[int(p["i"][q])], "j": simboli[int(p["j"][q])], "settore": sett[int(p["i"][q])], "b": p["b"][q],
                                "t": p["t"][q], "mezza_vita": p["hl"][q], "z": p["z"][q], "attiva": bool(abs(p["z"][q]) >= ZSOGLIA), "z_fine_settimana": p["zdopo"][q]})
        cp = pd.DataFrame(righe_c)
        cp.to_csv(RIS / f"coppie_{n}.csv.gz", index=False)
        att = cp[cp["attiva"]]
        info[n]["quota_tornate_verso_la_linea"] = float((np.abs(att["z_fine_settimana"]) < np.abs(att["z"])).mean()) if len(att) else None
    # ---------------- controllo contro il caso ----------------
    caso = {}
    for n in nomi:
        shs = []
        t1 = time.time()
        nattive = [int((np.abs(WV[n][r]) > 0).sum() // 2) for r in range(nW)]
        pool = []
        for r, p in enumerate(PB):
            ok = (p["b"] >= 0.5) & (p["b"] <= 2) & (np.abs(p["z"]) >= ZSOGLIA) & np.isfinite(p["z"])
            if n == "A":
                ok = ok & MA[r]
            pool.append(np.flatnonzero(ok))
        for g in range(GIRI):
            rng = np.random.default_rng(SEME + g)
            Wg = np.zeros((nW, S))
            for r, p in enumerate(PB):
                if nattive[r] == 0 or len(pool[r]) == 0:
                    continue
                presi, usate = [], set()
                for q in rng.permutation(pool[r]):
                    i, j = int(p["i"][q]), int(p["j"][q])
                    if i in usate or j in usate:
                        continue
                    presi.append(q)
                    usate |= {i, j}
                    if len(presi) >= nattive[r]:
                        break
                Wg[r] = pesi_da_coppie(p, np.array(presi, int), S)
            dg = conto_cp(Wg, ctx, lun, R, F)
            shs.append(float(te.numeri_settimana(dg["netto"])["sharpe"]))
        shs = np.array(shs)
        caso[n] = {"sharpe_caso": shs.tolist(), "media": float(shs.mean()), "p95": float(np.percentile(shs, 95)), "sharpe_variante": info[n]["sharpe_52"],
                   "percentile_della_variante": float((shs < info[n]["sharpe_52"]).mean() * 100)}
        log(f"[caso {n}] {time.time() - t1:.0f}s media {shs.mean():.2f} p95 {np.percentile(shs, 95):.2f} variante {info[n]['sharpe_52']:.2f}")
    (RIS / "caso.json").write_text(json.dumps(caso, indent=1))
    # ---------------- controllo del tempo (descrittivo) ----------------
    tempo = {}
    for n in nomi:
        WT = np.zeros((nW, S))
        for r, p in enumerate(PT):
            ok = passa(p)
            if n == "A":
                ok = ok & MAT[r]
            WT[r] = pesi_da_coppie(p, scegli(p, ok), S)
        dt = conto_cp(WT, ctx, lun, R, F)
        tempo[n] = {"coppie_attive_medie": float((np.abs(WT) > 0).sum(axis=1).mean() / 2), "sharpe_52": float(te.numeri_settimana(dt["netto"])["sharpe"]),
                    "composto": comp(dt["netto"])}
    (RIS / "controllo_tempo.json").write_text(json.dumps(tempo, indent=1))
    # ---------------- esame in vigore ----------------
    ultimo = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {k: s[s.index <= ultimo] for k, s in serie_m.items()}

    def mis(x, n):
        return {**te.numeri_settimana(x), "annuo": info[n]["annuo_composto"], "per_anno": info[n]["per_anno_composto"]}
    ex = ast.esame({f"249 {n}": ser[n] for n in nomi}, {f"249 {n}": mis(ser[n], n) for n in nomi}, base=(serie_m, soli))
    exr = ast.esame({"249 F5": ser["F5"]}, {"249 F5": mis(ser["F5"], "F5")}, base=(serie_m, soli))
    CH = ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")
    ivF = exr["candidate"]["249 F5"]["in_vigore"]
    # ---------------- contro F5, G1, Bitcoin, compagne ----------------
    LUN = pd.Index(lun)
    qd = quota(vault.pannello_sviluppo(), LUN, False)
    rif = riferimento_g1(f5, qd)
    g1s = ast.serie_nuove()["57 G1"].astype(float)
    g1s = g1s[g1s.index <= ultimo].reindex(LUN).fillna(0.0)
    btc = pd.Series(ps["R"][righe][:, simboli.index("BTCUSDT")], index=LUN)
    sbF, dbF, sr, dr = sharpe(f5), disc(f5), sharpe(rif), disc(rif)
    an = pd.to_datetime(np.asarray(lun) * 86400, unit="s").year
    conf, esiti = {}, {}
    for n in nomi:
        v = ser[n]
        diff = (v - f5).to_numpy()
        top3 = np.argsort(-v.to_numpy())[:3]
        mk = np.ones(nW, bool)
        mk[top3] = False
        comp_senza3 = float(np.prod(1 + v.to_numpy()[mk]) - 1)
        # senza il settore piu' frequente
        sf = canc[n]["settore_piu_frequente"]
        W_ns = WV[n].copy()
        for r, (p, (sel, _)) in enumerate(zip(PB, INF[n])):
            sel2 = np.array([q for q in sel if sett[int(p["i"][q])] != sf], int)
            W_ns[r] = pesi_da_coppie(p, sel2, S)
        dns = conto_cp(W_ns, ctx, lun, R, F)
        comp_ns = comp(dns["netto"])
        iv = ex["candidate"][f"249 {n}"]["in_vigore"]
        compagne = {}
        for q, w in QUOTE.items():
            mx = w * f5.to_numpy() + (1 - w) * v.to_numpy()
            compagne[q] = {"sharpe": sharpe(mx), "discesa": disc(mx), "composto": comp(mx), "batte_F5_sharpe": bool(sharpe(mx) > sbF), "discesa_ok_F5": bool(disc(mx) >= dbF - 0.05),
                           "batte_rif_btc_sharpe": bool(sharpe(mx) > sr), "discesa_ok_rif": bool(disc(mx) >= dr - 0.05)}
        compagne_ok = all(c[k] for c in compagne.values() for k in ("batte_F5_sharpe", "discesa_ok_F5", "batte_rif_btc_sharpe", "discesa_ok_rif"))
        c = {"canc0": True, "esame_in_vigore": {k: iv[k] for k in CH},
             "via_esame": bool(iv["esito"] in ("passa", "PASS", True) or str(iv["esito"]).lower().startswith("pass")),
             "compagne": compagne, "regola_compagne_ok": compagne_ok,
             "sopra_p95_caso": bool(info[n]["sharpe_52"] > caso[n]["p95"]),
             "corr_F5": float(np.corrcoef(f5, v)[0, 1]), "corr_G1": float(np.corrcoef(g1s, v)[0, 1]), "corr_BTC": float(np.corrcoef(btc, v)[0, 1]),
             "t_robusto_diff_vs_F5": nw_t(diff), "media_diff": float(diff.mean()),
             "diff_per_anno_composto": {int(a): float(np.prod(1 + v.to_numpy()[an == a]) - np.prod(1 + f5.to_numpy()[an == a])) for a in np.unique(an)},
             "composto_senza_3_migliori_settimane": comp_senza3, "composto_senza_settore_piu_frequente": comp_ns, "settore_tolto": sf}
        c["corr_sotto_0_5"] = bool(abs(c["corr_F5"]) < 0.5)
        c["resta_senza"] = bool(comp_senza3 > 0 and comp_ns > 0)
        c["criterio2"] = bool(c["via_esame"] or compagne_ok)
        c["promettente"] = bool(c["criterio2"] and c["sopra_p95_caso"] and c["corr_sotto_0_5"] and c["resta_senza"])
        conf[n] = c
        esiti[n] = "promettente" if c["promettente"] else "non promettente"
    # ---------------- registro e risultati ----------------
    par = {"A": {"variante": "A", "ambito": "stesso settore"}, "B": {"variante": "B", "ambito": "tutto l'universo senza altro"}}
    prove.registra(ID, "F5_riferimento", {"parita_max": parita}, SCALA, nW, {k: info["F5"][k] for k in ("rendimento_composto", "discesa_max", "sharpe_52", "per_anno_composto")},
                   "riferimento", note="F5 ricalcolata sugli stessi lunedi'; solo sviluppo", seme=SEME, commit=cm)
    for n in nomi:
        m = info[n]
        mr = {k: m[k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "spese_annue", "funding_annuo", "giro_medio", "per_anno_composto",
                                "composto_senza_settimana_migliore", "coppie_attive_totali", "quota_tornate_verso_la_linea")}
        mr |= {"esame_in_vigore": {k: conf[n]["esame_in_vigore"][k] for k in ("esito", "probabilita", "t")}, "p95_caso": caso[n]["p95"], "regola_compagne_ok": conf[n]["regola_compagne_ok"],
               "corr_F5": conf[n]["corr_F5"], "t_diff_vs_F5": conf[n]["t_robusto_diff_vs_F5"]}
        prove.registra(ID, n, par[n] | {"giorni": FIN, "t_critico": TCRIT, "z": ZSOGLIA, "coppie": NMAX, "peso": PESO}, SCALA, nW, mr, esiti[n],
                       note="solo periodo di sviluppo; controllo contro il caso 100 giri", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "parita_F5": parita, "cancello0": canc, "misure": info, "confronto": conf, "esiti": esiti,
                                                     "caso": {n: {k: v for k, v in caso[n].items() if k != "sharpe_caso"} for n in caso}, "tempo": tempo,
                                                     "F5_esame": {k: ivF[k] for k in CH}, "rif_btc": {"sharpe": sr, "discesa": dr}}, indent=1, default=b.conv))
    log(f"F5: sharpe {sbF:.2f} disc {dbF:.3f} esame {ivF['esito']} p {ivF['probabilita']:.2f} | rif BTC sharpe {sr:.2f} disc {dr:.3f}")
    for n in nomi:
        c = conf[n]
        log(f"{n} {esiti[n]} esame {c['esame_in_vigore']['esito']} p {c['esame_in_vigore']['probabilita']:.2f} t {c['esame_in_vigore']['t']:.2f} compagne {c['regola_compagne_ok']} "
            f"p95 {c['sopra_p95_caso']} corrF5 {c['corr_F5']:.2f} senza3 {c['composto_senza_3_migliori_settimane']:+.3f} senzaSett {c['composto_senza_settore_piu_frequente']:+.3f}")
    log(f"FINITA {time.time() - t00:.0f}s")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "prova"))
    except Exception as e:  # noqa: BLE001
        prove.registra(ID, "errore_esecuzione", {}, SCALA, 0, {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME)
        raise
