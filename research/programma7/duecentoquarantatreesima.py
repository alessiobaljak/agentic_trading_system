"""Prova 243 (DUECENTOQUARANTATREESIMA.md, regole 778eb2c): tutte le combinazioni della 240, ordinate per rendimento composto annuo,
ammesse solo con la discesa non piu' profonda di F5 e nessun anno negativo. Codice della 240 importato senza cambiarlo.
Uso (dalla radice del repo):  python3 -m research.programma7.duecentoquarantatreesima
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast
from research.programma7 import duecentoquarantesima as d240
from research.programma7.duecentoquarantesima import carica, riga, conferma, blocchi, QUOTE, serie_comb
from research.programma7.duecentocinquesima import quota
from research.programma7.duecentoventiquattresima import sharpe, disc, comp, anni_neg, riferimento_g1, LUNEDI
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentoquarantatreesima"
ID = "duecentoquarantatreesima"
SEME = 243
GIRI = 500
SOGLIA_ANNO = 0.01          # un punto l'anno
MAX_STR = 10
TOL = 1e-12
ANNI = pd.to_datetime(np.asarray(LUNEDI) * 86400, unit="s").year.to_numpy()


def fini_anni(anni):
    """Posizioni dell'ultima settimana di ogni anno solare."""
    return np.array([np.flatnonzero(anni == a)[-1] for a in sorted(set(anni))])


def valuta(R, ends):
    """R: settimane x combinazioni. Restituisce composto, discesa, nessun anno negativo."""
    E = np.cumprod(1.0 + R, axis=0)
    peak = np.maximum(np.maximum.accumulate(E, axis=0), 1.0)
    dis = (E / peak - 1).min(0)
    Eb = E[ends]
    prev = np.vstack([np.ones((1, E.shape[1])), Eb[:-1]])
    ok = ((Eb / prev) >= 1 - TOL).all(0)
    return E[-1] - 1, dis, ok


def annuo(c, T):
    return (1.0 + c) ** (52.0 / T) - 1


def riferimento(x, ends):
    c, dd, ok = valuta(x[:, None], ends)
    return float(c[0]), float(dd[0])


def tutti_indici(N):
    ii, jj = np.triu_indices(N, 1)
    ti, tj, tk = [], [], []
    for i in range(N - 2):
        js, ks = np.triu_indices(N - i - 1, 1)
        ti.append(np.full(len(js), i, dtype=np.int16)); tj.append((js + i + 1).astype(np.int16)); tk.append((ks + i + 1).astype(np.int16))
    return ii.astype(np.int16), jj.astype(np.int16), np.concatenate(ti), np.concatenate(tj), np.concatenate(tk)


def grande(X, f5, ends, discf5, T):
    """Aggiunge la strategia che alza di piu' il composto annuo restando ammessa; si ferma sotto +1 punto l'anno o a 10."""
    N = X.shape[1]
    sel = [f5]
    cur = float(annuo(valuta(X[:, [f5]], ends)[0][0], T))
    somma = X[:, f5].copy()
    while len(sel) < MAX_STR:
        k = len(sel)
        R = (somma[:, None] + X) / (k + 1)
        c, dd, ok = valuta(R, ends)
        a = annuo(c, T)
        a = np.where(ok & (dd >= discf5 - TOL), a, -np.inf)
        a[sel] = -np.inf
        b = int(np.argmax(a))
        if not np.isfinite(a[b]) or a[b] - cur < SOGLIA_ANNO:
            break
        sel.append(b)
        somma += X[:, b]
        cur = float(a[b])
    return sel, cur


def passata_piena(X, f5, ends, ind, T, blocco=60000):
    """Tutte le combinazioni: composto, discesa, ammissibilita'. Restituisce gli ammessi con il loro annuo e la media settimanale."""
    ii, jj, ti, tj, tk = ind
    c5, d5 = riferimento(X[:, f5], ends)
    out = {"coppie": [], "terne": []}
    n_tot = {"coppie": 0, "terne": 0}
    for q, w in enumerate(QUOTE):
        for s in range(0, len(ii), blocco):
            a, b = ii[s:s + blocco].astype(int), jj[s:s + blocco].astype(int)
            R = w * X[:, a] + (1 - w) * X[:, b]
            c, dd, ok = valuta(R, ends)
            m = ok & (dd >= d5 - TOL)
            idx = np.flatnonzero(m)
            out["coppie"].append((annuo(c[idx], T), q * len(ii) + s + idx, R[:, idx].mean(0)))
            n_tot["coppie"] += int(m.sum())
    for s in range(0, len(ti), blocco):
        a, b, k = ti[s:s + blocco].astype(int), tj[s:s + blocco].astype(int), tk[s:s + blocco].astype(int)
        R = (X[:, a] + X[:, b] + X[:, k]) / 3
        c, dd, ok = valuta(R, ends)
        m = ok & (dd >= d5 - TOL)
        idx = np.flatnonzero(m)
        out["terne"].append((annuo(c[idx], T), s + idx, R[:, idx].mean(0)))
        n_tot["terne"] += int(m.sum())
    res = {}
    for t in out:
        res[t] = tuple(np.concatenate([o[k] for o in out[t]]) for k in range(3))
    return res, n_tot, (c5, d5)


def top(res, tipo, n, ind):
    an, idx, _ = res[tipo]
    k = min(n, len(an))
    sel = np.argpartition(-an, k - 1)[:k]
    sel = sel[np.lexsort((idx[sel], -an[sel]))]
    return [(float(an[s]), int(idx[s])) for s in sel]


def comb_pair(flat, ind):
    ii, jj = ind[0], ind[1]
    q, p = divmod(int(flat), len(ii))
    w = QUOTE[q]
    return [(int(ii[p]), w), (int(jj[p]), 1 - w)]


def comb_triple(t, ind):
    return [(int(ind[2][t]), 1 / 3), (int(ind[3][t]), 1 / 3), (int(ind[4][t]), 1 / 3)]


def primo_ammesso(Xb, keys, comb_di, ends, discf5, chunk=2000):
    """Dall'ordine decrescente delle chiavi, la prima combinazione ammessa nel campione: restituisce la chiave (o -inf)."""
    pos = 0
    n = len(keys)
    while pos < n:
        sl = np.arange(pos, min(pos + chunk, n))
        R = np.column_stack([serie_comb(Xb, comb_di(int(o))) for o in sl]) if False else None
        break
    return None


def giro(X, f5, ends, ind, m_obs, D_gr_obs, idx, T):
    Xb = X[idx]
    ii, jj, ti, tj, tk = ind
    mb = Xb.mean(0)
    a = mb - m_obs
    af = a[f5]
    cb, db_ = riferimento(Xb[:, f5], ends)
    # coppie
    kp = np.concatenate([w * a[ii] + (1 - w) * a[jj] - af for w in QUOTE])
    order = np.argsort(-kp)
    Vp = -np.inf
    for s in range(0, len(order), 4000):
        o = order[s:s + 4000]
        q, p = o // len(ii), o % len(ii)
        w = np.array(QUOTE)[q]
        R = w * Xb[:, ii[p].astype(int)] + (1 - w) * Xb[:, jj[p].astype(int)]
        c, dd, ok = valuta(R, ends)
        m = ok & (dd >= db_ - TOL)
        if m.any():
            Vp = float(kp[o][np.flatnonzero(m)[0]])
            break
    # terne
    kt = (a[ti] + a[tj] + a[tk]) / 3 - af
    K = 20000
    Vt = -np.inf
    while True:
        K = min(K, len(kt))
        o = np.argpartition(-kt, K - 1)[:K] if K < len(kt) else np.arange(len(kt))
        o = o[np.argsort(-kt[o])]
        for s in range(0, len(o), 2000):
            oo = o[s:s + 2000]
            R = (Xb[:, ti[oo].astype(int)] + Xb[:, tj[oo].astype(int)] + Xb[:, tk[oo].astype(int)]) / 3
            c, dd, ok = valuta(R, ends)
            m = ok & (dd >= db_ - TOL)
            if m.any():
                Vt = float(kt[oo][np.flatnonzero(m)[0]])
                break
        if np.isfinite(Vt) or K >= len(kt):
            break
        K *= 8
    sel, _ = grande(Xb, f5, ends, db_, T)
    Vg = float(mb[sel].mean() - mb[f5] - D_gr_obs)
    return Vp, Vt, Vg


def main() -> int:
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    t00 = time.time()
    nomi, X, grezze = carica()
    # stessa biblioteca della 240 (296 strategie): le serie nate dopo (prova 241 in poi) non entrano
    tieni = [k for k, n in enumerate(nomi) if not (n != "24 F5" and d240.numero(n) >= 241)]
    nomi, X = [nomi[k] for k in tieni], X[:, tieni]
    T, N = X.shape
    assert N == 296, N
    f5, g11 = nomi.index("24 F5"), nomi.index("69 G11")
    ends = fini_anni(ANNI)
    ind = tutti_indici(N)
    n_comb = 3 * N * (N - 1) // 2 + N * (N - 1) * (N - 2) // 6 + 1
    f5s = X[:, f5]
    f5ser = pd.Series(f5s, index=LUNEDI)
    sb, db, nb = sharpe(f5ser), disc(f5ser), anni_neg(f5ser)
    qd = quota(vault.pannello_sviluppo(), pd.Index(LUNEDI), False)
    rif = riferimento_g1(f5ser, qd)
    sr, dr = sharpe(rif), disc(rif)
    fg = pd.Series(0.5 * f5s + 0.5 * X[:, g11], index=LUNEDI)
    a_f5 = float(annuo(comp(f5ser), T)); a_fg = float(annuo(comp(fg), T))
    print(f"strategie {N}, settimane {T}; F5 annuo {a_f5:.3f} disc {db:.3f} | F5+G11 annuo {a_fg:.3f} disc {disc(fg):.3f}")
    # --- passata piena osservata
    t0 = time.time()
    res, n_amm, (c5, d5) = passata_piena(X, f5, ends, ind, T)
    print(f"passata piena in {time.time() - t0:.0f} s; ammesse: coppie {n_amm['coppie']}, terne {n_amm['terne']}")
    assert abs(d5 - db) < 1e-9
    sel, a_gr = grande(X, f5, ends, db, T)
    m_obs = X.mean(0)
    D_gr = float(m_obs[sel].mean() - m_obs[f5])
    Vp_obs = float(res["coppie"][2].max() - m_obs[f5]) if len(res["coppie"][2]) else -np.inf
    Vt_obs = float(res["terne"][2].max() - m_obs[f5]) if len(res["terne"][2]) else -np.inf
    # classifiche (le prime 50, per composto annuo)
    righe_c, righe_t, serie_top = [], [], {}
    for rk, (an, fl) in enumerate(top(res, "coppie", 50, ind)):
        comb = comb_pair(fl, ind)
        r, x = riga("c", X, nomi, comb, f5s, rif, sr, dr, sb, db, nb)
        assert abs(annuo(r["composto"], T) - an) < 1e-8
        r["rango"], r["tipo"], r["composto_annuo"] = rk + 1, "coppia", an
        righe_c.append(r)
        if rk < 10: serie_top[f"coppia_{rk + 1:02d}"] = (r, x, comb)
    for rk, (an, t) in enumerate(top(res, "terne", 50, ind)):
        comb = comb_triple(t, ind)
        r, x = riga("t", X, nomi, comb, f5s, rif, sr, dr, sb, db, nb)
        assert abs(annuo(r["composto"], T) - an) < 1e-8
        r["rango"], r["tipo"], r["composto_annuo"] = rk + 1, "terna", an
        righe_t.append(r)
        if rk < 10: serie_top[f"terna_{rk + 1:02d}"] = (r, x, comb)
    cg = [(i, 1 / len(sel)) for i in sel]
    rg, xg = riga("g", X, nomi, cg, f5s, rif, sr, dr, sb, db, nb)
    rg["rango"], rg["tipo"], rg["composto_annuo"] = 1, "grande", a_gr
    serie_top["grande"] = (rg, xg, cg)
    passi = []
    for k in range(1, len(sel) + 1):
        xs = pd.Series(X[:, sel[:k]].mean(1), index=LUNEDI)
        passi.append({"passo": k, "aggiunta": nomi[sel[k - 1]], "composto_annuo": float(annuo(comp(xs), T)), "discesa": disc(xs), "sharpe": sharpe(xs)})
    pd.DataFrame(righe_c).to_csv(RIS / "classifica_coppie.csv", index=False)
    pd.DataFrame(righe_t).to_csv(RIS / "classifica_terne.csv", index=False)
    pd.DataFrame([rg]).to_csv(RIS / "combinazione_grande.csv", index=False)
    pd.DataFrame(passi).to_csv(RIS / "combinazione_grande_passi.csv", index=False)
    # --- scelta 2021-2022 -> 2023-2024
    h = T // 2
    ends1 = fini_anni(ANNI[:h])
    X1, X2 = X[:h], X[h:]
    res1, n1, (c51, d51) = passata_piena(X1, f5, ends1, ind, h)
    sel1, a1 = grande(X1, f5, ends1, d51, h)
    b2 = pd.Series(f5s[h:], index=LUNEDI[h:]); fg2 = pd.Series(fg.to_numpy()[h:], index=LUNEDI[h:])
    scelta = []
    for tipo, cb, a_in in (("coppia", comb_pair(top(res1, "coppie", 1, ind)[0][1], ind), top(res1, "coppie", 1, ind)[0][0]),
                           ("terna", comb_triple(top(res1, "terne", 1, ind)[0][1], ind), top(res1, "terne", 1, ind)[0][0]),
                           ("grande", [(i, 1 / len(sel1)) for i in sel1], a1)):
        x1 = pd.Series(serie_comb(X1, cb), index=LUNEDI[:h]); x2 = pd.Series(serie_comb(X2, cb), index=LUNEDI[h:])
        assert abs(annuo(comp(x1), h) - a_in) < 1e-8
        scelta.append({"tipo": tipo, "combinazione": " + ".join(nomi[i] for i, _ in cb), "quote": "/".join(f"{w:.2f}" for _, w in cb),
                       "annuo_2021_22": a_in, "annuo_F5_2021_22": float(annuo(comp(pd.Series(f5s[:h])), h)), "discesa_2021_22": disc(x1),
                       "composto_2023_24": comp(x2), "discesa_2023_24": disc(x2), "sharpe_2023_24": sharpe(x2),
                       "composto_F5_2023_24": comp(b2), "discesa_F5_2023_24": disc(b2), "sharpe_F5_2023_24": sharpe(b2),
                       "composto_F5G11_2023_24": comp(fg2), "discesa_F5G11_2023_24": disc(fg2), "sharpe_F5G11_2023_24": sharpe(fg2),
                       "passa_contro_F5": bool(comp(x2) > comp(b2) and disc(x2) >= disc(b2)), "passa_contro_F5G11": bool(comp(x2) > comp(fg2) and disc(x2) >= disc(fg2))})
    pd.DataFrame(scelta).to_csv(RIS / "scelta_2021_2022_su_2023_2024.csv", index=False)
    print("scelta fatta; ammesse 2021-22:", n1)
    # --- correzione: 500 giri, tutta la ricerca rifatta in ogni giro
    rng = np.random.default_rng(SEME)
    righe_g, tempi = [], []
    for g in range(GIRI):
        t0 = time.time()
        idx = blocchi(rng, T)
        righe_g.append(giro(X, f5, ends, ind, m_obs, D_gr, idx, T))
        tempi.append(time.time() - t0)
        if g == 4:
            stima = np.mean(tempi) * GIRI
            print(f"5 giri in {sum(tempi):.0f} s -> stima {stima / 60:.1f} minuti per {GIRI} giri", flush=True)
            if stima > 3 * 3600:
                raise SystemExit("STOP: stima oltre le 3 ore")
    Rg = np.array(righe_g)
    pd.DataFrame(Rg, columns=["V_coppie", "V_terne", "V_grande"]).to_csv(RIS / "reality_check_giri.csv", index=False)
    Vobs = np.array([Vp_obs, Vt_obs, D_gr])
    p = float((Rg.max(1) >= Vobs.max()).mean())
    p_tipo = {n: float((Rg[:, k] >= Vobs[k]).mean()) for k, n in enumerate(("coppie", "terne", "grande"))}
    # media settimanale della migliore per composto annuo
    mig = {"coppia": righe_c[0], "terna": righe_t[0], "grande": rg}
    # --- esame in vigore e conferma debole (solo da mostrare)
    base = ast.mazzo()
    esami, conf = {}, {}
    for nome, (r, x, cb) in serie_top.items():
        conf[nome] = conferma(grezze, nomi, cb, "69 G11")
        try:
            es = ast.esame({f"243 {nome}": x}, [f"243 {nome}"], base=base)
            c = es["candidate"][f"243 {nome}"]
            esami[nome] = json.loads(json.dumps({"in_vigore": c["in_vigore"]}, default=str))
        except Exception as e:  # noqa: BLE001
            esami[nome] = {"errore": repr(e)}
        x.rename("netto").to_frame().to_csv(RIS / f"miscela_{nome}.csv.gz")
    rif.rename("netto").to_frame().to_csv(RIS / "miscela_riferimento_btc_sviluppo.csv.gz")
    fg.rename("netto").to_frame().to_csv(RIS / "miscela_F5_G11_50_50_sviluppo.csv.gz")
    out = {"commit": cm, "strategie": N, "settimane": T, "combinazioni_calcolate": n_comb, "ammesse": n_amm, "ammesse_2021_22": n1,
           "F5": {"annuo": a_f5, "composto": comp(f5ser), "discesa": db, "sharpe": sb}, "F5G11": {"annuo": a_fg, "composto": comp(fg), "discesa": disc(fg), "sharpe": sharpe(fg)},
           "osservato_media_diff": {"coppie": Vp_obs, "terne": Vt_obs, "grande": D_gr}, "p": p, "p_per_tipo": p_tipo, "secondi_per_giro": float(np.mean(tempi)),
           "scelta": scelta, "esami": esami, "conferma": conf, "grande": {"strategie": [nomi[i] for i in sel], "passi": passi}, "tempo_secondi": time.time() - t00}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    rows = []
    for nome, (r, x, cb) in serie_top.items():
        rows.append({"nome": nome} | {k: r[k] for k in ("combinazione", "quote", "n_strategie", "composto_annuo", "composto", "discesa", "sharpe", "anni_neg", "corr_F5", "c1_sharpe_piu_0_10", "c2_discesa",
                                                      "c3_anni_neg", "c4_meglio_rif_btc", "compagne", "in_paper_o_demo")}
                    | {"esame_esito": esami[nome].get("in_vigore", {}).get("esito"), "esame_prob": esami[nome].get("in_vigore", {}).get("probabilita")} | conf[nome])
    pd.DataFrame(rows).to_csv(RIS / "compagne_e_fattibilita_prime10.csv", index=False)
    for tipo, nn in (("coppie", n_amm["coppie"]), ("terne", n_amm["terne"])):
        prove.registra(ID, f"{tipo}_ammesse", {"ammesse": nn, "regola": "discesa non piu' profonda di F5 e nessun anno negativo"}, "settimanale, sviluppo 2021-2024", T,
                       {"migliore_annuo": (righe_c if tipo == "coppie" else righe_t)[0]["composto_annuo"]}, "classificata", seme=SEME, commit=cm)
    prove.registra(ID, "grande", {"partenza": "F5", "soglia_annuo": SOGLIA_ANNO, "massimo": MAX_STR}, "settimanale, sviluppo", T, {"annuo": a_gr, "n": len(sel)}, "classificata", seme=SEME, commit=cm)
    prove.registra(ID, "reality_check", {"giri": GIRI, "blocco": 4, "statistica": "differenza di rendimento medio settimanale da F5, ricerca rifatta in ogni giro"}, "settimanale, sviluppo", T,
                   {"p": p, "p_per_tipo": p_tipo}, "passa" if p < 0.05 else "non passa", seme=SEME, commit=cm)
    for s in scelta:
        prove.registra(ID, f"scelta_2021_22_{s['tipo']}", {"tipo": s["tipo"]}, "settimanale, 2021-22 scelta, 2023-24 vista", h,
                       {k: v for k, v in s.items() if k.startswith(("composto", "passa", "discesa"))}, "solo da mostrare", seme=SEME, commit=cm)
    print(f"migliore coppia: {righe_c[0]['combinazione']} {righe_c[0]['quote']} annuo {righe_c[0]['composto_annuo']:.3f} disc {righe_c[0]['discesa']:.3f} Sharpe {righe_c[0]['sharpe']:.2f}")
    print(f"migliore terna: {righe_t[0]['combinazione']} annuo {righe_t[0]['composto_annuo']:.3f} disc {righe_t[0]['discesa']:.3f} Sharpe {righe_t[0]['sharpe']:.2f}")
    print(f"grande: {len(sel)} strategie annuo {a_gr:.3f} disc {rg['discesa']:.3f} Sharpe {rg['sharpe']:.2f}")
    print(f"correzione: p {p:.3f} per tipo {p_tipo}")
    for s in scelta:
        print(f"scelta 21-22 {s['tipo']}: 23-24 comp {s['composto_2023_24']:.2f} disc {s['discesa_2023_24']:.3f} | F5 {s['composto_F5_2023_24']:.2f} {s['discesa_F5_2023_24']:.3f} | F5G11 {s['composto_F5G11_2023_24']:.2f} | passa F5 {s['passa_contro_F5']} F5G11 {s['passa_contro_F5G11']}")
    print(f"tempo {time.time() - t00:.0f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
